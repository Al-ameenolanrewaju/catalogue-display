import hashlib
import re
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse
from flask import request
from sqlalchemy import func, desc
from app.extensions import db
from app.models import WebsiteProject, WebsiteView, SiteVisit, Enquiry, WebsiteCategory, EnquiryStatus

_GEO_CACHE = {}


def get_flag_emoji(country_code: str) -> str:
    """Returns flag emoji for a 2-letter ISO country code."""
    code = (country_code or 'NG').upper()
    flags = {
        'NG': '🇳🇬', 'US': '🇺🇸', 'GB': '🇬🇧', 'UK': '🇬🇧',
        'CA': '🇨🇦', 'GH': '🇬🇭', 'KE': '🇰🇪', 'ZA': '🇿🇦',
        'DE': '🇩🇪', 'FR': '🇫🇷', 'IN': '🇮🇳', 'AE': '🇦🇪',
        'CN': '🇨🇳', 'JP': '🇯🇵', 'AU': '🇦🇺', 'BR': '🇧🇷',
        'EG': '🇪🇬', 'RW': '🇷🇼', 'IE': '🇮🇪', 'NL': '🇳🇱'
    }
    return flags.get(code, '🌐')


def detect_country(ip: str) -> tuple[str, str]:
    """
    Detects visitor country from CDN headers (Cloudflare CF-IPCountry) or IP.
    Returns (country_name, country_code).
    """
    # 1. Cloudflare header or reverse proxy header
    cf_country = request.headers.get('CF-IPCountry', '').strip().upper()
    if not cf_country:
        cf_country = request.headers.get('X-Country-Code', '').strip().upper()
    if not cf_country:
        cf_country = request.headers.get('X-Country', '').strip().upper()

    country_names = {
        'NG': 'Nigeria', 'US': 'United States', 'GB': 'United Kingdom',
        'CA': 'Canada', 'GH': 'Ghana', 'KE': 'Kenya', 'ZA': 'South Africa',
        'DE': 'Germany', 'FR': 'France', 'IN': 'India', 'AE': 'UAE'
    }

    if cf_country and len(cf_country) == 2 and cf_country != 'XX':
        return country_names.get(cf_country, cf_country), cf_country

    # 2. Local / private subnet
    if not ip or ip in ['127.0.0.1', '::1', 'localhost'] or ip.startswith(('192.168.', '10.', '172.16.')):
        return 'Nigeria (Local)', 'NG'

    # 3. Memory cache
    if ip in _GEO_CACHE:
        return _GEO_CACHE[ip]

    # Default fallback
    _GEO_CACHE[ip] = ('Nigeria', 'NG')
    return ('Nigeria', 'NG')


def parse_device_type(user_agent: str) -> str:
    """Classifies user agent into Mobile, Tablet, or Desktop."""
    if not user_agent:
        return 'Desktop'
    ua = user_agent.lower()
    if 'ipad' in ua or 'tablet' in ua or 'playbook' in ua or 'silk' in ua:
        return 'Tablet'
    if any(k in ua for k in ['mobile', 'android', 'iphone', 'ipod', 'blackberry', 'opera mini', 'windows phone']):
        return 'Mobile'
    return 'Desktop'


def parse_browser(user_agent: str) -> str:
    """Extracts common browser brand from User-Agent."""
    if not user_agent:
        return 'Other'
    ua = user_agent.lower()
    if 'edg' in ua:
        return 'Edge'
    if 'chrome' in ua and 'safari' in ua:
        return 'Chrome'
    if 'safari' in ua and 'chrome' not in ua:
        return 'Safari'
    if 'firefox' in ua:
        return 'Firefox'
    if 'opera' in ua or 'opr' in ua:
        return 'Opera'
    return 'Other'


def parse_referrer_channel(referrer: str, host: str = '') -> str:
    """Categorizes traffic acquisition source into human-readable sales channels."""
    if not referrer:
        return 'Direct'
    try:
        parsed = urlparse(referrer)
        ref_host = parsed.netloc.lower()
        if host and (host.lower() in ref_host or ref_host in host.lower()):
            return 'Direct'
        if 'whatsapp' in ref_host or 'wa.me' in ref_host:
            return 'WhatsApp'
        if 'google.' in ref_host:
            return 'Google Search'
        if 'instagram.com' in ref_host or 'l.instagram' in ref_host:
            return 'Instagram'
        if 'facebook.com' in ref_host or 'fb.com' in ref_host:
            return 'Facebook'
        if 'twitter.com' in ref_host or 'x.com' in ref_host or 't.co' in ref_host:
            return 'X / Twitter'
        if 'linkedin.com' in ref_host or 'lnkd.in' in ref_host:
            return 'LinkedIn'
        if 'tiktok.com' in ref_host:
            return 'TikTok'
        if 'youtube.com' in ref_host:
            return 'YouTube'
        return ref_host or 'Referral'
    except Exception:
        return 'Referral'


def is_bot_user_agent(user_agent: str) -> bool:
    """Detects search crawlers and bots."""
    if not user_agent:
        return False
    ua = user_agent.lower()
    bot_keywords = ['bot', 'crawl', 'spider', 'slurp', 'googlebot', 'bingbot', 'yandex', 'baidu', 'curl', 'wget', 'python-requests']
    return any(k in ua for k in bot_keywords)


def record_site_visit(path: str, page_title: str = None, project_id: int = None, session_id: str = None) -> str:
    """
    Records a site visit. Returns active visitor session_id for cookie tracking.
    Throttles identical path reloads within 20 seconds to prevent counter spam.
    """
    try:
        ip = request.remote_addr or '127.0.0.1'
        ua = request.headers.get('User-Agent', '')[:255]
        referrer = request.referrer or ''
        host = request.host or ''

        # Session tracking via cookie or caller
        if not session_id:
            session_id = request.cookies.get('_v_sid')
        if not session_id:
            session_id = uuid.uuid4().hex

        ip_hash = hashlib.sha256(f"{ip}_{ua}".encode('utf-8')).hexdigest()[:32]
        device_type = parse_device_type(ua)
        browser = parse_browser(ua)
        channel = parse_referrer_channel(referrer, host)
        is_bot = is_bot_user_agent(ua)
        country_name, country_code = detect_country(ip)

        # UTM parameters if present in query string
        utm_source = request.args.get('utm_source', '')[:64] or None
        utm_medium = request.args.get('utm_medium', '')[:64] or None
        utm_campaign = request.args.get('utm_campaign', '')[:64] or None

        # Check for rapid refresh throttling (last 20 seconds on same path)
        twenty_seconds_ago = datetime.now(timezone.utc) - timedelta(seconds=20)
        recent_visit = SiteVisit.query.filter(
            SiteVisit.path == path,
            SiteVisit.session_id == session_id,
            SiteVisit.created_at >= twenty_seconds_ago
        ).first()

        if not recent_visit:
            visit = SiteVisit(
                session_id=session_id,
                path=path,
                page_title=page_title or path,
                project_id=project_id,
                ip_hash=ip_hash,
                user_agent=ua,
                device_type=device_type,
                browser=browser,
                referrer=referrer[:255] if referrer else None,
                referrer_channel=channel,
                country=country_name,
                country_code=country_code,
                utm_source=utm_source,
                utm_medium=utm_medium,
                utm_campaign=utm_campaign,
                is_bot=is_bot
            )
            db.session.add(visit)

            # If associated with a showcase project, also increment showcase view counter
            if project_id:
                project = db.session.get(WebsiteProject, project_id)
                if project:
                    project.views_count = (project.views_count or 0) + 1
                    # Also keep WebsiteView record
                    wv = WebsiteView(
                        project_id=project_id,
                        ip_hash=ip_hash,
                        user_agent=ua
                    )
                    db.session.add(wv)

            db.session.commit()

        return session_id
    except Exception as e:
        db.session.rollback()
        # Non-blocking: fail gracefully so analytics never interrupts page serving
        return session_id or uuid.uuid4().hex


def record_project_view(project_id: int):
    """
    Backwards-compatible project view helper.
    """
    project = db.session.get(WebsiteProject, project_id)
    title = project.title if project else f"Showcase #{project_id}"
    record_site_visit(
        path=f"/showcase/{project.slug if project else project_id}",
        page_title=title,
        project_id=project_id
    )


def get_visitation_analytics(days: int = 30):
    """
    Aggregates comprehensive site traffic analytics for the admin analytics suite.
    """
    now = datetime.now(timezone.utc)
    today_start = datetime(now.year, now.month, now.day, tzinfo=timezone.utc)
    week_start = today_start - timedelta(days=7)
    window_start = today_start - timedelta(days=days) if days > 0 else datetime.min.replace(tzinfo=timezone.utc)

    # Base query for timeframe
    base_query = SiteVisit.query.filter(SiteVisit.is_bot == False)
    if days > 0:
        base_query = base_query.filter(SiteVisit.created_at >= window_start)

    # 1. Total Views & Uniques
    total_views = base_query.count()
    unique_visitors = db.session.query(func.count(func.distinct(SiteVisit.session_id)))\
        .filter(SiteVisit.is_bot == False)\
        .filter(SiteVisit.created_at >= window_start if days > 0 else True).scalar() or 0

    # Today stats
    today_views = SiteVisit.query.filter(SiteVisit.is_bot == False, SiteVisit.created_at >= today_start).count()
    today_uniques = db.session.query(func.count(func.distinct(SiteVisit.session_id)))\
        .filter(SiteVisit.is_bot == False, SiteVisit.created_at >= today_start).scalar() or 0

    # 7-day stats
    week_views = SiteVisit.query.filter(SiteVisit.is_bot == False, SiteVisit.created_at >= week_start).count()
    week_uniques = db.session.query(func.count(func.distinct(SiteVisit.session_id)))\
        .filter(SiteVisit.is_bot == False, SiteVisit.created_at >= week_start).scalar() or 0

    # 2. Daily Timeline (Last 7 or 14 days)
    timeline_days = min(days if days > 0 else 14, 14)
    timeline = []
    for d in range(timeline_days - 1, -1, -1):
        day_date = today_start - timedelta(days=d)
        next_day = day_date + timedelta(days=1)
        day_label = day_date.strftime('%b %d')
        
        d_views = SiteVisit.query.filter(
            SiteVisit.is_bot == False,
            SiteVisit.created_at >= day_date,
            SiteVisit.created_at < next_day
        ).count()
        d_uniques = db.session.query(func.count(func.distinct(SiteVisit.session_id)))\
            .filter(
                SiteVisit.is_bot == False,
                SiteVisit.created_at >= day_date,
                SiteVisit.created_at < next_day
            ).scalar() or 0

        timeline.append({
            'date': day_label,
            'views': d_views,
            'uniques': d_uniques
        })

    # Calculate max views for bar chart scaling
    max_views_in_timeline = max([t['views'] for t in timeline] or [1])

    # 3. Device Breakdown
    device_counts = db.session.query(
        SiteVisit.device_type,
        func.count(SiteVisit.id).label('count')
    ).filter(SiteVisit.is_bot == False)\
     .filter(SiteVisit.created_at >= window_start if days > 0 else True)\
     .group_by(SiteVisit.device_type).all()

    device_dict = {'Desktop': 0, 'Mobile': 0, 'Tablet': 0}
    for dev, cnt in device_counts:
        device_dict[dev or 'Desktop'] = cnt

    total_devices = sum(device_dict.values()) or 1
    device_breakdown = {
        k: {
            'count': v,
            'percentage': round((v / total_devices) * 100, 1)
        } for k, v in device_dict.items()
    }

    # 4. Acquisition / Referrer Channels
    channel_counts = db.session.query(
        SiteVisit.referrer_channel,
        func.count(SiteVisit.id).label('count')
    ).filter(SiteVisit.is_bot == False)\
     .filter(SiteVisit.created_at >= window_start if days > 0 else True)\
     .group_by(SiteVisit.referrer_channel)\
     .order_by(desc('count'))\
     .limit(8).all()

    channel_list = []
    for chan, cnt in channel_counts:
        channel_list.append({
            'channel': chan or 'Direct',
            'count': cnt,
            'percentage': round((cnt / (total_views or 1)) * 100, 1)
        })

    # 5. Geographic Country Breakdown
    country_counts = db.session.query(
        SiteVisit.country,
        SiteVisit.country_code,
        func.count(SiteVisit.id).label('count')
    ).filter(SiteVisit.is_bot == False)\
     .filter(SiteVisit.created_at >= window_start if days > 0 else True)\
     .group_by(SiteVisit.country, SiteVisit.country_code)\
     .order_by(desc('count'))\
     .limit(8).all()

    country_list = []
    for c_name, c_code, cnt in country_counts:
        country_list.append({
            'name': c_name or 'Nigeria',
            'code': c_code or 'NG',
            'flag': get_flag_emoji(c_code or 'NG'),
            'count': cnt,
            'percentage': round((cnt / (total_views or 1)) * 100, 1)
        })

    # 6. Top Visited Pages
    top_pages_query = db.session.query(
        SiteVisit.path,
        SiteVisit.page_title,
        func.count(SiteVisit.id).label('views'),
        func.count(func.distinct(SiteVisit.session_id)).label('uniques')
    ).filter(SiteVisit.is_bot == False)\
     .filter(SiteVisit.created_at >= window_start if days > 0 else True)\
     .group_by(SiteVisit.path, SiteVisit.page_title)\
     .order_by(desc('views'))\
     .limit(10).all()

    top_pages = []
    for p_path, p_title, p_views, p_uniques in top_pages_query:
        top_pages.append({
            'path': p_path,
            'title': p_title or p_path,
            'views': p_views,
            'uniques': p_uniques,
            'percentage': round((p_views / (total_views or 1)) * 100, 1)
        })

    # 7. Recent Live Activity Stream (Latest 30 visits)
    recent_visits_raw = SiteVisit.query.order_by(SiteVisit.created_at.desc()).limit(30).all()
    recent_visits = []
    for v in recent_visits_raw:
        # Calculate humanized time
        delta_seconds = int((now - v.created_at.replace(tzinfo=timezone.utc) if v.created_at.tzinfo is None else now - v.created_at).total_seconds())
        if delta_seconds < 60:
            time_ago = f"{delta_seconds}s ago"
        elif delta_seconds < 3600:
            time_ago = f"{delta_seconds // 60}m ago"
        elif delta_seconds < 86400:
            time_ago = f"{delta_seconds // 3600}h ago"
        else:
            time_ago = f"{delta_seconds // 86400}d ago"

        recent_visits.append({
            'path': v.path,
            'title': v.page_title or v.path,
            'device_type': v.device_type,
            'browser': v.browser,
            'country': v.country or 'Nigeria',
            'country_code': v.country_code or 'NG',
            'country_flag': v.country_flag,
            'referrer_channel': v.referrer_channel,
            'is_bot': v.is_bot,
            'time_ago': time_ago,
            'created_at': v.created_at,
            'ip_short': f"{v.ip_hash[:6]}..." if v.ip_hash else 'unknown'
        })

    return {
        'total_views': total_views,
        'unique_visitors': unique_visitors,
        'today_views': today_views,
        'today_uniques': today_uniques,
        'week_views': week_views,
        'week_uniques': week_uniques,
        'timeline': timeline,
        'max_views_in_timeline': max(max_views_in_timeline, 5),
        'device_breakdown': device_breakdown,
        'channel_list': channel_list,
        'country_list': country_list,
        'top_pages': top_pages,
        'recent_visits': recent_visits,
        'days': days
    }


def get_dashboard_metrics():
    """
    Compiles summary analytics for the administrator dashboard.
    """
    total_projects = WebsiteProject.query.count()
    published_projects = WebsiteProject.query.filter_by(is_published=True).count()
    draft_projects = total_projects - published_projects

    total_enquiries = Enquiry.query.count()
    new_enquiries = Enquiry.query.filter_by(status=EnquiryStatus.NEW).count()
    won_enquiries = Enquiry.query.filter_by(status=EnquiryStatus.WON).count()
    
    conversion_rate = (won_enquiries / total_enquiries * 100) if total_enquiries > 0 else 0.0

    # Most viewed showcases
    top_viewed = WebsiteProject.query.filter_by(is_published=True)\
        .order_by(WebsiteProject.views_count.desc())\
        .limit(5).all()

    # Total site-wide views & unique visitors
    total_site_views = SiteVisit.query.filter_by(is_bot=False).count()
    total_unique_visitors = db.session.query(func.count(func.distinct(SiteVisit.session_id))).filter(SiteVisit.is_bot == False).scalar() or 0

    # Most requested categories based on enquiries
    category_demand = db.session.query(
        WebsiteCategory.name,
        func.count(Enquiry.id).label('enquiry_count')
    ).join(WebsiteProject, WebsiteProject.category_id == WebsiteCategory.id)\
     .join(Enquiry, Enquiry.website_id == WebsiteProject.id)\
     .group_by(WebsiteCategory.name)\
     .order_by(func.count(Enquiry.id).desc())\
     .limit(5).all()

    # Status distribution
    status_counts = db.session.query(
        Enquiry.status,
        func.count(Enquiry.id).label('count')
    ).group_by(Enquiry.status).all()

    status_dict = {status: 0 for status in EnquiryStatus.CHOICES}
    for status, count in status_counts:
        status_dict[status] = count

    return {
        'total_projects': total_projects,
        'published_projects': published_projects,
        'draft_projects': draft_projects,
        'total_enquiries': total_enquiries,
        'new_enquiries': new_enquiries,
        'won_enquiries': won_enquiries,
        'conversion_rate': round(conversion_rate, 1),
        'top_viewed': top_viewed,
        'total_site_views': total_site_views,
        'total_unique_visitors': total_unique_visitors,
        'category_demand': category_demand,
        'status_counts': status_dict
    }
