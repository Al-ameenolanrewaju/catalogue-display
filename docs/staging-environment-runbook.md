# ApexCraft Studios — No-New-Database Test Runbook

## Non-negotiable environment constraints

- Do not create, provision, request or attach any new database.
- Do not connect this branch or its tests to the production database.
- Do not modify existing database instances, production records, credentials or Render settings.
- Do not create or deploy a Render staging service without separate explicit approval.
- Use local SQLite files populated only with synthetic test data, plus GitHub Actions.
- Never copy production customer enquiries, admin password hashes, credentials or personal data into tests.

The connected Render production service remains on `master`, with automatic deployment enabled. Keep all work on `feat/apexcraft-legal-pages` until release approval. Do not change the production service's branch, environment variables, database URL or deploy settings to test a feature branch.

## Test environment

Use the repository's existing Python dependencies and pytest configuration:
- Install: `pip install -r requirements.txt`
- Test command: `pytest -q`
- Test data: synthetic fixtures only.
- Database: a temporary/local SQLite file or SQLite in-memory database, as configured by the test fixture.
- Email: mock or disable outbound email; never send test messages to real customers.
- WhatsApp/payment integrations: mock provider calls; never initiate real transactions.

Before running tests, inspect the test fixture and application configuration to confirm that the test database URL is explicitly SQLite and that no production environment variables are loaded. If the test suite attempts to access a non-SQLite database or external service, stop and correct the test configuration rather than proceeding.

## Local and GitHub Actions test sequence

1. Check out `feat/apexcraft-legal-pages`.
2. Install the pinned requirements in an isolated environment.
3. Confirm the test configuration selects SQLite and synthetic test data.
4. Run `pytest -q` and record the exact commit SHA, test count and result.
5. Verify the public routes: About, FAQs, Contact, Terms, Privacy and Client Agreement.
6. Verify calculator/package/add-on behavior against test-only SQLite records.
7. Verify Admin authentication and package/add-on editing with test users.
8. Submit a synthetic enquiry and verify it is visible in the test Admin interface.
9. Verify email and WhatsApp integrations through mocks or controlled local stubs only.
10. Generate a quotation PDF from synthetic enquiry data and check totals.
11. Check responsive templates, navigation, footer links, validation, error states, robots.txt, sitemap.xml and canonical metadata where covered by the test environment.
12. Inspect logs and test output for leaked secrets, personal data or unexpected external requests.
13. Record defects and evidence in the launch-readiness register.

GitHub Actions must run on the feature branch and pull request. A passing workflow is evidence for that exact commit only; rerun after any subsequent change.

## Optional manual browser review

If a separate browser-only preview can be made available without creating infrastructure, connecting a database or changing production settings, it may be used only after verifying that it has no production credentials or data. Otherwise, defer manual hosted review. Do not treat local tests as proof of a hosted deployment.

## Production release controls

- Keep PR #1 open and draft until all roadmap gates are satisfied.
- Do not merge to `master` while Render automatic deployment is enabled unless the user has explicitly approved the release.
- Before eventual production release, review the exact final PR head, confirm a backup and rollback procedure, and obtain explicit release approval.
- After an approved release, manually update existing package/add-on records through Admin because the seed function only inserts missing records.
- Run production smoke tests only after explicit release approval. Do not create test enquiries or transactions in production without approval.

## Current limitation

There is no isolated hosted staging environment currently approved for this project. Hosted staging is deferred under the user's no-new-database instruction. Continue with local SQLite synthetic-data tests, GitHub Actions, code review and static/template checks. This is not a substitute for a future approved hosted acceptance test; record that limitation clearly and do not claim hosted staging has passed.
