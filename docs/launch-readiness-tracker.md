# ApexCraft Studios — Launch Readiness Tracker

**Last reviewed:** 20 December 2026  
**Release rule:** Do not merge or deploy the catalogue website or the sample storefronts until all required launch gates below are complete and explicitly approved.

## Roadmap status

| Step | Workstream | Current status | Release gate / remaining action |
|---|---|---|---|
| 1 | Pricing | Defined | Approved starter package and add-on prices are in the estimator. Verify live database values after the final release; all prices remain editable in Admin. |
| 2 | Contract, terms and privacy | Drafted | Nigerian legal practitioner must review and approve the legal pages and client agreement. Fill in verified legal business identity, address and contact details. |
| 3 | Package inclusions | Defined | Basic, Standard, Premium and Enterprise scopes are documented. Verify the live Admin → Packages records and package-to-calculator/PDF consistency. |
| 4 | Hosting and maintenance | Defined | Hosting/domain are separate. Maintenance retainer is ₦30,000/month with a three-hour minor-update cap. Finalise the maintenance service schedule and operational support hours. |
| 5 | Competitor and delivery economics | Researched / estimated | Recheck competitor prices before public launch. Track actual delivery hours and costs on the first paid projects; current hours are planning estimates. |
| 6 | Five catalogue demonstrations and testimonials | Demonstration codebases exist | Verify each public demo URL, responsive behaviour, sample content, enquiry/WhatsApp flow and owner-dashboard access. Obtain genuine testimonials only after completed customer projects and written permission. |
| 7 | Showroom, About, FAQs and contact | Implemented on release branch | Run live browser QA on desktop/mobile, verify contact destinations and enquiry submission/notification, and check all navigation/footer links. |
| 8 | Client delivery operations | Documented | Adopt a real project board, secure client-file process, payment ledger, approval records, backup and handover checklist. Keep credentials out of GitHub. |
| 9 | Marketing channels | Copy and setup checklist drafted | Set up and verify Instagram, TikTok, LinkedIn, WhatsApp Business and an eligible Google Business Profile. Add correct business contact details and the live showroom URL. |
| 10 | Prospect list and launch offer | Initial shortlist drafted | Revalidate each prospect's business identity, website status and public contact channel immediately before outreach. Obtain approval of recipient list and personalised messages before sending. |
| 11 | Soft launch and public launch | Not started | Complete all previous gates, publish only after production QA, monitor enquiries and errors, then fix issues before wider promotion. |

## Sample catalogue repositories

The five intended demonstration concepts are Clothing, Furniture, Phones & Gadgets, Electronics, and Cars.

| Demonstration | Repository | Current CI / release note |
|---|---|---|
| Clothing | https://github.com/Al-ameenolanrewaju/clothing-website | A fix branch has a green CI run; PR #41 remains draft. The latest recorded run on main failed. |
| Furniture | https://github.com/Al-ameenolanrewaju/Furnitures | A fix branch has a green CI run; PR #2 remains draft. The latest recorded run on main failed. |
| Phones & Gadgets | https://github.com/Al-ameenolanrewaju/phone-and-gadgets | A fix branch has a green CI run; PR #2 remains draft. The latest recorded run on main failed. |
| Electronics | https://github.com/Al-ameenolanrewaju/electronics | Active storefront branch is feature/electronics-storefront; PR #6 proposes CI, but no CI run was recorded at review time. |
| Cars | https://github.com/Al-ameenolanrewaju/car-website | Recent main-branch test runs succeeded. |

Green CI on a pull-request branch does not mean the fix has been merged or deployed. Do not expose a demonstration as production-ready until its intended branch is merged, its Render service is confirmed healthy, and its public customer flows are tested.

## Final release checklist

- [ ] Legal review completed and approved.
- [ ] All package and add-on records verified in production Admin.
- [ ] All five demonstration sites pass their release checks.
- [ ] ApexCraft showroom pages, contact form and notification flow pass browser QA.
- [ ] Business identity, contact details, social profiles and payment instructions are verified.
- [ ] Maintenance terms and support hours are accepted.
- [ ] Project board, secure file storage, invoice/payment ledger and handover process are ready.
- [ ] Prospect contact details and website status are freshly verified; outreach drafts are approved.
- [ ] Production backup, rollback plan, smoke tests and monitoring are ready.
- [ ] Explicit release approval received before merge/deploy.

## Current release decision

**HOLD — NOT READY FOR PRODUCTION RELEASE.**

The catalogue PR is a draft and its automated Flask suite currently passes (13 tests). Legal review, sample-site branch fixes, live demo checks, channel setup and soft-launch checks remain outstanding. No production merge or deployment should occur until the final release checklist is complete.
