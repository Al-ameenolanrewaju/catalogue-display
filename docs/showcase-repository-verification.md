# ApexCraft Studios — Five Showcase Repository Verification

**Checked:** 20 December 2026  
**Purpose:** Distinguish the five actual catalogue projects from the older fictional showroom concepts in the seed database.

## Actual catalogue projects

| Business category | GitHub repository | Verified app type | Public live demo |
|---|---|---|---|
| Clothing | https://github.com/Al-ameenolanrewaju/clothing-website | Single-shop Flask catalogue; WhatsApp orders; owner dashboard | Not verified |
| Furniture | https://github.com/Al-ameenolanrewaju/Furnitures | Flask furniture catalogue; product variants, cart/favourites, WhatsApp; owner dashboard | Not verified |
| Phones & gadgets | https://github.com/Al-ameenolanrewaju/phone-and-gadgets | Flask electronics catalogue; product collections, cart/saved products, WhatsApp; owner dashboard | Not verified |
| Electronics | https://github.com/Al-ameenolanrewaju/electronics | Single-shop electronics catalogue; WhatsApp orders; owner dashboard | Not verified |
| Cars | https://github.com/Al-ameenolanrewaju/car-website | Flask vehicle marketplace; inventory, search, saved vehicles, enquiries and admin workspace | Not verified |

A repository URL is not a live website URL. Do not publish a GitHub source link as the live demo or claim a repository is deployed until its public storefront URL has been confirmed and tested.

## CI observations at time of review

- Clothing PR #41: passing on head commit `57943f5a072ea7e664a19bca46b3951333f23bab`; PR remains draft. Main branch's latest observed workflow failed.
- Furniture PR #2: passing on head commit `456e6ccf31a5a11ee2795e60e51aba0e8994ac8f`; PR remains draft. Main branch's latest observed workflow failed.
- Phones & Gadgets PR #2: passing on head commit `e427612f232b6fb4d067238bb05004e220925836`; PR remains draft. Main branch's latest observed workflow failed.
- Electronics PR #6: draft CI-enablement change; no workflow run was returned for the PR head at the time checked.
- Cars: recent main-branch workflow runs passed. Live deployment and visual checks remain outstanding.

Passing CI does not establish production readiness. Review each diff, configuration, secrets, database isolation, storage, backups, domain mapping and user-facing workflows before deployment. Do not merge these draft PRs as part of the catalogue repository release.

## Important mismatch in the catalogue showroom seed data

The current `seeds/seed_data.py` contains fictional concepts such as Aura Atelier, VoltGear, NordicLiving and Velocity Apex. Their `live_demo_url` values point to ThemeForest third-party preview pages, not to the five repositories above. They must not be presented as ApexCraft-built, deployed customer-ready demos.

The seed also includes additional fictional concepts and generated testimonial-like content. Before launch:
1. Audit all existing showcase and testimonial rows in the production database.
2. Remove or clearly label fictional concepts as illustrative design concepts.
3. Do not present third-party template previews as ApexCraft live projects.
4. Replace the showroom portfolio with the five real catalogue projects only after their public URLs are deployed and verified.
5. Use genuine testimonials only with the customer's permission.

The seed function only inserts missing records; editing seed data will not update existing production rows. Perform any approved production data correction through a reviewed admin workflow or explicit database migration with backup and rollback.

## Deployment gates for each sample

- [ ] Dedicated production/staging service identified.
- [ ] Separate PostgreSQL database provisioned; never reuse a live client database.
- [ ] Required environment variables and strong unique secrets configured in the hosting dashboard.
- [ ] Correct build/start commands and migrations verified.
- [ ] Owner account created securely; no shared/default credentials.
- [ ] HTTPS and public domain confirmed.
- [ ] Store identity, products and images are intentional demo content.
- [ ] Mobile and desktop layouts tested.
- [ ] Product details, variants, filters, images and WhatsApp/enquiry paths tested.
- [ ] Admin login and product editing tested.
- [ ] Health endpoint, logs, backups and recovery process checked.
- [ ] Exact public demo URL recorded and smoke-tested.

## Current result

The five code repositories are identified, but five public demo URLs have not been verified. The existing showroom's ThemeForest preview links are not substitutes. Showcase readiness remains **in progress**.
