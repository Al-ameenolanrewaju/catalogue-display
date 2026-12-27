from datetime import datetime, timezone
from app.extensions import db


class WebsiteView(db.Model):
    """Legacy/Showcase specific view tracker."""
    __tablename__ = 'website_views'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('website_projects.id', ondelete='CASCADE'), nullable=False, index=True)
    ip_hash = db.Column(db.String(64), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    project = db.relationship('WebsiteProject', back_populates='views')

    def __repr__(self):
        return f'<WebsiteView project={self.project_id} at {self.created_at}>'


class SiteVisit(db.Model):
    """
    Comprehensive site-wide visitation and traffic tracking.
    Captures visitor sessions, page paths, device types, acquisition channels, and timestamps.
    """
    __tablename__ = 'site_visits'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(64), nullable=True, index=True)
    path = db.Column(db.String(255), nullable=False, index=True)
    page_title = db.Column(db.String(120), nullable=True)
    project_id = db.Column(db.Integer, db.ForeignKey('website_projects.id', ondelete='SET NULL'), nullable=True, index=True)

    ip_hash = db.Column(db.String(64), nullable=True, index=True)
    user_agent = db.Column(db.String(255), nullable=True)
    device_type = db.Column(db.String(32), default='Desktop', index=True)  # Desktop, Mobile, Tablet
    browser = db.Column(db.String(32), default='Other')  # Chrome, Safari, Edge, Firefox, etc.

    referrer = db.Column(db.String(255), nullable=True)
    referrer_channel = db.Column(db.String(64), default='Direct', index=True)  # Direct, WhatsApp, Google Search, Instagram, Facebook, LinkedIn, X / Twitter, Other

    country = db.Column(db.String(64), default='Nigeria', index=True)
    country_code = db.Column(db.String(8), default='NG', index=True)

    utm_source = db.Column(db.String(64), nullable=True)
    utm_medium = db.Column(db.String(64), nullable=True)
    utm_campaign = db.Column(db.String(64), nullable=True)

    is_bot = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    project = db.relationship('WebsiteProject', backref=db.backref('site_visits', lazy='dynamic'))

    @property
    def country_flag(self):
        code = (self.country_code or 'NG').upper()
        flags = {
            'NG': '🇳🇬', 'US': '🇺🇸', 'GB': '🇬🇧', 'UK': '🇬🇧',
            'CA': '🇨🇦', 'GH': '🇬🇭', 'KE': '🇰🇪', 'ZA': '🇿🇦',
            'DE': '🇩🇪', 'FR': '🇫🇷', 'IN': '🇮🇳', 'AE': '🇦🇪',
            'CN': '🇨🇳', 'JP': '🇯🇵', 'AU': '🇦🇺', 'BR': '🇧🇷',
            'EG': '🇪🇬', 'RW': '🇷🇼', 'IE': '🇮🇪', 'NL': '🇳🇱'
        }
        return flags.get(code, '🌐')

    def __repr__(self):
        return f'<SiteVisit {self.path} ({self.device_type}, {self.country}) at {self.created_at}>'
