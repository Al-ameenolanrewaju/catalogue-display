import os
from flask import current_app
from app.extensions import db
from app.models import (
    AdminUser, WebsiteCategory, WebsiteProject, Package, PackageFeature, AddOn, SiteSetting
)


def seed_database():
    """Populates initial database content according to the PRD."""
    
    # 1. Admin User
    admin_user = AdminUser.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = AdminUser(
            username=os.environ.get('ADMIN_USERNAME', 'admin'),
            email=os.environ.get('ADMIN_EMAIL', 'admin@catalogue.com')
        )
        admin_password = os.environ.get('ADMIN_PASSWORD', '').strip()
        if not admin_password:
            if current_app.testing:
                admin_password = 'pagebuilders-test-only-password'
            else:
                raise RuntimeError('Set a unique ADMIN_PASSWORD before creating the administrator account.')
        admin_user.set_password(admin_password)
        db.session.add(admin_user)
        print("Created default admin user.")

    # 2. Site Settings (Brand identity)
    default_settings = [
        ('brand_name', 'PageBuilders', 'Configurable Brand Name'),
        ('brand_tagline', 'Turn Browsers Into Buyers With High-Converting Websites', 'Brand Tagline'),
        ('hero_title', 'Your Business Deserves More Than Just a Social Media Page.', 'Hero Main Headline'),
        ('hero_subtitle', 'Professional websites designed to help Nigerian and global businesses showcase products, build rock-solid credibility, and generate paying customers 24/7.', 'Hero Supporting Copy'),
        ('whatsapp_number', '2348039281144', 'Main Business WhatsApp for Direct Inquiries'),
        ('contact_phone', '+234 803 928 1144', 'Public Phone Number'),
        ('contact_email', 'hello@your-verified-domain.example', 'Public Contact Email'),
        ('office_address', '', 'Office / City Location'),
        ('currency_symbol', '₦', 'Default Currency Symbol'),
        ('instagram_url', '', 'Instagram Profile'),
        ('twitter_url', '', 'X / Twitter Profile'),
        ('linkedin_url', '', 'LinkedIn Profile'),
        ('facebook_url', '', 'Facebook Page')
    ]
    for key, val, desc in default_settings:
        if not db.session.get(SiteSetting, key):
            s = SiteSetting(key=key, value=val, description=desc)
            db.session.add(s)

    # 3. Categories
    categories_data = [
        ('Fashion and Clothing', 'fashion-and-clothing', 'Apparel, footwear, bespoke tailoring, and luxury accessory boutiques.', 1),
        ('Electronics and Gadgets', 'electronics-and-gadgets', 'Smartphones, audio gear, computer hardware, and smart appliances.', 2),
        ('Furniture', 'furniture', 'Modern home decor, office furnishings, interior woodwork, and architectural living.', 3),
        ('Automotive', 'automotive', 'Car dealerships, auto spare parts, vehicle diagnostics, and fleet leasing.', 4),
        ('General E-commerce', 'general-e-commerce', 'Multi-department retail stores, supermarkets, and general merchandise.', 5),
        ('Business Websites', 'business-websites', 'Corporate firms, legal practices, consulting agencies, and professional services.', 6),
        ('Custom Web Applications', 'custom-web-applications', 'SaaS platforms, logistics management, client portals, and bespoke workflow tools.', 7),
    ]
    category_map = {}
    for name, slug, desc, order in categories_data:
        cat = WebsiteCategory.query.filter_by(slug=slug).first()
        if not cat:
            cat = WebsiteCategory(name=name, slug=slug, description=desc, display_order=order, is_active=True)
            db.session.add(cat)
            db.session.flush()
        category_map[slug] = cat

    # 4. Packages
    packages_data = [
        {
            'name': 'Basic Website',
            'slug': 'basic',
            'description': 'A clean, mobile-friendly online presence for small businesses that need a professional website and a direct enquiry channel.',
            'price': 30000.0,
            'is_recommended': False,
            'display_order': 1,
            'features': [
                ('Up to 3 custom pages', True),
                ('Up to 10 products or portfolio items', True),
                ('Mobile-responsive layout', True),
                ('WhatsApp contact button', True),
                ('Basic contact form', True),
                ('Basic on-page SEO', True),
                ('SSL configuration where supported by hosting', True),
                ('1 consolidated revision round', True),
                ('3–5 business days delivery after deposit and receipt of content', True),
                ('7 days post-launch bug-fix support', True),
                ('Online payment gateway integration', False),
                ('Shopping cart and checkout', False),
                ('Customer accounts or custom admin dashboard', False),
            ]
        },
        {
            'name': 'Standard Website',
            'slug': 'standard',
            'description': 'A richer business catalogue for growing brands that need organised products, customer enquiries, and a polished web presence.',
            'price': 50000.0,
            'is_recommended': True,
            'display_order': 2,
            'features': [
                ('Up to 5 custom pages', True),
                ('Up to 30 products or portfolio items', True),
                ('Product or service categories', True),
                ('Mobile-responsive layout', True),
                ('WhatsApp enquiry and ordering links', True),
                ('Contact form', True),
                ('Basic SEO and social sharing setup', True),
                ('SSL configuration where supported by hosting', True),
                ('2 consolidated revision rounds', True),
                ('5–7 business days delivery after deposit and receipt of content', True),
                ('14 days post-launch bug-fix support', True),
                ('Online payment gateway integration', False),
                ('Shopping cart and checkout', False),
            ]
        },
        {
            'name': 'Premium Website',
            'slug': 'premium',
            'description': 'An expanded catalogue experience for established businesses that need more content capacity, filtering, and a stronger enquiry journey.',
            'price': 80000.0,
            'is_recommended': False,
            'display_order': 3,
            'features': [
                ('Up to 8 custom pages', True),
                ('Up to 60 products or portfolio items', True),
                ('Advanced catalogue layout', True),
                ('Product categories and filtering', True),
                ('Enhanced enquiry experience', True),
                ('WhatsApp integration', True),
                ('SEO and social sharing setup', True),
                ('SSL configuration where supported by hosting', True),
                ('3 consolidated revision rounds', True),
                ('7–10 business days delivery after deposit and receipt of content', True),
                ('30 days post-launch bug-fix support', True),
                ('Priority support during the project', True),
                ('Online payment gateway, cart, and checkout', False),
            ]
        },
        {
            'name': 'Enterprise & Custom Web Applications',
            'slug': 'custom',
            'description': 'Custom-scoped web applications, advanced commerce, integrations, portals, and backend systems priced after discovery.',
            'price': None,
            'is_recommended': False,
            'display_order': 4,
            'features': [
                ('Bespoke requirements discovery and written scope', True),
                ('Custom frontend, backend, and database development', True),
                ('API and third-party integrations as scoped', True),
                ('Role-based access and admin tools as scoped', True),
                ('Project-specific delivery schedule and support terms', True),
                ('Custom quotation after technical assessment', True),
            ]
        }
    ]

    for pdata in packages_data:
        pkg = Package.query.filter_by(slug=pdata['slug']).first()
        if not pkg:
            pkg = Package(
                name=pdata['name'],
                slug=pdata['slug'],
                description=pdata['description'],
                price=pdata['price'],
                is_recommended=pdata['is_recommended'],
                display_order=pdata['display_order'],
                is_active=True
            )
            db.session.add(pkg)
            db.session.flush()

            for order, (ftext, finc) in enumerate(pdata['features']):
                pf = PackageFeature(
                    package_id=pkg.id,
                    feature_text=ftext,
                    is_included=finc,
                    display_order=order
                )
                db.session.add(pf)

    # 5. Customisation Add-ons
    addons_data = [
        ('Online Payment Integration', 'Accept Visa, Mastercard, Verve, Bank Transfers, and USSD seamlessly via Paystack or Flutterwave.', 35000.0, 1),
        ('Shopping Cart & Automated Checkout', 'Enable customers to add multiple items to a cart, apply coupon discounts, and calculate delivery fees.', 45000.0, 2),
        ('Customer Accounts & Order Portal', 'Allow customers to register, track order statuses, view download history, and manage shipping addresses.', 40000.0, 3),
        ('WhatsApp Instant Ordering Bot', 'One-click checkout that generates a structured order invoice directly to your business WhatsApp chat.', 25000.0, 4),
        ('Online Booking & Reservation Engine', 'Interactive calendar booking for consultations, test drives, hotel rooms, or appointments with instant confirmation.', 40000.0, 5),
        ('Client Admin Content Dashboard', 'Simple web dashboard allowing your non-technical team to upload new products, change prices, and post updates.', 50000.0, 6),
        ('Advanced Analytics & Sales Conversion Tracking', 'Google Tag Manager, Meta Pixel, and visual weekly sales reporting to see where your customers come from.', 30000.0, 7),
        ('Additional Custom Pages (Batch of 3)', 'Three extra custom designed pages (e.g. Careers, Case Studies, Terms, FAQ, Pricing breakdown).', 25000.0, 8),
        ('Monthly Maintenance & Security Retainer', '₦30,000 per month. Includes routine application and dependency updates where applicable, scheduled backups, uptime checks, basic security checks, and up to 3 hours of minor content or configuration updates per month. Excludes hosting, domain renewals, paid third-party services, new features, and major redesigns.', 30000.0, 9),
    ]

    for aname, adesc, aprice, aorder in addons_data:
        if not AddOn.query.filter_by(name=aname).first():
            addon = AddOn(
                name=aname,
                description=adesc,
                price=aprice,
                display_order=aorder,
                is_active=True
            )
            db.session.add(addon)

    db.session.commit()

    # Showcase projects are intentionally not seeded. Only publish projects
    # that have been genuinely built, reviewed and approved for public display.
    # Existing database rows are not modified by this seed routine.

    # Automated tests need controlled fixtures to exercise catalogue, detail,
    # preview and enquiry flows. These synthetic projects are created only when
    # Flask is explicitly running in TESTING mode; they are never seeded in
    # normal development or production environments.
    if current_app.testing:
        test_projects = [
            {
                'title': 'Aura Atelier Luxury Fashion',
                'slug': 'aura-atelier-luxury-fashion',
                'category_slug': 'fashion-and-clothing',
                'intended_business_type': 'Synthetic test fashion store',
                'short_description': 'Synthetic fixture for automated tests only.',
                'full_description': 'This is test-only content, not a real client project.',
                'live_demo_url': 'https://example.test/aura-preview',
            },
            {
                'title': 'Velocity Apex Motors & Dealership',
                'slug': 'velocity-apex-motors',
                'category_slug': 'automotive',
                'intended_business_type': 'Synthetic test dealership',
                'short_description': 'Synthetic fixture for automated tests only.',
                'full_description': 'This is test-only content, not a real client project.',
                'live_demo_url': 'https://example.test/vehicle-preview',
            },
        ]
        for item in test_projects:
            if not WebsiteProject.query.filter_by(slug=item['slug']).first():
                category = category_map.get(item['category_slug'])
                db.session.add(WebsiteProject(
                    title=item['title'],
                    slug=item['slug'],
                    category_id=category.id if category else None,
                    intended_business_type=item['intended_business_type'],
                    short_description=item['short_description'],
                    full_description=item['full_description'],
                    live_demo_url=item['live_demo_url'],
                    is_featured=True,
                    is_published=True,
                ))

    # Testimonials are intentionally not seeded. Only publish reviews received
    # from real clients with their permission through the Admin dashboard.

    db.session.commit()
    print("Database successfully populated with rich catalogue seed data.")
