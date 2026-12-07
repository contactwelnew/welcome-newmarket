# Welcome Newmarket — Startup & Modular Demo Checklist

**Role:** Primary modularization build & live demo site (will become **Welcome Newmarket**, with clean ownership for potential future sale/handover).
**Status:** Starting first (local development can begin immediately—hosting can be connected later).

---

## Phase 1: Accounts & Ownership
- [x] **Dedicated Site Email:** `contact@welcomenewmarket.ca`
- [ ] **Domain & Hosting:** `welcomenewmarket.ca` *(Pending — can be set up after local modular build is working)*
- [x] **Supabase Project (Required to Start):**
  - [x] Create new Supabase project (`welcome-newmarket` / `kuvsdqvljswwafoprtct`) under the dedicated account
  - [x] Save **Project URL** (`VITE_SUPABASE_URL`)
  - [x] Save **`anon` / `public` key** (`VITE_SUPABASE_ANON_KEY`)
  - [ ] Save **Database Password**
- [x] **Admin Email for Magic Link:** `contact@welcomenewmarket.ca` (tested on `/staff/login.html`)
- [ ] **Domain & Hosting:** *(Pending — can be set up after local modular build is working)*
- [ ] **GitHub Repo:** *(Optional for initial local build; create `welcome-newmarket` when ready to push)*

---

## Phase 2: Brand & Geography
- [ ] **Site Name:** `Welcome Newmarket`
- [ ] **Location:** `Newmarket, ON` (York Region)
- [ ] **Communities / Neighbourhoods:** *(e.g., Downtown Newmarket / Main Street, Armitage, Bristol-London, Glenway, Gorham-College Manor, Huron Heights, Woodland Hill, Stonehaven-Wyndham)*
- [ ] **Brand Kit:** Logo files, favicon, OG share image *(can use placeholder template assets during initial modular build, then swap in final Newmarket branding)*

---

## Phase 3: Modules to Enable for Demo / Launch
- [x] **Core Foundation** *(Always ON + Maintenance Gate + Admin Magic Link)*
- [ ] **Module 1: Events & Weekend Planner**
- [ ] **Module 2: Dining & Menus**
- [ ] **Module 3: Local Sales & Offers**
- [ ] **Module 4: Welcome Perks & Merchant Wallet**
- [ ] **Module 5: Newsletter & Pressroom**
- [ ] **Module 6: AI Assistant & Resident Discovery**
- [ ] **Module 7: Community Maps**
- [ ] **Module 8: Self-Serve Advertising**
- [ ] **Module 9: Content Acquisition & Social**
- [ ] **Module 10: Community Weather**

---

## Phase 4: Third-Party Keys (Add As Modules Are Tested)
- [ ] **Cloudflare Turnstile:** *(Use built-in test keys locally; add real keys when hosting is ready)*
- [ ] **Brevo API Key:** *(Add when testing Module 5 / transactional emails)*
- [ ] **Other Module Keys (Google Places, Gemini, Anthropic, Stripe, OpenWeather, Facebook):** *(Add only for enabled modules)*

---

## Phase 5: Build & Demo Milestones (Synced to v3.22 Parity)
- [x] Synced latest `v3.22` features into `modularization/welcome-newmarket/` (Claimed Business Manager, Sitemap & IndexNow, 30s radial Spotlight countdown — 128px on desktop, number-only, centered timer+CTA row on tablet/mobile, desktop bottom nav, role-scoped Ask KB, 7am FB daily digest, `20270208_bug_reports_and_sitemap_status.sql`)
- [ ] Run pre-build lock tests (`mobile_sizing_lock.test.js`, `form_lock.test.js`, `header_footer_lock.test.js`) before building zip packages
- [x] Initialize `welcome-newmarket` Supabase database & Magic Link auth
- [x] Build Maintenance Page + Admin Magic Link gate + `/staff/modules.html` presets & toggles
- [x] Wire public SPA routes/menus & `/staff/` menus to module settings
- [ ] Export clean sanitized modular template back to `community_package/` for **North Huron** and existing sites
- [ ] Connect Welcome Newmarket hosting, scrub `[TEST]` data, and turn Maintenance Mode OFF when ready
