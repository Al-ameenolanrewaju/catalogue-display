from datetime import datetime, timezone
import re
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort, jsonify, make_response, send_file
from sqlalchemy import or_
from app.extensions import db
from app.models import (
    WebsiteProject, WebsiteCategory, Package, AddOn,
    Enquiry, EnquiryAddOn, EnquiryStatus, SiteSetting, Testimonial
)
from app.services.analytics_service import record_project_view, record_site_visit
from app.services.whatsapp import build_whatsapp_link, generate_whatsapp_message, clean_phone_number
from app.services.email_service import send_admin_enquiry_alert, send_client_confirmation_email
from app.services.pdf_service import generate_enquiry_pdf

public_bp = Blueprint('public', __name__)


@public_bp.app_context_processor
def inject_site_settings():
    """Makes configurable branding and settings available to all Jinja templates."""
    default_faqs = [
        ("How long does it take to deliver my website?", "Delivery time depends on the selected package and confirmed project scope. The delivery clock starts after the commitment deposit and receipt of the required logos, text, product photos, and business details."),
        ("Can I request custom features not shown in the catalogue?", "Absolutely! Our catalogue showcases proven starting points, but every project can be customized with specific payment gateways, wholesale pricing, booking engines, or custom dashboards."),
        ("Will my website work properly on mobile phones?", "Yes. We build responsive layouts and check the agreed pages across common mobile, tablet, and desktop screen sizes before launch."),
        ("Can I update prices and upload new products myself later?", "Content-management access depends on the selected package and agreed scope. A dedicated admin dashboard is available as a separately priced add-on or as part of a custom project; it is not included in every package."),
        ("How does payment work?", "We require a 50% deposit before work begins. The remaining 50% is due after you approve the staging version and before production launch and final handover.")
    ]
    faqs = []
    for i, (q_def, a_def) in enumerate(default_faqs, 1):
        q = SiteSetting.get(f'faq_q{i}', q_def)
        a = SiteSetting.get(f'faq_a{i}', a_def)
        if q and a:
            faqs.append({'id': i, 'question': q, 'answer': a})

    return {
        'brand_name': SiteSetting.get('brand_name', 'PageBuilders'),
        'brand_tagline': SiteSetting.get('brand_tagline', 'Turn Browsers Into Buyers With High-Converting Websites'),
        'hero_title': SiteSetting.get('hero_title', 'Your Business Deserves More Than Just a Social Media Page.'),
        'hero_subtitle': SiteSetting.get('hero_subtitle', 'Professional websites designed to help Nigerian and global businesses showcase products, build credibility, and generate paying customers 24/7.'),
        'whatsapp_number': SiteSetting.get('whatsapp_number', ''),
        'contact_phone': SiteSetting.get('contact_phone', ''),
        'contact_email': SiteSetting.get('contact_email', ''),
        'office_address': SiteSetting.get('office_address', ''),
        'currency_symbol': SiteSetting.get('currency_symbol', '₦'),
        'instagram_url': SiteSetting.get('instagram_url', '#'),
        'twitter_url': SiteSetting.get('twitter_url', '#'),
        'linkedin_url': SiteSetting.get('linkedin_url', '#'),
        'facebook_url': SiteSetting.get('facebook_url', '#'),
        'faqs': faqs,
        'promo_banner_active': SiteSetting.get('promo_banner_active', 'true').lower() == 'true',
        'promo_banner_text': SiteSetting.get('promo_banner_text', 'Introductory catalogue website pricing. Domain registration and hosting are billed separately.'),
        'promo_banner_badge': SiteSetting.get('promo_banner_badge', 'LIMITED PROMO'),
        'promo_banner_link': SiteSetting.get('promo_banner_link', '/calculator'),
    }


@public_bp.route('/')
def index():
    featured_projects = WebsiteProject.query.filter_by(is_published=True, is_featured=True)\
        .order_by(WebsiteProject.created_at.desc()).limit(6).all()
    
    # If fewer than 4 featured, fill with newest published projects
    if len(featured_projects) < 4:
        featured_ids = [p.id for p in featured_projects]
        fillers = WebsiteProject.query.filter(
            WebsiteProject.is_published == True,
            ~WebsiteProject.id.in_(featured_ids) if featured_ids else True
        ).order_by(WebsiteProject.created_at.desc()).limit(6 - len(featured_projects)).all()
        featured_projects.extend(fillers)

    categories = WebsiteCategory.query.filter_by(is_active=True).order_by(WebsiteCategory.display_order.asc()).all()
    packages = Package.query.filter_by(is_active=True).order_by(Package.display_order.asc()).all()
    addons = AddOn.query.filter_by(is_active=True).order_by(AddOn.display_order.asc()).all()
    testimonials = Testimonial.query.filter_by(is_featured=True).order_by(Testimonial.display_order.asc(), Testimonial.created_at.desc()).limit(6).all()

    return render_template(
        'public/index.html',
        featured_projects=featured_projects,
        categories=categories,
        packages=packages,
        addons=addons,
        testimonials=testimonials
    )


@public_bp.route('/catalogue')
def catalogue():
    search = request.args.get('q', '').strip()
    category_slug = request.args.get('category', '').strip()
    sort_by = request.args.get('sort', 'featured')

    query = WebsiteProject.query.filter_by(is_published=True)

    selected_category = None
    if category_slug:
        selected_category = WebsiteCategory.query.filter_by(slug=category_slug).first()
        if selected_category:
            query = query.filter_by(category_id=selected_category.id)

    if search:
        query = query.filter(
            or_(
                WebsiteProject.title.ilike(f'%{search}%'),
                WebsiteProject.intended_business_type.ilike(f'%{search}%'),
                WebsiteProject.short_description.ilike(f'%{search}%'),
                WebsiteProject.full_description.ilike(f'%{search}%')
            )
        )

    if sort_by == 'newest':
        query = query.order_by(WebsiteProject.created_at.desc())
    elif sort_by == 'views':
        query = query.order_by(WebsiteProject.views_count.desc())
    elif sort_by == 'title':
        query = query.order_by(WebsiteProject.title.asc())
    else:  # featured first
        query = query.order_by(WebsiteProject.is_featured.desc(), WebsiteProject.created_at.desc())

    projects = query.all()
    categories = WebsiteCategory.query.filter_by(is_active=True).order_by(WebsiteCategory.display_order.asc()).all()

    return render_template(
        'public/catalogue.html',
        projects=projects,
        categories=categories,
        selected_category=selected_category,
        search=search,
        sort_by=sort_by
    )


@public_bp.route('/showcase/<slug>')
def showcase_detail(slug):
    project = WebsiteProject.query.filter_by(slug=slug, is_published=True).first_or_404()
    
    # Record anonymized page view
    try:
        record_project_view(project.id)
    except Exception:
        pass

    # Related designs from same category
    related_projects = WebsiteProject.query.filter(
        WebsiteProject.is_published == True,
        WebsiteProject.category_id == project.category_id,
        WebsiteProject.id != project.id
    ).limit(3).all()

    packages = Package.query.filter_by(is_active=True).order_by(Package.display_order.asc()).all()
    addons = AddOn.query.filter_by(is_active=True).order_by(AddOn.display_order.asc()).all()

    return render_template(
        'public/showcase_detail.html',
        project=project,
        related_projects=related_projects,
        packages=packages,
        addons=addons
    )


@public_bp.route('/preview/<slug>')
def live_preview(slug):
    project = WebsiteProject.query.filter_by(slug=slug, is_published=True).first_or_404()
    return render_template('public/live_preview.html', project=project)


@public_bp.route('/packages')
def packages():
    packages_list = Package.query.filter_by(is_active=True).order_by(Package.display_order.asc()).all()
    addons = AddOn.query.filter_by(is_active=True).order_by(AddOn.display_order.asc()).all()
    return render_template('public/packages.html', packages=packages_list, addons=addons)


@public_bp.route('/enquire', methods=['GET', 'POST'])
@public_bp.route('/contact', methods=['GET', 'POST'])
def enquire():
    # Pre-selections from query params
    preselected_website_slug = request.args.get('website', '').strip()
    preselected_package_slug = request.args.get('package', '').strip()

    preselected_website = None
    if preselected_website_slug:
        preselected_website = WebsiteProject.query.filter_by(slug=preselected_website_slug, is_published=True).first()

    preselected_package = None
    if preselected_package_slug:
        preselected_package = Package.query.filter_by(slug=preselected_package_slug, is_active=True).first()

    all_websites = WebsiteProject.query.filter_by(is_published=True).order_by(WebsiteProject.title.asc()).all()
    all_packages = Package.query.filter_by(is_active=True).order_by(Package.display_order.asc()).all()
    all_addons = AddOn.query.filter_by(is_active=True).order_by(AddOn.display_order.asc()).all()

    if request.method == 'POST':
        def clean_field(name, limit):
            value = request.form.get(name, '').strip()
            value = ''.join(ch for ch in value if ch >= ' ' or ch in '\n\t')
            return value[:limit]

        full_name = clean_field('full_name', 120)
        business_name = clean_field('business_name', 150)
        whatsapp_number = clean_field('whatsapp_number', 50)
        email = clean_field('email', 120) or None

        website_id_val = request.form.get('website_id', '').strip()
        package_id_val = request.form.get('package_id', '').strip()
        website_id = int(website_id_val) if website_id_val.isdigit() else None
        package_id = int(package_id_val) if package_id_val.isdigit() else None

        additional_requirements = clean_field('additional_requirements', 10000)
        intake_fields = [
            ("Industry", clean_field('industry', 150)),
            ("Primary website goal", clean_field('primary_goal', 200)),
            ("Current domain", clean_field('current_domain', 255)),
            ("Content readiness", clean_field('content_readiness', 200)),
            ("Initial catalogue size", clean_field('catalogue_size', 100)),
            ("Target launch date", clean_field('target_launch_date', 30)),
            ("Reference website", clean_field('reference_website', 500)),
            ("Privacy consent", f"Accepted at {datetime.now(timezone.utc).isoformat()}"),
        ]
        structured_brief = "\n".join(f"{label}: {value}" for label, value in intake_fields if value)
        additional_requirements = "\n\n".join(part for part in (structured_brief, additional_requirements) if part)
        estimated_budget = clean_field('estimated_budget', 100) or None

        if not full_name or not business_name or not whatsapp_number:
            flash('Please complete your Name, Business Name, and WhatsApp number.', 'danger')
            return redirect(request.url)

        if request.form.get('privacy_consent') != 'yes':
            flash('Please review and accept the Privacy Policy before submitting your enquiry.', 'danger')
            return redirect(request.url)

        if not re.fullmatch(r"[+0-9() .-]{7,50}", whatsapp_number):
            flash('Please enter a valid WhatsApp number, including its country code where necessary.', 'danger')
            return redirect(request.url)
        normalized_phone = clean_phone_number(whatsapp_number)
        if not 10 <= len(normalized_phone) <= 15:
            flash('Please enter a valid WhatsApp number, including its country code where necessary.', 'danger')
            return redirect(request.url)

        if email:
            from email_validator import validate_email, EmailNotValidError
            try:
                email = validate_email(email, check_deliverability=False).normalized
            except EmailNotValidError:
                flash('Please enter a valid email address or leave the email field empty.', 'danger')
                return redirect(request.url)

        if website_id is not None:
            selected_website = WebsiteProject.query.filter_by(id=website_id, is_published=True).first()
            if not selected_website:
                flash('The selected website concept is no longer available. Please choose another option.', 'danger')
                return redirect(request.url)

        if package_id is not None:
            selected_package = Package.query.filter_by(id=package_id, is_active=True).first()
            if not selected_package:
                flash('The selected package is unavailable. Please choose another option.', 'danger')
                return redirect(request.url)

        selected_addon_ids = request.form.getlist('addon_ids')
        if len(selected_addon_ids) > 30 or any(not item.isdigit() for item in selected_addon_ids):
            flash('Please review your selected add-ons and try again.', 'danger')
            return redirect(request.url)
        addon_ids = list(dict.fromkeys(int(item) for item in selected_addon_ids))
        selected_addons = AddOn.query.filter(AddOn.id.in_(addon_ids), AddOn.is_active.is_(True)).all() if addon_ids else []
        if len(selected_addons) != len(addon_ids):
            flash('One or more selected add-ons are unavailable. Please refresh the page and try again.', 'danger')
            return redirect(request.url)

        calculated_estimate = 0.0
        has_estimate = False
        if package_id is not None and selected_package.price is not None:
            calculated_estimate += float(selected_package.price)
            has_estimate = True

        enquiry = Enquiry(
            reference_code=Enquiry.generate_reference(),
            full_name=full_name,
            business_name=business_name,
            whatsapp_number=whatsapp_number,
            email=email,
            website_id=website_id,
            package_id=package_id,
            additional_requirements=additional_requirements,
            estimated_budget=estimated_budget,
            status=EnquiryStatus.NEW
        )
        db.session.add(enquiry)
        db.session.flush()

        for addon_obj in selected_addons:
            price_val = float(addon_obj.price) if addon_obj.price is not None else None
            if price_val is not None:
                calculated_estimate += price_val
                has_estimate = True
            db.session.add(EnquiryAddOn(
                enquiry_id=enquiry.id,
                add_on_id=addon_obj.id,
                price_at_enquiry=price_val
            ))

        enquiry.calculated_estimate = calculated_estimate if has_estimate else None
        db.session.commit()

        try:
            brand_name = SiteSetting.get('brand_name', 'PageBuilders')
            send_admin_enquiry_alert(enquiry, brand_name=brand_name)
            if enquiry.email:
                send_client_confirmation_email(enquiry, brand_name=brand_name)
        except Exception:
            pass

        return redirect(url_for('public.enquiry_confirmation', reference_code=enquiry.reference_code))

    return render_template(
        'public/contact.html',
        all_websites=all_websites,
        all_packages=all_packages,
        all_addons=all_addons,
        preselected_website=preselected_website,
        preselected_package=preselected_package
    )


@public_bp.route('/enquiry/confirmation/<reference_code>')
def enquiry_confirmation(reference_code):
    enquiry = Enquiry.query.filter_by(reference_code=reference_code).first_or_404()
    brand_phone = SiteSetting.get('whatsapp_number', '2348000000000')
    brand_name = SiteSetting.get('brand_name', 'PageBuilders')
    whatsapp_url = build_whatsapp_link(brand_phone, enquiry, brand_name)

    return render_template(
        'public/enquiry_confirmation.html',
        enquiry=enquiry,
        whatsapp_url=whatsapp_url
    )


@public_bp.route('/about')
def about():
    return render_template('public/about.html')


@public_bp.route('/faqs')
def faqs():
    return render_template('public/faqs.html')


@public_bp.route('/terms')
def terms():
    return render_template('public/terms.html')


@public_bp.route('/privacy')
def privacy():
    return render_template('public/privacy.html')


@public_bp.route('/client-agreement')
def client_agreement():
    return render_template('public/client_agreement.html')


@public_bp.route('/robots.txt')
def robots():
    content = "User-agent: *\nAllow: /\nDisallow: /admin/\nSitemap: " + request.url_root.rstrip('/') + "/sitemap.xml\n"
    response = make_response(content)
    response.headers["Content-Type"] = "text/plain"
    return response


@public_bp.route('/sitemap.xml')
def sitemap():
    projects = WebsiteProject.query.filter_by(is_published=True).all()
    categories = WebsiteCategory.query.filter_by(is_active=True).all()
    
    xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>']
    xml_parts.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
    
    base = request.url_root.rstrip('/')
    now_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
    # Core pages
    core_routes = [
        ('public.index', 'daily', '1.0'),
        ('public.about', 'monthly', '0.6'),
        ('public.faqs', 'monthly', '0.6'),
        ('public.catalogue', 'daily', '0.9'),
        ('public.packages', 'weekly', '0.8'),
        ('public.calculator', 'weekly', '0.8'),
        ('public.enquire', 'weekly', '0.8'),
    ]
    for r, freq, priority in core_routes:
        xml_parts.append(f'<url><loc>{base}{url_for(r)}</loc><lastmod>{now_str}</lastmod><changefreq>{freq}</changefreq><priority>{priority}</priority></url>')
        
    # Categories
    for cat in categories:
        cat_url = f"{base}{url_for('public.catalogue')}?category={cat.slug}"
        xml_parts.append(f'<url><loc>{cat_url}</loc><lastmod>{now_str}</lastmod><changefreq>weekly</changefreq><priority>0.7</priority></url>')

    # Individual Showcase Projects
    for p in projects:
        p_date = p.updated_at.strftime('%Y-%m-%d') if hasattr(p, 'updated_at') and p.updated_at else now_str
        xml_parts.append(f'<url><loc>{base}{url_for("public.showcase_detail", slug=p.slug)}</loc><lastmod>{p_date}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>')

    xml_parts.append('</urlset>')
    
    response = make_response("".join(xml_parts))
    response.headers["Content-Type"] = "application/xml; charset=utf-8"
    return response


@public_bp.route('/calculator', methods=['GET', 'POST'])
def calculator():
    packages = Package.query.filter_by(is_active=True).order_by(Package.display_order.asc()).all()
    addons = AddOn.query.filter_by(is_active=True).order_by(AddOn.display_order.asc()).all()
    projects = WebsiteProject.query.filter_by(is_published=True).order_by(WebsiteProject.title.asc()).all()

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        business_name = request.form.get('business_name', '').strip()
        whatsapp_number = request.form.get('whatsapp_number', '').strip()
        email = request.form.get('email', '').strip() or None
        package_id_val = request.form.get('package_id', '').strip()
        package_id = int(package_id_val) if package_id_val and package_id_val.isdigit() else None
        website_id_val = request.form.get('website_id', '').strip()
        website_id = int(website_id_val) if website_id_val and website_id_val.isdigit() else None
        additional_notes = request.form.get('additional_notes', '').strip()
        selected_addon_ids = request.form.getlist('addon_ids')

        if not full_name or not business_name or not whatsapp_number:
            flash('Please provide your Name, Business Name, and WhatsApp number to lock in your project estimate.', 'warning')
            return redirect(url_for('public.calculator'))

        calculated_estimate = 0.0
        has_estimate = False
        if package_id:
            pkg = db.session.get(Package, package_id)
            if pkg and pkg.price:
                calculated_estimate += float(pkg.price)
                has_estimate = True

        enquiry = Enquiry(
            reference_code=Enquiry.generate_reference(),
            full_name=full_name,
            business_name=business_name,
            whatsapp_number=whatsapp_number,
            email=email,
            website_id=website_id,
            package_id=package_id,
            additional_requirements=additional_notes or "Submitted via Interactive Project Cost Calculator",
            status=EnquiryStatus.NEW
        )
        db.session.add(enquiry)
        db.session.flush()

        for aid_str in selected_addon_ids:
            try:
                aid = int(aid_str)
                addon_obj = db.session.get(AddOn, aid)
                if addon_obj:
                    price_val = float(addon_obj.price) if addon_obj.price is not None else None
                    if price_val:
                        calculated_estimate += price_val
                        has_estimate = True
                    ea = EnquiryAddOn(enquiry_id=enquiry.id, add_on_id=aid, price_at_enquiry=price_val)
                    db.session.add(ea)
            except (ValueError, TypeError):
                continue

        enquiry.calculated_estimate = calculated_estimate if has_estimate else None
        db.session.commit()

        # Resend alert emails
        try:
            brand_name = SiteSetting.get('brand_name', 'PageBuilders')
            send_admin_enquiry_alert(enquiry, brand_name=brand_name)
            if enquiry.email:
                send_client_confirmation_email(enquiry, brand_name=brand_name)
        except Exception:
            pass

        return redirect(url_for('public.enquiry_confirmation', reference_code=enquiry.reference_code))

    return render_template(
        'public/calculator.html',
        packages=packages,
        addons=addons,
        projects=projects
    )


@public_bp.route('/enquiry/<reference_code>/pdf')
def enquiry_pdf(reference_code):
    enquiry = Enquiry.query.filter_by(reference_code=reference_code).first_or_404()
    pdf_buffer = generate_enquiry_pdf(enquiry)
    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"Proposal_{enquiry.reference_code}.pdf",
        mimetype='application/pdf'
    )


@public_bp.after_request
def track_visitation(response):
    """
    Logs visitor requests automatically for analytics and attaches session cookie.
    Only tracks GET requests with successful (2xx/3xx) status codes.
    Excludes static files, admin routes, and file downloads.
    """
    try:
        if request.method != 'GET':
            return response

        path = request.path
        if any(path.startswith(p) for p in ['/static', '/api', '/admin']) or any(path.endswith(ext) for ext in ['.pdf', '.png', '.jpg', '.jpeg', '.svg', '.ico', '.js', '.css', '.map']):
            return response

        if response.status_code >= 400:
            return response

        page_title = 'Page'
        project_id = None
        if path == '/':
            page_title = 'Home Page'
        elif path == '/catalogue':
            page_title = 'Showroom Catalogue'
        elif path == '/packages':
            page_title = 'Packages & Pricing'
        elif path == '/calculator':
            page_title = 'Project Cost Estimator'
        elif path in ['/contact', '/enquire']:
            page_title = 'Contact & Consultation'
        elif path.startswith('/preview/'):
            slug = path.split('/preview/')[-1]
            page_title = f"Live Demo: {slug.replace('-', ' ').title()}"
        elif path.startswith('/showcase/'):
            return response
        elif '/confirm/' in path:
            page_title = 'Enquiry Confirmation'

        session_id = record_site_visit(path=path, page_title=page_title, project_id=project_id)

        if not request.cookies.get('_v_sid') and session_id:
            response.set_cookie(
                '_v_sid',
                session_id,
                max_age=60 * 60 * 24 * 365,
                httponly=True,
                samesite='Lax'
            )
    except Exception:
        pass

    return response

