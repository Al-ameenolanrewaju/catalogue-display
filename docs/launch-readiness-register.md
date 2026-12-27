# PageBuilders — Launch Readiness Register

**Updated:** 27 December 2026  
**Status:** Internal working register. No PR has been merged and no Render deployment has been triggered.

## 1. Commercial foundations

| Workstream | Status | Evidence / next action |
|---|---|---|
| Introductory package pricing | Drafted | Basic ₦30,000; Standard ₦50,000; Premium ₦80,000; Enterprise custom. Prices remain editable in Admin → Packages. |
| Add-on pricing | Drafted | Existing add-on list remains admin-editable. Confirm each price and exact deliverable before launch. |
| Package scope | Drafted | Page/item limits, revisions, delivery estimates and bug-fix periods documented. Update existing production package records manually through Admin → Packages after the approved release. |
| Maintenance plan | Drafted | ₦30,000/month, up to 3 hours minor updates, routine checks; hosting/domain/paid services/new features excluded. |
| Competitor comparison | Researched | Published competitor prices and source URLs in docs/pricing-maintenance-and-delivery.md. Recheck before publishing. |
| Actual project economics | Not validated | Track real hours, costs, revisions and margin over first 3–5 paid projects. |

## 2. Legal and payment documents

| Workstream | Status | Evidence / next action |
|---|---|---|
| Terms & Conditions | Starter draft | Public page exists on PR branch. Nigerian lawyer review required. |
| Privacy Policy | Starter draft | Public page exists on PR branch. Confirm actual data collection, processors, retention, cookies, contact and rights handling with counsel. |
| Client agreement | Template drafted | docs/client-agreement-template.md. Requires Nigerian legal review and project-specific scope schedule before signing. |
| Invoice/payment request | Template and PDF route drafted | docs/invoice-template.md. Verify invoice numbering, tax wording, bank details, receipts and payment reconciliation. |
| Payment terms | Defined | 50% deposit before work; 50% after staging approval and before production launch/handover. |
| Business legal identity | Pending | Confirm registered/trading entity name, address, registration details and tax status before issuing binding documents. |

## 3. Delivery operations

| Workstream | Status | Evidence / next action |
|---|---|---|
| Enquiry intake | Implemented; automated tests passed | Server-side checks now validate required contact details, WhatsApp number, optional email, active package/add-on selections and published showcase selections. The form requires explicit project-contact privacy consent (not marketing consent), and the acceptance timestamp is retained in the existing enquiry brief field without adding a database column. Test submissions use in-memory SQLite only; no production DB, real email or real WhatsApp dispatch is used for testing. |
| Qualification and quotation workflow | Documented | docs/client-onboarding-and-delivery-workflow.md. |
| Project tracking | Issue templates added; board pending | Added client-project, task and defect issue forms under `.github/ISSUE_TEMPLATE/`. The connected GitHub tools expose issue management but not project-board creation; no board is claimed as created. Create/enable a private Project board when owner-level Projects access is available. |
| Client content collection | Template added | `docs/client-content-intake-questionnaire.md` now captures client identity, goals, signed scope, brand assets, page content, catalogue data, integrations, rights and readiness. Still needs a real-client dry run. |
| Revision and approval process | Documented | Consolidated feedback per revision round; staging approval before final payment. |
| QA and handover | Documented | Repeatable release checklist added in docs/project-qa-and-handover-checklist.md; complete it with evidence for each client project. |
| Maintenance delivery | Documented | Separate opt-in monthly service; acceptance and monthly report templates now added in docs/maintenance-service-acceptance.md and docs/monthly-maintenance-report.md. |

## 4. Showroom and sample websites

The five actual catalogue repositories are clothing, furniture, phones/gadgets, electronics and cars. See docs/showcase-repository-verification.md. Older production databases may still contain fictional showroom concepts with third-party ThemeForest preview URLs; these are not the five actual projects and must not be presented as PageBuilders-built live demos. Normal seed runs now skip fictional showcase projects and testimonials; synthetic showcase fixtures are restricted to Flask TESTING mode. Homepage and catalogue show a clear empty state when no verified projects are published. Existing database showcase/testimonial rows have not been accessed or changed and still require a read-only Admin audit before launch.

| Showcase | Repository | Current verification |
|---|---|---|
| Clothing | clothing-website | Latest draft PR #41 has passing CI on its branch; main branch's previous CI run failed. Do not merge without reviewing PR and staging. |
| Furniture | Furnitures | Latest draft PR #2 has passing CI on its branch; main branch's previous CI run failed. Do not merge without reviewing PR and staging. |
| Phones & gadgets | phone-and-gadgets | Latest draft PR #2 has passing CI on its branch; main branch's previous CI run failed. Do not merge without reviewing PR and staging. |
| Electronics | electronics | Active branch is feature/electronics-storefront. CI enablement PR #6 is draft; no run found for its head commit. |
| Cars | car-website | Recent main-branch test workflows passed. Still requires visual, responsive, content and production checks. |

Before presenting these as client-ready examples:
- Replace all placeholder/demo listings with clearly labelled illustrative data or real authorised client content.
- Verify mobile layouts and every primary navigation/CTA.
- Test owner/admin login, product editing, image uploads, enquiry/WhatsApp flows, filters, and database isolation.
- Verify domain mapping, SSL, backups, health endpoints, environment variables and Render start commands.
- Confirm that each sample site has a stable public demo URL and does not expose real customer or owner information.

## 5. Website showroom and public presence

| Workstream | Status | Next action |
|---|---|---|
| About, FAQs and legal routes | Added on PR branch | Staging review and legal review. |
| Contact page and enquiry form | Updated on PR branch; automated verification passed | Added required project-contact privacy consent, server-side validation for phone/email and active selections, and HTML escaping for user-provided content in Resend emails. Confirmation copy no longer promises a two-hour response or calls a planning estimate an official proposal. The Resend integration is covered with mocked success responses and missing-key handling in the automated suite; no real email was sent. Verify delivery to controlled test accounts and confirm business contact details before launch. |
| Portfolio/showcase | Needs correction | Five real repositories are documented in docs/showcase-repository-verification.md, but public deployment URLs are not verified. Existing seeded ThemeForest concepts/testimonial-like records require audit before public launch. |
| Google Business Profile | Eligibility gate identified | Google requires in-person customer contact during stated hours; online-only businesses are ineligible. Create only if PageBuilders qualifies as a real storefront or eligible service-area business; never use a virtual/unsupported address. |
| Instagram | Not confirmed | Public search did not establish an official PageBuilders account. Verify handle availability and distinct brand identity before creating. |
| TikTok | Not confirmed | Public search did not establish an official PageBuilders account. Verify handle availability and distinct brand identity before creating. |
| LinkedIn | Not confirmed | Public search did not establish an official PageBuilders page. Verify handle/name availability and distinct brand identity before creating. |
| WhatsApp Business | Not confirmed | Configure greeting, away message, quick replies, catalogue and business hours. |
| Testimonials | Code safeguard added; existing records unaudited | New seeds no longer insert fictional reviews; homepage renders only Admin-managed records. Audit existing records and retain only genuine, permissioned client feedback. |

PageBuilders is the selected trading brand and your-verified-domain.example is the intended website domain. This repository update does not constitute CAC, trademark or domain-ownership clearance. Before public promotion, verify the registered business identity, domain ownership and DNS/SSL, Nigerian trademark position, and distinct social handles. No social profiles have been created or modified.

## 6. Lead generation and launch

- Initial Abuja prospect research is in docs/prospect-list-and-launch-offer.md. Treat it as a research shortlist, not verified active buying intent. Recheck every business, website status and contact before outreach.
- No prospects have been contacted as part of this register.
- Prepare and approve individual outreach messages before sending.
- Soft launch should begin only after the live website, enquiry route, packages, legal notices, payment process and showcase links have passed final checks.
- Track qualified enquiries, quotations, deposits, delivered projects, actual hours, lead sources and testimonials.
- Public launch follows successful soft-launch fixes.

## 7. Release and deployment gates

**Do not merge or deploy until all of these gates are satisfied:**

1. Review PR #1 diff and confirm no unrelated or unintended changes.
2. CI test suite passes on the exact final PR head commit.
3. Resolve outstanding reviews and confirm mergeability.
4. Legal professional reviews Terms, Privacy Policy and Agreement.
5. Confirm business identity, contact details, tax and invoice particulars.
6. Verify all five showcase repositories and their deployment configuration; review the four open draft PRs separately.
7. Run the no-new-database test process in docs/staging-environment-runbook.md using local SQLite with synthetic data and GitHub Actions. Hosted staging is deferred; do not create a database or alter production infrastructure. Record hosted acceptance testing as an outstanding release limitation.
8. Update existing production package/add-on records via Admin only after approved release; never rely on seed data to overwrite existing records.
9. Confirm backup and rollback plan, environment variables, domain/SSL, email delivery and monitoring.
10. Obtain explicit release approval before merging to master or triggering production deployment.

## 8. Current repository status

- Catalogue repository: https://github.com/Al-ameenolanrewaju/catalogue-display
- Working branch: feat/apexcraft-legal-pages
- Draft PR: https://github.com/Al-ameenolanrewaju/catalogue-display/pull/1
- Latest push and pull-request CI runs for PR #1 on commit `f365d0120a5c8dfdd199aef2edc4345fcc31faf4`: both completed successfully. The pull-request Flask test job log confirms **14 passed in 3.34s**, including mocked Resend dispatch, missing API-key handling, enquiry validation, invoice PDFs and malformed PDF markup escaping.
- PR remains draft, unmerged; master unchanged by this work.
- Render production service is configured to deploy from `master`; automatic deploy is enabled, and PR previews are disabled. The currently live deploy is still on the existing `master` commit (`2ae5bac24f98fa34d8f584b273860b3310dbf610`).
- No hosted staging environment is approved. Under the user's explicit no-new-database instruction, do not create a database, staging service or change Render infrastructure. Use local SQLite with synthetic data and GitHub Actions as documented in docs/staging-environment-runbook.md. Hosted acceptance testing remains outstanding and must not be represented as passed.
- The existing seed showroom records use third-party ThemeForest preview URLs and fictional concepts; these do not represent the five actual catalogue repositories. See docs/showcase-repository-verification.md.
- Render production deployment: not triggered.

