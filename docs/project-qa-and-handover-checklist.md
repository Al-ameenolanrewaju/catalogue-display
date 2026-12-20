# ApexCraft Studios — Project QA and Handover Checklist

> Complete for every client build. Record evidence or a test note for each critical item. A checked box means the test was actually completed, not merely planned.

## Project controls

- [ ] Signed project agreement and scope appendix stored in the restricted client folder.
- [ ] Approved quotation and deposit payment reconciled.
- [ ] Package, page limit, item limit, add-ons and revision rounds recorded.
- [ ] Client content and image-use rights received.
- [ ] Domain and hosting ownership/billing responsibility recorded.
- [ ] No production credentials stored in GitHub issues, source code or ordinary notes.

## Content and scope

- [ ] Correct business name, logo, colours and contact details.
- [ ] Correct page list and navigation.
- [ ] Product/service titles, descriptions, prices and images reviewed.
- [ ] Item count within the purchased package or approved change order.
- [ ] Categories, filters and variants behave as agreed.
- [ ] Placeholder/demo content removed or clearly labelled.
- [ ] No unsupported claims, copied assets or unlicensed images.

## Functional testing

- [ ] Homepage and every agreed page load.
- [ ] Navigation, footer and internal links work.
- [ ] Contact/enquiry form validates and submits.
- [ ] Enquiry reaches the intended admin/client destination.
- [ ] WhatsApp links open the correct business number with a sensible message.
- [ ] Product details, image galleries and variants work.
- [ ] Search, category filters and pagination work where included.
- [ ] Cart, checkout, payment, accounts, booking or dashboard functions tested only if purchased and in scope.
- [ ] Error, empty and success states are understandable.
- [ ] No unintended test records or customer data remain.

## Responsive and accessibility checks

- [ ] Small mobile screen checked.
- [ ] Larger mobile/tablet screen checked.
- [ ] Desktop screen checked.
- [ ] No horizontal overflow or clipped content.
- [ ] Buttons and form controls are usable by touch and keyboard.
- [ ] Images have appropriate alternative text where meaningful.
- [ ] Text contrast and heading structure reviewed.
- [ ] Page performance and image sizes reviewed.

## Technical and security checks

- [ ] HTTPS and SSL confirmed on the final domain.
- [ ] Production environment variables are set in the host dashboard, not source control.
- [ ] Database migrations applied and reviewed.
- [ ] Database backup completed before launch where supported.
- [ ] Restore process understood; restore test performed if promised.
- [ ] Admin authentication and role permissions tested.
- [ ] CSRF, form validation and rate limiting reviewed where applicable.
- [ ] No debug mode or development server enabled in production.
- [ ] Health endpoint and application logs reviewed.
- [ ] Sitemap, robots.txt, canonical URL and page metadata checked where applicable.
- [ ] Email delivery and notification routing tested where included.

## Client review and revisions

- [ ] Staging URL shared securely.
- [ ] Client feedback collected in one consolidated submission.
- [ ] Revision round count recorded.
- [ ] Out-of-scope requests quoted as a change order.
- [ ] Client written staging approval recorded.

## Launch gate

- [ ] Final balance reconciled as received.
- [ ] DNS and domain control confirmed.
- [ ] Production environment reviewed.
- [ ] Final backup taken where supported.
- [ ] Production smoke tests completed.
- [ ] Contact and enquiry path tested on production domain.
- [ ] No critical/high-severity issues remain unresolved.
- [ ] Rollback owner and rollback steps identified.

## Handover

- [ ] Website URL and key page list supplied.
- [ ] Admin access provided securely where included.
- [ ] Source/repository access supplied where agreed.
- [ ] Client ownership of domain, hosting and third-party accounts confirmed.
- [ ] Renewal dates and recurring provider charges explained.
- [ ] Basic content update instructions supplied where applicable.
- [ ] Support window start and end dates supplied.
- [ ] Maintenance plan offered separately; no automatic enrolment.
- [ ] Final invoice/receipt issued.
- [ ] Client acceptance and handover date recorded.

## Sign-off

Internal QA owner: __________________ Date: __________

Client staging approval: ______________ Date: __________

Production launch approval: ___________ Date: __________

Handover completed by: _______________ Date: __________

Outstanding non-critical items: [LIST / OWNER / TARGET DATE]
