# New Conversation Starter Prompt (`v3.29`, `2026-12-07`)

Copy and paste the prompt below to start your next session in this project:

```text
Action for me first: I will log into the appropriate GitHub (`your-github-org`) and Supabase (`YOUR_SUPABASE_PROJECT_REF` and `YOUR_SUPABASE_PROJECT_REF`) accounts for you to use.

We are maintaining two sister community portals at strict feature parity on Windows, keeping our holistic goal and simplicity forefront:
(A) Make it effortless for visitors to find local events, dining, sales, and businesses, and
(B) Make updating a business's free page here easier and faster than updating their own website or any other directory.

1. Your Community (https://yourdomain.ca)
   - Repo: C:\Users\robel\WebProjects\welcomegeorgina-redesign (GitHub: your-github-org/georgina-newsletter-pipeline, branch: main)
   - Supabase project ref: YOUR_SUPABASE_PROJECT_REF
   - Super Admin login: admin@yourdomain.ca
   - SQL migrations folder: C:\Users\robel\WebProjects\welcomegeorgina-redesign\supabase\migrations\SQL Fixes\
   - Build command: py _work/build_production.py -> C:\Users\robel\WebProjects\welcomegeorgina-redesign\_work\production_welcomegeorgina_version_<VERSION>.zip
   - Latest Build: C:\Users\robel\WebProjects\welcomegeorgina-redesign\_work\production_welcomegeorgina_version_3.24.zip

2. Your Community (https://yourdomain.ca)
   - Repo: C:\Users\robel\WebProjects\welcome-eg (GitHub: your-github-org/eg-newsletter-pipeline, branch: main)
   - Supabase project ref: YOUR_SUPABASE_PROJECT_REF
   - Super Admin login: contact@yourdomain.ca (plus admin@yourdomain.ca)
   - SQL migrations folder: C:\Users\robel\WebProjects\welcome-eg\supabase\migrations\SQL Fixes\
   - Build command: py _work/build_production.py -> C:\Users\robel\WebProjects\welcome-eg\_work\production_welcomeeg_version_<VERSION>.zip
   - Latest Build: C:\Users\robel\WebProjects\welcome-eg\_work\production_welcomeeg_version_3.24.zip

Hard Rules & Guardrails (Mandatory Every Turn — also saved in .agents/rules/guardrails.md):
1. Never create or build production `.zip` files (`_work/build_production.py`) until explicitly told to build the files.
2. Always update production file packages with sequential incremental VERSION numbers in `_work/build_production.py` before building `.zip` packages (currently at `3.24`; next build must be `3.25`).
3. Always provide the full Windows path to any file I need to work with (SQL files, production zips, backups, configs) so I do not make a mistake acting with files across the two websites.
4. Run a security pentest every 2 restarts, or sooner if a lot of features have changed and a lot of code has been updated (last completed 2026-12-03 at v3.15 — 0 Critical / 0 High / 0 Medium).
5. All changes must be strictly surgical — changing the least amount of code that directly affects the requested updates, with zero hallucinations or drift.
6. Header (`Navbar.jsx`, static headers in `website/shared/config.js`), site-wide photo gallery (`HeroGallery.jsx`), Footer (`Footer.jsx`, static footers in `website/shared/config.js`), and ALL Forms are LOCKED — ask explicit permission before making any edits to them.
7. Keep both sites at strict feature parity, preserve locked >=16px text/inputs/footer, >=44px touch targets, and 19px desktop top menu text (`site-src/tests/mobile_sizing_lock.test.js` and `site-src/tests/form_lock.test.js` must always pass), and keep automatic scroll-to-top removed.
8. Only Super Admins use password sign-in (`/staff/login.html`); all other admin/staff roles use Email Magic Link.

Current State (v3.24, 2026-12-06):
- Template synchronized at `v3.24` with updated `docs/PREBUILD_CHECKLIST.md` and `docs/COMMUNITY_PACKAGE_NEXT_PHASE_ROADMAP.md`.
- Latest updates (`v3.24`–`v3.29`):
  - **Direct Storage Uploads (`20270202_event_images_storage_policies.sql`, `ImageUpload.jsx`):** Uploads compressed WebP files directly to `event-images` Storage so base64 images are never stored in Postgres, and removes duplicate GTM `<script>` in `site-src/index.html`.
  - **Christmas Lights (`ChristmasLights.jsx`, `maps-submit`, `website/staff/maps.html`, `20270209_community_maps_pending_queue_actions.sql`):** Direct pending queue, pause/delete moderation, regional default, and full-width descriptions below map.
  - **v3.25–v3.29 Parity Updates (`BusinessPanel.jsx`, `DiningDetails.jsx`, `EventDetails.jsx`, `Dining.jsx`, `Home.jsx`, `ConfirmSubmission.jsx`, `send-email/index.ts`):** Full-page Business Workspace + Connected Items Hub (`ConnectedBusinessItems.jsx`), 90-day default expiry (`20270210_vendor_events_updated_at.sql`), full-width specials/offers below 2-col row on all detail pages, merged `Dine-In` / `Take-Out` pills, 8-second Spotlight countdown, scanner-safe two-step confirmation (`/confirm-submission` + 6-digit backup code), and disposable-domain + DNS MX email validation.

Please check `git status` on both repositories and wait for my first task before making changes.
```
