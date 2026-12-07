# Community Platform — Client Pre-Build Setup & AI Configuration Plan

> **Purpose:** Complete this planning document **before** running any AI build or customization session for a new client/buyer. Once filled in, attach or paste this entire document into your AI coding assistant alongside the sanitized `community_platform_template_*.zip` package so the AI can configure the **Ontario location**, **use case**, **feature modules**, **branding**, **content sources**, and **technical infrastructure** in one clean pass.
>
> **Companion Technical Checklist:** See [PREBUILD_CHECKLIST.md](PREBUILD_CHECKLIST.md) for the step-by-step developer deployment order.

---

## How to Use This Document
1. **Owner / Seller + Client:** Fill out **Sections 1–6** during onboarding/discovery.
2. **Technical Setup:** Fill out **Section 7** as accounts (Hosting, Supabase, Brevo, Stripe, Cloudflare Turnstile, GitHub) are provisioned. *(Never paste live secret keys into public/committed files—use `.env` and Supabase/GitHub Secrets.)*
3. **AI Configuration:** Copy the **AI Handoff Prompt** in **Section 8** and attach this completed document to start the build.

---

## Section 1: Use Case & Platform Identity

### 1.1 Use Case Archetype
Select the primary use case (or describe a hybrid):
- [ ] **Municipal / Newcomer Community Hub** *(Default — like Your Community / Your Community)*
- [ ] **Business Improvement Area (BIA) / Downtown Association**
- [ ] **Chamber of Commerce / Business Network**
- [ ] **Tourism & Destination Guide**
- [ ] **Local Food, Dining & Craft Beverage Guide**
- [ ] **Real Estate & Relocation Portal**
- [ ] **Arts, Culture & Seasonal Festival Hub**
- [ ] **Other / Custom:** `__________________________________________________`

### 1.2 Core Brand & Voice
| Field | Client Value | Maps To |
|---|---|---|
| **Site Name** | `e.g., Welcome Muskoka / Downtown Barrie BIA` | `site.config.json` (`siteName`), `website/shared/config.js` |
| **Short Name / Acronym** | `e.g., WM / DBBIA` | Badges, mobile labels, email prefixes |
| **Tagline** | `e.g., Local Discovery, Events & Member Perks` | Hero, `page_meta.php`, OG meta |
| **Mission (1–2 sentences)** | `...` | About / AI chat context / Brand book |
| **Target Audience(s)** | `e.g., Residents, Visitors, Local Businesses` | Copy, newsletter segments, AI tone |
| **Tone & Voice** | `e.g., Warm & civic / Upscale editorial / Energetic & family-friendly` | AI Pressroom writer, Discovery Chat |
| **Established Year** | `2026` | Footer copyright |

### 1.3 Terminology Remapping (For Non-Default Use Cases)
If the buyer's use case is **not** a newcomer welcome hub, specify how default terms should be renamed across navigation, headings, and forms:

| Default Platform Term | Keep as Default? | Rename To (if different) |
|---|---|---|
| **Welcome Hamper / Perks** (`/hamper`, `/claim`) | [ ] Yes / [ ] No | `e.g., Member Perks / Visitor Pass / VIP Savings` |
| **Business Directory** (`/businesses`) | [ ] Yes / [ ] No | `e.g., Member Directory / Downtown Shops / Local Artisans` |
| **Dining & Menus** (`/dining`) | [ ] Yes / [ ] No | `e.g., Restaurants & Patios / Cafes & Bakeries` |
| **Community Events** (`/events`) | [ ] Yes / [ ] No | `e.g., Festivals & Events / Networking Calendar` |
| **Local Sales & Deals** (`/sales`) | [ ] Yes / [ ] No | `e.g., Member Specials / Market Deals` |
| **Newsletter Editions** (Reader + Vendor) | [ ] Yes / [ ] No | `e.g., Weekend Guide + Member Briefing` |

---

## Section 2: New Ontario Location & Geography

> Maps primarily to `site.config.json`, `site-src/.env` (`VITE_DEFAULT_MUNICIPALITY`), and Lead Hunter / Weather configs.

### 2.1 Primary Location
- **Municipality / Town / City Name:** `e.g., Huntsville` *(used in `municipality`)*
- **Province / Country:** `Ontario, Canada` *(used in `region`)*
- **Default Municipality String (`.env`):** `e.g., Huntsville, ON` *(used in `VITE_DEFAULT_MUNICIPALITY`)*
- **County / Upper-Tier Region (if applicable):** `e.g., District Municipality of Muskoka / Simcoe County / York Region`

### 2.2 Map Center & Radius (`site.config.json` → `geo`)
- **Center Latitude (`lat`):** `e.g., 45.3269`
- **Center Longitude (`lng`):** `e.g., -79.2168`
- **Search / Coverage Radius (`radiusMeters`):** `e.g., 20000` *(default `16000` = 16 km)*

### 2.3 Neighbourhoods, Towns, Hamlets & Wards (`site.config.json` → `communities`)
List all local areas that should appear in dropdowns, filters, and listings (alphabetical):
1. `________________________`
2. `________________________`
3. `________________________`
4. `________________________`
5. `________________________`
6. `________________________`
*(Add more as needed)*

### 2.4 Neighbouring / Out-of-Area Towns (`site.config.json` → `outOfAreaTowns`)
List nearby Ontario towns/cities (lowercase) used to filter or separate regional vs. strictly local scraped events:
- `e.g., bracebridge, gravenhurst, burk's falls, parry sound, bayville`

### 2.5 OpenWeather Spots (3–5 Locations)
Used for the local weather widget/header:
| Display Name | Latitude | Longitude |
|---|---|---|
| `e.g., Downtown` | `...` | `...` |
| `e.g., Waterfront / East` | `...` | `...` |
| `e.g., North / Hamlet` | `...` | `...` |

### 2.6 Commercial Plazas / Lead Hunter Sweep Targets (`site.config.json` → `sweepPlazas`)
List key commercial corridors, main streets, or shopping plazas for Google Places Lead Hunter sweeps:
1. `e.g., Main St E, Huntsville`
2. `e.g., King William St, Huntsville`
3. `e.g., Huntsville Place Mall`

---

## Section 3: Feature Modules & Navigation Matrix

Mark each platform module as **Keep**, **Customize/Rename**, or **Hide/Disable** for this client:

| Module / Route | Status | Customization Notes |
|---|---|---|
| **Public Events Calendar** (`/events`, 14-day / 45-day views) | [ ] Keep [ ] Rename [ ] Hide | |
| **Dining & Menus + Snap & Read OCR** (`/dining`, `/staff/snap-read.html`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Local Sales & Deals** (`/sales`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Business Directory + Profiles** (`/businesses`, `/business/`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Welcome Hamper / Perks Claim** (`/hamper`, `/claim`, `/partner`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Interactive Community Map** (`/christmas-lights` or custom theme) | [ ] Keep [ ] Rename [ ] Hide | Custom map theme (e.g., Holiday Lights, Patio Map, Garage Sales, Heritage Tour): `________` |
| **Community Map Scope Default** | [ ] Local Only [ ] Regional (`all`) | |
| **AI Discovery Chat** (`discovery-chat` Edge Function) | [ ] Keep [ ] Rename [ ] Hide | Assistant name & persona: `________` |
| **Pressroom & AI Press Release Writer** (`/press`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Newsroom RSS/HTML Aggregator** (`/newsroom`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Weekly Newsletter — Reader Edition** (Thu 8:00 AM EST) | [ ] Keep [ ] Rename [ ] Hide | Custom send day/time: `________` |
| **Weekly Newsletter — Vendor/Member Edition** (Mon 9:00 AM EST) | [ ] Keep [ ] Rename [ ] Hide | Custom send day/time: `________` |
| **Self-Serve Stripe Advertising** (`/advertise`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Lead Hunter & Outreach** (`/staff/`) | [ ] Keep [ ] Rename [ ] Hide | |
| **Facebook Auto-Poster** (`facebook_autopost.yml`) | [ ] Keep [ ] Rename [ ] Hide | |

---

## Section 4: Brand, Visual Identity & Domain

> **Guardrail:** Minimum `16px` font size across mobile/tablet/desktop and `>= 44px` touch targets in `site-src/src/index.css` and `website/staff/assets/styles.css` are locked for accessibility and must not be lowered.

### 4.1 Domains & Routing
- **Primary Domain:** `e.g., welcomemuskoka.ca`
- **Primary Contact Email:** `contact@yourdomain.ca`
- **Flyer / Menu Snap & Read Inbox Email:** `submission@yourdomain.ca`
- **Admin Alert Email (`ADMIN_ALERT_EMAIL`):** `admin@yourdomain.ca`
- **CASL Physical Mailing Address (Required in Newsletter Footers):** `__________________________________________________`

### 4.2 Color Palette
| Role | Hex Code | Notes |
|---|---|---|
| **Primary Brand Color** | `#________` | Headers, primary buttons, nav anchor *(ensure WCAG AA/AAA contrast on white)* |
| **Secondary / Accent Color** | `#________` | Badges, callouts, highlights |
| **Tertiary / Supporting Color** | `#________` | Subtle borders, secondary accents |

### 4.3 Visual Assets Needed (Provide Files Before Build)
- [ ] **Primary Logo SVG** (`logoSvg`, recommended horizontal lockup, e.g., `2000x400` or clean SVG)
- [ ] **Square / Icon Placeholder PNG** (`placeholderPng`)
- [ ] **Transparent Watermark PNG** (`watermarkPng`, used on generated/gallery assets)
- [ ] **Default OG Share Image** (`ogImageJpg`, `1200x630` px)
- [ ] **Favicon** (`favicon.ico`)

---

## Section 5: Local Content Sources, Scrapers & Social

List the local Ontario websites, calendars, and RSS feeds the Python pipeline (`src/scraper.py`, `src/editions.py`) should crawl for this client:

| Source Name | URL | Type (Events / News / Town / Chamber / Library / Theatre) | Priority |
|---|---|---|---|
| `e.g., Town of Huntsville` | `https://...` | Town / Municipal Notices & Events | High |
| `e.g., Huntsville Doppler` | `https://...` | Local Journalism / RSS | High |
| `e.g., Algonquin Theatre` | `https://...` | Theatre / Arts Events | Medium |
| `e.g., Huntsville Public Library` | `https://...` | Library Events | Medium |
| `e.g., Chamber of Commerce` | `https://...` | Business / Networking Events | Medium |
| `e.g., Economic Development` | `https://...` | Business News | Medium |

- **Default Eventbrite / Meetup Location Query:** `e.g., Huntsville, ON`
- **Facebook Page Name & URL (for Autoposter):** `__________________________________________________`

---

## Section 6: Monetization & Stripe Advertising

If **Self-Serve Advertising** (`/advertise`) is enabled, define the client's pricing and Stripe Payment Links (redirecting after payment to `https://YOUR_DOMAIN/advertise?checkout=success`):

| Ad Product | Enabled? | Client Price (CAD) | Stripe Payment Link (`https://buy.stripe.com/...`) |
|---|---|---|---|
| **Quick Search Sponsored — Weekly** | [ ] Yes [ ] No | `$____ / wk` | `____________________________` |
| **Quick Search Sponsored — Monthly** | [ ] Yes [ ] No | `$____ / mo` | `____________________________` |
| **Photo Gallery Ad — Weekly** | [ ] Yes [ ] No | `$____ / wk` | `____________________________` |
| **Photo Gallery Ad — Monthly** | [ ] Yes [ ] No | `$____ / mo` | `____________________________` |
| **Newsletter Sponsored — 1x Issue** | [ ] Yes [ ] No | `$____` | `____________________________` |
| **Newsletter Sponsored — 4x Pack** | [ ] Yes [ ] No | `$____` | `____________________________` |
| **Paid Press Release** | [ ] Yes [ ] No | `$____` | `____________________________` |
| **Stripe Customer Portal URL** | — | — | `https://billing.stripe.com/p/login/...` |

- **Sponsorship / Partner Upgrade Tiers (for Vendor Newsletter):** `e.g., Digital Sponsor ($39/mo), Hamper/Bag Sponsor ($95/mo), or N/A`

---

## Section 7: Technical Infrastructure, Accounts & Secrets

Fill in non-secret identifiers below; store actual secret keys in `.env`, **Supabase Edge Function Secrets**, and **GitHub Actions Secrets**.

### 7.1 Hosting & Analytics
- **Hosting Provider & Document Root:** `e.g., ServeByte cPanel → public_html/site/`
- **Google Tag Manager / GA4 ID (`ga4Id`):** `GTM-________`
- **Microsoft Clarity ID:** `________`
- **GitHub Repository URL:** `https://github.com/________/________`

### 7.2 Supabase Project
- **Project Reference (`YOUR_SUPABASE_PROJECT_REF`):** `____________________`
- **Supabase URL (`VITE_SUPABASE_URL`):** `https://____________________.supabase.co`
- **Supabase Anon Key (`VITE_SUPABASE_ANON_KEY`):** *(paste into `.env` and `website/*/config.js`)*
- **Initial Admin Email(s) (`user_profiles`):** `____________________`

### 7.3 Required Secrets Checklist (Do Not Commit Keys Here)
- **Supabase Edge Function Secrets:**
  - [ ] `ANTHROPIC_API_KEY` (AI URL extraction, Pressroom AI writer, Snap & Read OCR, Discovery Chat)
  - [ ] `BREVO_API_KEY` (Transactional & newsletter emails; verify sender domain DKIM/SPF in Brevo!)
  - [ ] `STRIPE_SECRET_KEY` & `STRIPE_WEBHOOK_SECRET`
  - [ ] `ADMIN_ALERT_EMAIL`
  - [ ] `TURNSTILE_SECRET_KEY` (Cloudflare Turnstile)
  - [ ] `CM_HASH_SALT` (Generate a fresh random string unique to this client)
- **Frontend (`site-src/.env`):**
  - [ ] `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_DEFAULT_MUNICIPALITY`
  - [ ] `VITE_OPENWEATHER_API_KEY`
  - [ ] `VITE_TURNSTILE_SITE_KEY`
- **Server PHP (`website/api/lead_hunter_config.php`):**
  - [ ] Google Places API Key (if Lead Hunter is enabled)
- **GitHub Actions Secrets:**
  - [ ] `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `SUPABASE_DB_URL`
  - [ ] `BREVO_API_KEY`, `TEST_RECIPIENT`
  - [ ] `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN` (if Facebook autopost is enabled)
  - [ ] `SUBMISSION_IMAP_HOST`, `SUBMISSION_IMAP_PORT` (`993`), `SUBMISSION_IMAP_USER`, `SUBMISSION_IMAP_PASSWORD`, `ADMIN_ALERT_EMAIL` (if Snap & Read email polling is enabled)

---

## Section 8: AI Handoff Prompt (Copy & Paste to Start Build)

Once Sections 1–7 are filled in, start a new AI coding session in the extracted `community_platform_template` repository and paste this prompt along with the completed plan:

```text
I am setting up a new Ontario client site from the `community_platform_template` repository.
Attached/below is the completed Client Pre-Build Setup & AI Configuration Plan.

Please configure the entire platform to match this plan:
1. Update `site.config.json` with the new siteName, domain, municipality, region, contactEmail, ga4Id, geo (lat, lng, radiusMeters), communities, outOfAreaTowns, sweepPlazas, and brand asset paths.
2. Update `site-src/.env.example` / `site-src/.env`, `website/shared/config.js`, `website/staff/assets/config.js`, `website/news/assets/config.js`, and `website/api/page_meta.php` with the new domain, site name, Supabase URL/anon key, admin email(s), and analytics IDs. Keep `WG_STAFF_MENU` / `staffMenu.js` in parity.
3. Apply the Use Case Terminology Remapping (Section 1.3), Feature Module toggles/navigation updates (Section 3), and Brand Color Palette (Section 4.2) while preserving the locked `>= 16px` minimum font size and `>= 44px` touch target rules.
4. Update `site-src/src/config/stripeLinks.js` (and `/advertise` pricing copy if changed) per Section 6.
5. Update the Python crawler & newsletter pipeline (`src/scraper.py`, `src/editions.py`, `src/compiler.py`, `.github/workflows/*.yml`) for the new local Ontario content sources (Section 5), CASL footer address, and schedule.
6. Update Community Maps default theme/scope if customized in Section 3.
7. Check `docs/PREBUILD_CHECKLIST.md`, run all unit/parity tests (`npx vitest run` in `site-src/` and Python `unittest` suite), and build the production deploy zip via `_work/build_production.py` (incrementing `VERSION`). Report any missing assets, secrets, or SQL migrations I need to run manually.
```
