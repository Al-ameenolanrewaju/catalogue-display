import os
import pytest
from app import create_app
from app.config import Config
from app.extensions import db
from app.models import (
    AdminUser, WebsiteCategory, WebsiteProject, Package, 
    AddOn, Enquiry, EnquiryStatus, SiteSetting, Testimonial, SiteVisit
)
from seeds.seed_data import seed_database
from app.services.whatsapp import clean_phone_number, generate_whatsapp_message, build_whatsapp_link

ADMIN_TEST_PASSWORD = 'gridline-test-only-password'


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    SERVER_NAME = 'localhost'


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv('ADMIN_PASSWORD', 'gridline-test-only-password')
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed_database()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_health_endpoint(client):
    response = client.get('/health')

    assert response.status_code == 200
    assert response.json == {'status': 'ok'}


def test_public_routes(client):
    """Verifies that all public pages render successfully."""
    # 1. Homepage
    res = client.get('/')
    assert res.status_code == 200
    assert b"Your Business Deserves More Than Just a Social Media Page" in res.data
    assert b"Featured Website Showcases" in res.data
    assert b"Frequently Asked Questions" in res.data

    # About and dedicated FAQ pages
    about_res = client.get('/about')
    assert about_res.status_code == 200
    assert b"About GRIDLINE" in about_res.data
    faqs_res = client.get('/faqs')
    assert faqs_res.status_code == 200
    assert b"Frequently Asked Questions" in faqs_res.data
    assert b"50% deposit" in faqs_res.data

    # 2. Catalogue
    res = client.get('/catalogue')
    assert res.status_code == 200
    assert b"Explore Website Designs" in res.data
    assert b"Aura Atelier Luxury Fashion" in res.data

    # 3. Packages page
    res = client.get('/packages')
    assert res.status_code == 200
    assert b"Website Packages & Transparent Pricing" in res.data
    assert b"Basic Website" in res.data
    assert b"Standard Website" in res.data

    # 4. Contact / Enquiry page
    res = client.get('/contact')
    assert res.status_code == 200
    assert b"Request Your Website Quotation" in res.data

    # 5. Legal information pages
    terms_res = client.get('/terms')
    assert terms_res.status_code == 200
    assert b"Terms &amp; Conditions" in terms_res.data
    assert b"Federal Republic of Nigeria" in terms_res.data

    privacy_res = client.get('/privacy')
    assert privacy_res.status_code == 200
    assert b"Privacy Policy" in privacy_res.data
    assert b"Your rights" in privacy_res.data

    agreement_res = client.get('/client-agreement')
    assert agreement_res.status_code == 200
    assert b"Website Development Agreement" in agreement_res.data
    assert b"Project Scope Schedule" in agreement_res.data

    # Legal links are available in the shared footer.
    assert b"/terms" in terms_res.data
    assert b"/privacy" in privacy_res.data
    assert b"/client-agreement" in agreement_res.data

    # 6. Robots & Sitemap
    assert client.get('/robots.txt').status_code == 200
    assert client.get('/sitemap.xml').status_code == 200


def test_package_pricing_and_scope_are_seeded(client, app):
    """Keeps the published entry packages aligned with the approved price and scope."""
    with app.app_context():
        expected = {
            'basic': (30000.0, 'Up to 3 custom pages'),
            'standard': (50000.0, 'Up to 5 custom pages'),
            'premium': (80000.0, 'Up to 8 custom pages'),
        }
        for slug, (price, feature_text) in expected.items():
            package = Package.query.filter_by(slug=slug).first()
            assert package is not None
            assert package.price == price
            assert feature_text in [feature.feature_text for feature in package.features]
        enterprise = Package.query.filter_by(slug='custom').first()
        assert enterprise is not None
        assert enterprise.price is None


def test_catalogue_search_and_filter(client):
    """Verifies searching and category filtering in the catalogue."""
    # Search by keyword
    res = client.get('/catalogue?q=Fashion')
    assert res.status_code == 200
    assert b"Aura Atelier" in res.data

    # Filter by category
    res = client.get('/catalogue?category=automotive')
    assert res.status_code == 200
    assert b"Velocity Apex Motors" in res.data

    # Sort
    res = client.get('/catalogue?sort=newest')
    assert res.status_code == 200


def test_showcase_detail_and_live_preview(client):
    """Verifies showcase detail view and live demo iframe frame."""
    project = WebsiteProject.query.filter_by(slug='aura-atelier-luxury-fashion').first()
    assert project is not None

    res = client.get(f'/showcase/{project.slug}')
    assert res.status_code == 200
    assert project.title.encode('utf-8') in res.data
    assert b"Get a Website Like This" in res.data
    assert b"Desktop" in res.data
    assert b"Mobile" in res.data

    # Live demo frame
    preview_res = client.get(f'/preview/{project.slug}')
    assert preview_res.status_code == 200
    assert b"Live Interactive Demo" in preview_res.data
    assert b'data-demo-url="https://example.test/aura-preview"' in res.data
    assert b"https://example.test/aura-preview" in res.data
    assert b"preview.ng" not in res.data
    assert b"open the demo in a new tab" in preview_res.data
    assert b"Open demo" in preview_res.data
    assert b"d-none d-sm-inline-flex" not in preview_res.data
    assert b"allow-popups-to-escape-sandbox" in preview_res.data
    assert b"allow-top-navigation-by-user-activation" in preview_res.data


def test_enquiry_submission_and_whatsapp(client):
    """Tests client enquiry submission, calculations, and WhatsApp link generation."""
    project = WebsiteProject.query.first()
    package = Package.query.filter_by(slug='standard').first()
    addon = AddOn.query.first()

    post_data = {
        'full_name': 'Adebayo Johnson',
        'business_name': 'Adebayo Global Ltd',
        'whatsapp_number': '08023456789',
        'privacy_consent': 'yes',
        'email': 'adebayo@gmail.com',
        'website_id': str(project.id),
        'package_id': str(package.id),
        'addon_ids': [str(addon.id)],
        'additional_requirements': 'Need payment integration with Paystack.',
        'industry': 'Fashion retail',
        'primary_goal': 'Show products and receive enquiries',
        'current_domain': 'example.ng',
        'content_readiness': 'Some content is ready',
        'catalogue_size': '11–30 items',
        'target_launch_date': '2027-01-15',
        'reference_website': 'https://example.com',
        'estimated_budget': '₦50,000 - ₦80,000'
    }

    res = client.post('/enquire', data=post_data, follow_redirects=True)
    assert res.status_code == 200
    assert b"Enquiry Received" in res.data
    assert b"Continue to WhatsApp with Enquiry Details" in res.data

    # Check database record
    enquiry = Enquiry.query.filter_by(whatsapp_number='08023456789').first()
    assert enquiry is not None
    assert enquiry.business_name == 'Adebayo Global Ltd'
    assert enquiry.package_id == package.id
    assert enquiry.website_id == project.id
    assert enquiry.status == EnquiryStatus.NEW
    assert 'Industry: Fashion retail' in enquiry.additional_requirements
    assert 'Initial catalogue size: 11–30 items' in enquiry.additional_requirements
    assert 'Privacy consent: Accepted at ' in enquiry.additional_requirements
    assert len(enquiry.addons) == 1

    # Verify calculated estimate
    expected_total = float(package.price) + float(addon.price)
    assert enquiry.calculated_estimate == expected_total

    # Verify WhatsApp message generator
    wa_msg = generate_whatsapp_message(enquiry, brand_name='GRIDLINE')
    assert "Adebayo Global Ltd" in wa_msg
    assert enquiry.reference_code in wa_msg
    assert package.name in wa_msg


def test_enquiry_rejects_invalid_email_and_unavailable_selections(client, app):
    """Rejects malformed contact details and IDs that are not publicly selectable."""
    package = Package.query.filter_by(slug='standard').first()
    addon = AddOn.query.first()
    base_data = {
        'full_name': 'Test Lead',
        'business_name': 'Test Business',
        'whatsapp_number': '08012345678',
        'privacy_consent': 'yes',
        'package_id': str(package.id),
    }

    invalid_email = dict(base_data, email='not-an-email')
    response = client.post('/enquire', data=invalid_email, follow_redirects=True)
    assert response.status_code == 200
    assert b'valid email address' in response.data

    invalid_package = dict(base_data, email='', package_id='99999999')
    response = client.post('/enquire', data=invalid_package, follow_redirects=True)
    assert response.status_code == 200
    assert b'selected package is unavailable' in response.data

    invalid_addon = dict(base_data, email='', addon_ids=['99999999'])
    response = client.post('/enquire', data=invalid_addon, follow_redirects=True)
    assert response.status_code == 200
    assert b'selected add-ons are unavailable' in response.data

    with app.app_context():
        assert Enquiry.query.count() == 0


def test_admin_can_download_deposit_and_balance_invoices(client, app):
    client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)
    with app.app_context():
        package = Package.query.filter_by(slug='standard').first()
        enquiry = Enquiry(
            reference_code='ENQ-INVOICE-001',
            full_name='Invoice Client',
            business_name='Invoice Business',
            whatsapp_number='08011112222',
            package_id=package.id,
            calculated_estimate=50000.0,
            status=EnquiryStatus.NEW
        )
        db.session.add(enquiry)
        db.session.commit()
        enquiry_id = enquiry.id

    deposit = client.get(f'/admin/enquiries/{enquiry_id}/invoice?stage=deposit')
    assert deposit.status_code == 200
    assert deposit.mimetype == 'application/pdf'
    assert deposit.data.startswith(b'%PDF')

    balance = client.get(f'/admin/enquiries/{enquiry_id}/invoice?stage=balance')
    assert balance.status_code == 200
    assert balance.mimetype == 'application/pdf'
    assert balance.data.startswith(b'%PDF')


def test_admin_authentication_and_dashboard(client):
    """Tests admin authentication, session guarding, and dashboard metrics."""
    # Attempt unauthorized access
    unauth_res = client.get('/admin/', follow_redirects=True)
    assert b"Please log in to access the administration dashboard" in unauth_res.data

    # Login with wrong credentials
    bad_login = client.post('/admin/login', data={'identity': 'admin', 'password': 'wrongpassword'}, follow_redirects=True)
    assert b"Invalid username/email or password" in bad_login.data

    # Login with correct credentials
    good_login = client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)
    assert good_login.status_code == 200
    assert b"Dashboard Overview" in good_login.data
    assert b"Published Showcases" in good_login.data


def test_admin_crud_operations(client):
    """Tests administrative CRUD: websites, categories, packages, add-ons, enquiry updates, and settings."""
    # Login first
    client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)

    # The admin form exposes a DNS preflight and a manual-open verification step.
    form_res = client.get('/admin/websites/new')
    assert form_res.status_code == 200
    assert b"Check demo URL" in form_res.data
    assert b"dns.google/resolve" in form_res.data
    assert b"Open in new tab" in form_res.data
    assert b"cannot guarantee the server is online" in form_res.data

    # 1. Create a new website showcase
    new_website_data = {
        'title': 'Solaris Green Energy Portal',
        'category_id': '1',
        'intended_business_type': 'Solar Inverter Retailers & Installers',
        'short_description': 'Clean solar product catalogue with power capacity estimator.',
        'full_description': 'A tailored showroom for solar companies to calculate load requirements.',
        'live_demo_url': 'https://example.com/demo',
        'features': 'Load Calculator\nBattery Spec Sheet\nWhatsApp Consultation',
        'primary_image_url': 'https://images.unsplash.com/photo-1509391365360-2e959784a276',
        'is_featured': True,
        'is_published': True
    }
    create_res = client.post('/admin/websites/new', data=new_website_data, follow_redirects=True)
    assert create_res.status_code == 200
    created_proj = WebsiteProject.query.filter_by(title='Solaris Green Energy Portal').first()
    assert created_proj is not None
    assert len(created_proj.features) == 3

    # Toggle publish status
    toggle_res = client.post(f'/admin/websites/{created_proj.id}/toggle-status', follow_redirects=True)
    assert toggle_res.status_code == 200
    db.session.refresh(created_proj)
    assert created_proj.is_published is False

    # 2. Add Category
    cat_res = client.post('/admin/categories', data={
        'name': 'Healthcare & Pharmacy',
        'description': 'Hospitals, medical clinics, and pharmacy stores.',
        'display_order': 10,
        'is_active': True
    }, follow_redirects=True)
    assert cat_res.status_code == 200
    assert WebsiteCategory.query.filter_by(name='Healthcare & Pharmacy').first() is not None

    # 3. Create Package
    pkg_res = client.post('/admin/packages/new', data={
        'name': 'Ultimate Enterprise Portal',
        'slug': 'ultimate-enterprise',
        'description': 'Full stack bespoke platform.',
        'price': '850000',
        'is_recommended': True,
        'display_order': 5,
        'is_active': True,
        'features': 'Full Stack Portal\nCustom API\n- Excluded Item'
    }, follow_redirects=True)
    assert pkg_res.status_code == 200
    new_pkg = Package.query.filter_by(slug='ultimate-enterprise').first()
    assert new_pkg is not None
    assert new_pkg.price == 850000.0

    # 4. Update Enquiry Status & Add Internal Note
    enquiry = Enquiry(
        reference_code='ENQ-TEST-001',
        full_name='Test Client',
        business_name='Test Business',
        whatsapp_number='08011112222',
        status=EnquiryStatus.NEW
    )
    db.session.add(enquiry)
    db.session.commit()

    # Update status to Quotation Sent
    status_res = client.post(f'/admin/enquiries/{enquiry.id}/update-status', data={'status': EnquiryStatus.QUOTATION_SENT}, follow_redirects=True)
    assert status_res.status_code == 200
    db.session.refresh(enquiry)
    assert enquiry.status == EnquiryStatus.QUOTATION_SENT

    # Add note
    note_res = client.post(f'/admin/enquiries/{enquiry.id}/add-note', data={'note_text': 'Followed up on WhatsApp.'}, follow_redirects=True)
    assert note_res.status_code == 200
    db.session.refresh(enquiry)
    assert len(enquiry.notes) >= 2  # status audit note + custom note

    # 5. Site Settings (Configurable brand identity without code changes)
    settings_res = client.post('/admin/settings', data={
        'brand_name': 'ElevateCraft Digital Showroom',
        'brand_tagline': 'Nigeria No. 1 Client Acquisition Platform',
        'hero_title': 'Transform Your Business With a Standalone Website Showroom',
        'hero_subtitle': 'Showcase real products and close clients online.',
        'whatsapp_number': '2348099998888',
        'contact_phone': '+234 809 999 8888',
        'contact_email': 'contact@elevatecraft.ng',
        'office_address': 'Ikeja GRA, Lagos, Nigeria',
        'currency_symbol': '₦',
        'instagram_url': 'https://instagram.com/elevatecraft',
        'twitter_url': '',
        'linkedin_url': '',
        'facebook_url': ''
    }, follow_redirects=True)
    assert settings_res.status_code == 200
    assert SiteSetting.get('brand_name') == 'ElevateCraft Digital Showroom'
    assert SiteSetting.get('whatsapp_number') == '2348099998888'

    # Check updated brand appears on public page without code edit!
    home_res = client.get('/')
    assert b"ElevateCraft Digital Showroom" in home_res.data


def test_resend_email_service(app, monkeypatch):
    """Verifies that Resend email dispatch functions handle configuration states and formatting gracefully."""
    from app.services.email_service import send_admin_enquiry_alert, send_client_confirmation_email
    import resend

    with app.app_context():
        enquiry = Enquiry(
            full_name="Emeka Adeleke",
            business_name="Adeleke Fashion",
            whatsapp_number="08012345678",
            email="emeka@example.com",
            additional_requirements="Need Paystack and WhatsApp checkout.",
            reference_code="ENQ-TEST-1234"
        )
        db.session.add(enquiry)
        db.session.commit()

        # 1. Without API key configured -> returns False safely, does not crash
        monkeypatch.delenv('RESEND_API_KEY', raising=False)
        assert send_admin_enquiry_alert(enquiry) is False
        assert send_client_confirmation_email(enquiry) is False

        # 2. Mock Resend send with active key
        monkeypatch.setenv('RESEND_API_KEY', 're_test_mock_key_12345')
        monkeypatch.setenv('ADMIN_NOTIFICATION_EMAIL', 'staff@test.com')

        sent_calls = []

        def mock_send(params):
            sent_calls.append(params)
            return {"id": "msg_mock_123"}

        monkeypatch.setattr(resend.Emails, 'send', mock_send)

        # Test admin alert
        assert send_admin_enquiry_alert(enquiry, brand_name="GRIDLINE") is True
        assert len(sent_calls) == 1
        assert "New Website Lead" in sent_calls[0]["subject"]
        assert sent_calls[0]["to"] == ["staff@test.com"]
        assert enquiry.full_name in sent_calls[0]["html"]

        # Test client confirmation
        assert send_client_confirmation_email(enquiry, brand_name="GRIDLINE") is True
        assert len(sent_calls) == 2
        assert "We Received Your Website Inquiry" in sent_calls[1]["subject"]
        assert sent_calls[1]["to"] == [enquiry.email]


def test_calculator_estimator(client):
    """Verifies that the Interactive Cost & Project Estimator loads and handles form submission."""
    # 1. GET /calculator
    res = client.get('/calculator')
    assert res.status_code == 200
    assert b"Calculate Your Custom Website Project" in res.data
    assert b"Choose Your Website Foundation" in res.data
    assert b"Select Add-On Modules" in res.data
    assert b"Send Estimate to WhatsApp" in res.data

    # 2. POST /calculator (submit project scope)
    pkg = Package.query.filter_by(slug='standard').first()
    addon = AddOn.query.first()
    assert pkg is not None

    post_data = {
        'full_name': 'Babatunde Fashola',
        'business_name': 'Prime Logistics Solutions',
        'whatsapp_number': '+2348023456789',
        'email': 'tunde@primelogistics.ng',
        'package_id': str(pkg.id),
        'addon_ids': [str(addon.id)] if addon else [],
        'additional_notes': 'Need express delivery within 5 days.'
    }
    submit_res = client.post('/calculator', data=post_data, follow_redirects=False)
    assert submit_res.status_code == 302
    assert '/enquiry/' in submit_res.headers['Location']

    enquiry = Enquiry.query.filter_by(business_name='Prime Logistics Solutions').first()
    assert enquiry is not None
    assert enquiry.package_id == pkg.id
    assert enquiry.calculated_estimate is not None
    assert enquiry.calculated_estimate >= pkg.price


def test_pdf_proposal_generation(client):
    """Verifies official PDF proposal generation for clients and administration."""
    # Create test enquiry
    pkg = Package.query.filter_by(slug='standard').first()
    enquiry = Enquiry(
        reference_code=Enquiry.generate_reference(),
        full_name='Folake <b> Coker',
        business_name='Tiffany <b>Couture',
        whatsapp_number='2348011122233',
        email='folake@tiffanycouture.com',
        package_id=pkg.id if pkg else None,
        additional_requirements='Bespoke showcase <b>with untrusted markup and no closing tag.'
    )
    db.session.add(enquiry)
    db.session.commit()

    # 1. Public client download
    res = client.get(f'/enquiry/{enquiry.reference_code}/pdf')
    assert res.status_code == 200
    assert res.headers['Content-Type'] == 'application/pdf'
    assert f'Proposal_{enquiry.reference_code}.pdf' in res.headers['Content-Disposition']
    assert res.data.startswith(b'%PDF')

    # 2. Admin download
    client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)
    admin_pdf_res = client.get(f'/admin/enquiries/{enquiry.id}/pdf')
    assert admin_pdf_res.status_code == 200
    assert admin_pdf_res.headers['Content-Type'] == 'application/pdf'
    assert admin_pdf_res.data.startswith(b'%PDF')


def test_testimonials_crud_and_rendering(client):
    """Verifies that testimonials render on homepage and can be managed via Admin CRUD."""
    from app.models import Testimonial

    # 1. No fabricated testimonials appear before a real review is added.
    res = client.get('/')
    assert res.status_code == 200
    assert b"What Business Owners Say" not in res.data
    assert b"Funke Adeleke" not in res.data

    # 2. Admin login & access testimonials list
    client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)
    list_res = client.get('/admin/testimonials')
    assert list_res.status_code == 200
    assert b"Client Testimonials &amp; Reviews" in list_res.data

    # 3. Create testimonial
    create_res = client.post('/admin/testimonials/new', data={
        'client_name': 'Kolawole Johnson',
        'client_role_company': 'CEO, Kola Motors Ltd',
        'project_type': 'Automotive Dealership Showroom',
        'rating': '5',
        'content': 'Remarkable speed and attention to mobile usability. Customer inquiries on WhatsApp increased by 60%.',
        'avatar_url': '',
        'is_featured': True,
        'display_order': 0
    }, follow_redirects=True)
    assert create_res.status_code == 200
    assert b"Kola Motors Ltd" in create_res.data

    # A testimonial entered by Admin is then rendered publicly.
    public_home = client.get('/')
    assert b"What Business Owners Say" in public_home.data
    assert b"Kolawole Johnson" in public_home.data

    test_item = Testimonial.query.filter_by(client_name='Kolawole Johnson').first()
    assert test_item is not None
    assert test_item.rating == 5

    # 4. Edit testimonial
    edit_res = client.post(f'/admin/testimonials/{test_item.id}/edit', data={
        'client_name': 'Kolawole Johnson Updated',
        'client_role_company': 'CEO, Kola Motors International',
        'project_type': 'Automotive Dealership Showroom',
        'rating': '5',
        'content': 'Updated review content.',
        'avatar_url': '',
        'is_featured': True,
        'display_order': 1
    }, follow_redirects=True)
    assert edit_res.status_code == 200
    assert b"Kola Motors International" in edit_res.data

    # 5. Delete testimonial
    del_res = client.post(f'/admin/testimonials/{test_item.id}/delete', follow_redirects=True)
    assert del_res.status_code == 200
    assert Testimonial.query.filter_by(id=test_item.id).first() is None


def test_promo_banner_functionality(client):
    """Verifies that the top promo announcement banner renders and is toggleable via Admin."""
    # 1. Default banner is visible
    res = client.get('/')
    assert res.status_code == 200
    assert b"sitePromoBanner" in res.data
    assert b"Introductory catalogue website pricing" in res.data
    assert b"Domain registration and hosting are billed separately" in res.data

    # 2. Admin disables promo banner (checkbox unchecked in browser means key is omitted)
    client.post('/admin/login', data={'identity': 'admin', 'password': 'gridline-test-only-password'}, follow_redirects=True)
    settings_data = {
        'brand_name': 'GRIDLINE',
        'brand_tagline': 'Turn Browsers Into Buyers',
        'hero_title': 'Your Business Deserves More',
        'hero_subtitle': 'Professional websites designed to help businesses.',
        'whatsapp_number': '2348000000000',
        'contact_phone': '+234 800 000 0000',
        'contact_email': 'hello@your-verified-domain.example',
        'office_address': 'Lagos, Nigeria',
        'currency_symbol': '₦',
        # promo_banner_active omitted to simulate unchecked checkbox
        'promo_banner_text': 'Disabled banner text',
        'promo_banner_badge': 'OFF',
        'promo_banner_link': '/packages'
    }
    client.post('/admin/settings', data=settings_data, follow_redirects=True)

    # 3. Check public site no longer displays banner
    disabled_res = client.get('/')
    assert b"sitePromoBanner" not in disabled_res.data


def test_visitation_tracking_and_analytics(client):
    """Verifies that visitation is automatically logged, classified, tracks country, and displays in admin analytics."""
    # 1. Simulate mobile visitor from WhatsApp (in Nigeria)
    headers = {
        'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
        'Referer': 'https://l.whatsapp.com/',
        'CF-IPCountry': 'NG'
    }
    res = client.get('/', headers=headers)
    assert res.status_code == 200
    assert '_v_sid' in res.headers.get('Set-Cookie', '')

    # 2. Check that visit was logged with accurate classification and country
    visit = SiteVisit.query.filter_by(referrer_channel='WhatsApp', country_code='NG').first()
    assert visit is not None
    assert visit.device_type == 'Mobile'
    assert visit.browser == 'Safari'
    assert visit.country == 'Nigeria'
    assert visit.country_flag == '🇳🇬'

    # 3. Simulate desktop visitor from United States to cost estimator
    desk_headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://www.google.com/',
        'CF-IPCountry': 'US'
    }
    res2 = client.get('/calculator', headers=desk_headers)
    assert res2.status_code == 200

    calc_visit = SiteVisit.query.filter_by(path='/calculator', country_code='US').first()
    assert calc_visit is not None
    assert calc_visit.device_type == 'Desktop'
    assert calc_visit.browser == 'Chrome'
    assert calc_visit.country == 'United States'
    assert calc_visit.country_flag == '🇺🇸'

    # 4. Admin accesses Analytics Dashboard
    client.post('/admin/login', data={'identity': 'admin', 'password': ADMIN_TEST_PASSWORD}, follow_redirects=True)
    analytics_res = client.get('/admin/analytics')
    assert analytics_res.status_code == 200
    assert b"Traffic &amp; Visitation Intelligence" in analytics_res.data or b"Traffic & Visitation Intelligence" in analytics_res.data
    assert b"Geographic Visitor Origin" in analytics_res.data
    assert b"Daily Visitation Trend" in analytics_res.data
    assert b"Acquisition Channels" in analytics_res.data
    assert b"Top Visited Pages" in analytics_res.data

    # 5. Export analytics CSV
    export_res = client.get('/admin/analytics/export?range=30d')
    assert export_res.status_code == 200
    assert export_res.mimetype == 'text/csv'
    assert b"Country" in export_res.data
    assert b"Path,Page Title,Device Type" in export_res.data





def test_admin_website_form_displays_all_validation_errors(client):
    """Invalid website submissions explain every validation failure to the admin."""
    client.post('/admin/login', data={
        'identity': 'admin',
        'password': ADMIN_TEST_PASSWORD
    }, follow_redirects=True)

    response = client.post('/admin/websites/new', data={
        'title': 'Validation Test Showcase',
        'category_id': '1',
        'intended_business_type': 'Retail Business',
        'short_description': '',
        'full_description': 'A complete description for this test project.',
        'live_demo_url': 'not-a-valid-url',
        'primary_image_url': '',
        'gallery_image_urls': ''
    })

    assert response.status_code == 200
    assert b'Please correct the following errors before saving:' in response.data
    assert b'Short Description:' in response.data
    assert b'Live Demo URL:' in response.data
    assert b'Invalid URL' in response.data
    assert WebsiteProject.query.filter_by(title='Validation Test Showcase').first() is None



def test_admin_accepts_valid_multilevel_live_demo_domain(client):
    """A valid HTTPS URL on a .com.ng domain must pass live demo validation."""
    client.post('/admin/login', data={
        'identity': 'admin',
        'password': ADMIN_TEST_PASSWORD
    }, follow_redirects=True)

    response = client.post('/admin/websites/new', data={
        'title': 'Valid Demo URL Test',
        'category_id': '1',
        'intended_business_type': 'Logistics Business',
        'short_description': 'A valid demo URL validation test.',
        'full_description': 'A complete description for this test project.',
        'live_demo_url': 'https://afrigen.com.ng',
        'primary_image_url': '',
        'gallery_image_urls': ''
    })

    assert response.status_code in (302, 303)
    project = WebsiteProject.query.filter_by(title='Valid Demo URL Test').first()
    assert project is not None
    assert project.live_demo_url == 'https://afrigen.com.ng'
