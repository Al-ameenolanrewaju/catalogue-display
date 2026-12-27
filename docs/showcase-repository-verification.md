# PageBuilders — Five Showcase Repository Verification

**Checked:** 21 December 2026  
**Purpose:** Distinguish the five actual catalogue projects from the older fictional showroom concepts in the seed database.

## Actual catalogue projects

| Business category | GitHub repository | Verified app type | Public live demo |
|---|---|---|---|
| Clothing | https://github.com/Al-ameenolanrewaju/clothing-website | Single-shop Flask catalogue; WhatsApp orders; owner dashboard | Not verified; GitHub homepage unset |
| Furniture | https://github.com/Al-ameenolanrewaju/Furnitures | Flask furniture catalogue; product variants, cart/favourites, WhatsApp; owner dashboard | Not verified; GitHub homepage unset |
| Phones & gadgets | https://github.com/Al-ameenolanrewaju/phone-and-gadgets | Flask electronics catalogue; product collections, cart/saved products, WhatsApp; owner dashboard | Not verified; GitHub homepage unset |
| Electronics | https://github.com/Al-ameenolanrewaju/electronics | Single-shop electronics catalogue; WhatsApp orders; owner dashboard | Not verified; GitHub homepage unset |
| Cars | https://github.com/Al-ameenolanrewaju/car-website | Flask vehicle marketplace; inventory, search, saved vehicles, enquiries and admin workspace | Not verified; GitHub homepage unset |

A repository URL is not a live website URL. Do not publish a GitHub source link as the live demo or claim a repository is deployed until its public storefront URL has been confirmed and tested.

## CI and repository status checked 21 December 2026

- Clothing: default branch `main`; open draft PR #41, head `57943f5a072ea7e664a19bca46b3951333f23bab`, latest PR workflow passed. Latest observed main-branch workflow from 26 November failed. Repo metadata has no homepage URL.
- Furniture: default branch `main`; open draft PR #2, head `456e6ccf31a5a11ee2795e60e51aba0e8994ac8f`, latest PR workflow passed. Latest observed main-branch workflows from 26 November failed. Repo metadata has no homepage URL.
- Phones & Gadgets: default branch `main`; open draft PR #2, head `e427612f232b6fb4d067238bb05004e220925836`, latest PR workflow passed. Latest observed main-branch workflows from 26 November failed. Repo metadata has no homepage URL.
- Electronics: default branch is `feature/electronics-storefront`; open draft PR #6 is the CI-enablement change, head `17d6070df6d5caf9803a0fe53d4aa1adebd6b76f`. No Actions workflow runs were returned for this repository at the time checked. Repo metadata has no homepage URL.
- Cars: default branch `main`; no open PRs. Latest observed main-branch workflow runs from 26 November passed. Repo metadata has no homepage URL.
- All five repository metadata records returned `homepage: null`; this is not proof that a deployment does not exist, but no public live demo URL is verified.

Passing CI does not establish production readiness. Review each diff, configuration, secrets, database isolation, storage, backups, domain mapping and user-facing workflows before deployment. Do not merge these draft PRs as part of the catalogue repository release.

Passing CI does not establish production readiness. Review each diff, configuration, secrets, database isolation, storage, backups, domain mapping and user-facing workflows before deployment. Do not merge these draft PRs as part of the catalogue repository release.

## Important mismatch in the catalogue showroom seed data

The current `seeds/seed_data.py` contains fictional concepts such as Aura Atelier, VoltGear, NordicLiving and Velocity Apex. Their `live_demo_url` values point to ThemeForest third-party preview pages, not to the five repositories above. They must not be presented as PageBuilders-built, deployed customer-ready demos.

The current feature branch no longer seeds fictional showcase projects or testimonials in normal application runs. Synthetic showcase fixtures are created only when Flask is explicitly in TESTING mode so route tests can exercise catalogue, detail, preview and enquiry flows. The homepage and catalogue now show a transparent empty state when there are no verified published projects. Existing database records are not modified by these code changes. Before launch:
1. Audit existing showcase and testimonial rows through a reviewed, read-only Admin inspection; do not alter database records as part of this preparation work.
2. Plan any correction of existing fictional showcase/testimonial records through a separately approved Admin workflow after a backup and rollback review.
3. Do not present third-party template previews as PageBuilders live projects.
4. Add the five real catalogue projects only after their public URLs are deployed and verified.
5. Use genuine testimonials only with the customer's permission.

The seed function only inserts missing records; editing seed data will not update existing production rows. Perform any approved production data correction through a reviewed admin workflow or explicit database migration with backup and rollback.

## Deployment gates for each sample

- [ ] Dedicated production/staging service identified.
- [ ] An already-existing, independently approved database is confirmed for the specific demo, or the app is confirmed not to require a database. Do not create or provision a database; never reuse a live client database.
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

The five code repositories are identified, but five public demo URLs have not been verified. The Render workspace was checked: it currently lists the catalogue-display service and three unrelated services; no web service corresponding to the five showcase repositories was found. The catalogue-display service is not a substitute for the five demo deployments. All five GitHub repository metadata records have no homepage URL set. Three draft PRs have passing CI; the electronics repository has no Actions runs returned; the cars repository's recent main workflows passed. The existing showroom's ThemeForest preview links are not substitutes. No showcase PR was merged and no deployment was performed. The catalogue feature branch now avoids seeding fictional public showcase entries and uses test-only synthetic fixtures. Showcase readiness remains **in progress**.

**Infrastructure constraint:** no database may be created or provisioned for this work. Do not deploy or alter infrastructure merely to obtain a demo URL. Record existing approved resources only if they are independently verified and safe.
