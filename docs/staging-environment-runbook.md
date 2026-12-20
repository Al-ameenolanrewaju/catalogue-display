# ApexCraft Studios — Catalogue Platform Staging Runbook

## Current production configuration verified

The connected Render workspace currently has one catalogue-display web service:
- Repository: `Al-ameenolanrewaju/catalogue-display`
- Production branch: `master`
- Automatic deploy on commit: enabled
- Pull-request previews: disabled
- Public URL: `https://catalogue-display.onrender.com`
- Existing service environment variable names include `DATABASE_URL`, `SECRET_KEY`, admin credentials and Resend settings. Secret values are not copied into this document.

Do not change the production service's branch, environment variables, database URL or deploy settings to test a feature branch.

## Staging must be isolated

Before staging is created, provision:
1. A separate Render web service connected to `feat/apexcraft-legal-pages`.
2. A separate staging PostgreSQL database, with no connection to production.
3. A new random staging `SECRET_KEY`.
4. A unique staging admin account/password.
5. Staging-only email credentials or disabled outbound email.
6. A staging hostname and HTTPS.
7. A tested backup and rollback procedure.

Never copy production database credentials into staging. Never copy production customer enquiries, admin password hashes, or personal data into staging. Use synthetic test records.

## Service configuration

Use the repository's current app entry point and requirements:
- Runtime: Python
- Build: `pip install -r requirements.txt`
- Start: `gunicorn run:app`
- Branch: `feat/apexcraft-legal-pages`
- Region: Frankfurt, matching the current catalogue service where possible.

Before creating the service, verify the latest code's startup behavior, migration requirements, health endpoint, environment variable requirements and database initialization. Do not assume `db.create_all()` is a safe migration strategy for a populated database.

Configure the following in the staging service dashboard with staging-only values:
- `DATABASE_URL`: staging-only PostgreSQL internal URL
- `SECRET_KEY`: newly generated random secret
- `FLASK_ENV`: staging/test configuration appropriate to the app
- `ADMIN_USERNAME`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`: unique staging administrator
- `RESEND_API_KEY` and sender: staging-only or omit/disable outbound messages until explicitly tested
- Other required app-specific settings discovered from the code.

Do not commit secrets to GitHub or place them in PR descriptions.

## Staging test sequence

1. Confirm service starts and health endpoint returns healthy.
2. Confirm database schema/migrations complete without data loss.
3. Sign in to admin; verify role protection and logout.
4. Verify package and add-on create/edit/deactivate behavior.
5. Verify public prices are read from the database.
6. Submit an enquiry with synthetic test details.
7. Confirm the enquiry is stored and visible to admin.
8. Verify email and WhatsApp links using controlled test recipients only.
9. Generate a quotation PDF and verify package/add-on totals.
10. Test About, FAQs, Contact, Terms, Privacy and Client Agreement routes.
11. Test responsive layouts, navigation, footer and all links.
12. Verify robots.txt, sitemap.xml and canonical metadata.
13. Check logs, error handling and security headers.
14. Delete test enquiries and test records from staging only.
15. Record evidence and outstanding defects in the launch-readiness register.

## Production release controls

- Keep PR #1 open and draft until all roadmap gates are satisfied.
- Do not merge to `master` while Render auto-deploy is enabled.
- Before eventual production release, take and verify a database backup, review the exact final PR head, confirm rollback steps and obtain explicit release approval.
- After release, manually update existing package/add-on records through Admin because the seed function only inserts missing records.
- Run production smoke tests and reconcile any test records immediately.

## Current blocker

The connected Render workspace does not currently expose a separate staging service or staging database for this project. A staging service cannot safely be provisioned until a separate PostgreSQL database and new staging-only secret/admin values are available. Do not use production credentials as a shortcut.
