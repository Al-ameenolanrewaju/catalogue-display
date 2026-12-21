# ApexCraft Studios — Client Onboarding and Delivery Workflow

**Internal operating procedure.** Use this checklist for each client project. Do not begin chargeable development until the accepted quotation/agreement and initial payment are recorded.

## 1. Lead intake and qualification

Use `docs/client-content-intake-questionnaire.md` to collect the brief after qualification. Store the completed response and supplied assets in the restricted client folder, not in a public GitHub issue. Capture:
- Client's full name, business name, WhatsApp number and email.
- Industry and primary website goal.
- Catalogue concept or design reference selected.
- Preferred package and requested add-ons.
- Current domain and whether the client controls its registrar account.
- Content readiness: logo, business copy, product/service names, descriptions, prices and images.
- Initial catalogue quantity and required pages.
- Reference websites, special features and integrations.
- Desired launch date and budget range.

Confirm whether the request fits Basic, Standard or Premium. Treat payment processing, cart/checkout, customer accounts, booking, admin dashboards, custom APIs and advanced workflows as separately scoped add-ons or Enterprise work.

## 2. Qualification checklist

Before preparing a quotation:
- Confirm the business and decision-maker.
- Confirm that the website goal is clear.
- Confirm whether the client needs a catalogue/enquiry site or a transactional e-commerce store.
- Check requested pages and catalogue item count against the package limits.
- Identify content gaps and third-party dependencies.
- Confirm whether the client already owns a domain and hosting account.
- Flag any requested functionality that requires a custom quote.
- Confirm that the requested timeline is realistic.

Do not promise search rankings, sales, third-party uptime, payment-provider approval or functionality that is not written into the scope.

## 3. Quotation, agreement and invoice

1. Select the package and add-ons in the estimator or admin quotation flow.
2. Review the estimate, delivery range, included scope and exclusions.
3. Issue the quotation with a 14-day validity period unless a different period is stated.
4. Prepare the project-specific Agreement and Appendix A using docs/client-agreement-template.md.
5. Send the quotation, agreement and deposit invoice/payment request together.
6. Record written acceptance and the cleared 50% deposit.
7. Issue a receipt for each payment received and update the project ledger.

The remaining 50% is due after staging approval and before production launch and final handover. Domain, hosting and third-party costs are separate unless specifically included.

## 4. Project workspace

Create one project record and one private client folder.

Create one private GitHub Project for internal work tracking when the repository owner enables/authorises the Projects capability. The board has not yet been created; the current GitHub integration exposes issue management but no project-board creation action. Until then, use the issue templates in `.github/ISSUE_TEMPLATE/` and the status field below to track work without claiming a board exists.

Suggested project board columns:
1. New lead
2. Brief review
3. Scope / quote sent
4. Agreement pending
5. Deposit pending
6. Ready for content
7. In development
8. Internal QA
9. Client review
10. Final balance pending
11. Ready to launch
12. Live / handover
13. Support window
14. Maintenance (optional)
15. Closed / lost

Suggested project folder:
- 01-contract-and-quote/
- 02-client-content/
- 03-design-and-references/
- 04-development-and-qa/
- 05-handover-and-support/

Store credentials in a password manager or the relevant provider's secure access system. Do not put passwords, API keys or payment credentials in GitHub issues, source code or ordinary project notes.

## 5. Development and client review

- Confirm the final page list and content checklist.
- Build from the selected catalogue template or agreed custom design.
- Keep all code changes on a project branch until tested.
- Test the agreed pages on mobile, tablet and desktop.
- Test enquiry forms, WhatsApp links, navigation, catalogue filters, images, links and any paid add-ons.
- Check page titles, descriptions, favicon, robots.txt and sitemap where relevant.
- Share a staging URL and ask for one consolidated feedback submission per revision round.
- Record each revision round and any out-of-scope change in writing.
- Obtain written staging approval.

## 6. Final payment, launch and handover

Before production launch:
- Confirm staging approval.
- Confirm final 50% payment has cleared.
- Confirm domain and hosting are controlled by the client.
- Confirm DNS, SSL and production configuration.
- Take a final backup where supported.
- Run smoke tests on the production domain.
- Provide the agreed source files/repository access, admin credentials and operating notes where included in the scope.
- Provide domain/hosting renewal responsibility and support expiry date.
- Issue final receipt and handover checklist.

## 7. Post-launch support and maintenance

The package's post-launch period covers bug fixes for agreed deliverables only. It does not include new features, new pages, bulk content uploads, third-party outages or work caused by unsupported changes.

Offer the optional ₦30,000/month maintenance retainer only under a separate written acceptance. It includes up to 3 hours of minor updates plus the checks listed in docs/pricing-maintenance-and-delivery.md. Hosting, domain and paid third-party services remain separate.

## 8. Project tools

### GitHub issue templates

The repository now includes:
- `client-project.yml` — a client project summary with package, scope reference, stage and control checks.
- `task.yml` — a delivery task with acceptance criteria, owner and due date.
- `bug.yml` — a reproducible defect / QA finding with severity and evidence.
- `config.yml` — disables blank issues and reminds users to keep private client details out of GitHub.

Use one parent client-project issue and link child task / defect issues to it. Keep client legal documents, payment evidence, personal contact details and all credentials in restricted systems. GitHub issues should contain only an internal project reference and the minimum non-sensitive summary needed for team coordination.


Keep the operating stack lightweight:
- **Project tracking:** GitHub Projects or Issues, one project per client, with clear task owners and due dates.
- **Client files:** a restricted-access client folder in a cloud drive; share only the files needed for that project.
- **Communication:** one agreed WhatsApp/email thread per client; confirm scope changes and approvals in writing.
- **Code and backups:** private Git repository and a documented backup/handover process.
- **Payments:** numbered quotation, deposit/final payment request and receipt; reconcile each payment against the project reference.

A tool is not a substitute for written approval. Keep scope, payment and launch decisions in the project record.
