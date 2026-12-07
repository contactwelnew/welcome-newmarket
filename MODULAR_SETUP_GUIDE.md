# Welcome Community Platform — Novice-Friendly Install, Module Expansion & Maintenance Manual

This manual walks you step-by-step through installing a fresh **Welcome Community** site (such as **Welcome Newmarket** or **North Huron**), setting up third-party accounts, testing **Maintenance Mode** and **Email Magic Link** access, expanding modules over time, and maintaining the site in production.

---

## Part 1: Third-Party Accounts & API Keys Checklist

You do **not** need every account on day one. Start with **Core (Required)**, and only create accounts for the optional modules you turn ON.

### A. Core Platform (Required for Launch)
| Service | Used For | Who Should Own It | Keys / Settings Needed |
| :--- | :--- | :--- | :--- |
| **Dedicated Site Email** | Admin Magic Link, public contact, service signups | Site Owner / Client | e.g., `contact@welcomenewmarket.ca` |
| **Domain & DNS (Cloudflare)** | Custom domain + SSL + Turnstile | Site Owner / Client | Domain DNS + `TURNSTILE_SITE_KEY` / `TURNSTILE_SECRET_KEY` |
| **Supabase** | Database, Auth (Magic Link), Storage, Edge Functions | Site Owner / Client | `Project URL`, `anon` key, `service_role` key, DB Password |
| **GitHub** | Source code repository & auto-deploys | Site Owner / Client | Private/public repo (e.g., `welcome-newmarket`) |
| **Static Hosting** | Serving `site-src/dist` + `website/` (Cloudflare Pages / Netlify / Vercel) | Site Owner / Client | Connected to GitHub repo |

### B. Module-Specific Accounts (Add Only When You Enable That Module)
| Module(s) | Service | Secrets / Env Vars Needed |
| :--- | :--- | :--- |
| **4. Welcome Perks** & **5. Newsletter/Pressroom** | **Brevo** (Transactional & newsletter email) | `BREVO_API_KEY`, verified sender domain (`SPF`/`DKIM`) |
| **5. Newsletter (AI)** & **6. AI Assistant / Discovery** | **Anthropic** / **OpenAI** | `OPENAI_API_KEY` (or Anthropic key), `ASK_WG_DAILY_AI_CAP`, `ASK_WG_HOURLY_IP_CAP`, `ASK_WG_IP_SALT`, `ASK_WG_LEAD_EMAIL` |
| **7. Community Maps** | **Internal Salts** (no external account) | `CM_HASH_SALT`, `CM_TOKEN_SECRET` (random 32+ char strings) |
| **8. Self-Serve Advertising** | **Stripe** | `STRIPE_PUBLISHABLE_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` |
| **9. Content Acquisition & Social** | **Google Cloud (Places)**, **Google Gemini**, **Meta/Facebook** | `GEMINI_API_KEY`, Google Places API key, Facebook Page Token |
| **10. Community Weather** | **OpenWeatherMap** | OpenWeatherMap API key |

> [!TIP]
> **Client Handover / Sale Readiness:** Always create Supabase, GitHub, Cloudflare, Brevo, and Stripe under the **site's own dedicated email** (e.g., `contact@yourdomain.ca`) so ownership can be handed over cleanly without touching any other live site.

---

## Part 2: Fresh Site Installation (Local Setup & Database)

### Step 1: Create Your Supabase Project
1. Sign in to [supabase.com](https://supabase.com) under the site's dedicated account.
2. Click **New Project**, name it (e.g., `welcome-newmarket`), save the **Database Password**, and choose **Canada (Central)** (or **US East**).
3. Wait ~2 minutes for provisioning, then go to **Project Settings -> API Keys**:
   - Copy **Project URL** (e.g., `https://xxxxxxxxxxxx.supabase.co`).
   - Under **Legacy anon, service_role API keys**, copy the **`anon` `public`** JWT key (`eyJ...`).

### Step 2: Connect Your Local Clone
1. Open `site-src/.env` and set:
   - `VITE_SUPABASE_URL` = your **Project URL**
   - `VITE_SUPABASE_ANON_KEY` = your **`anon` `public`** key
   - `VITE_SITE_NAME`, `VITE_SITE_DOMAIN`, `VITE_CONTACT_EMAIL`, `VITE_DEFAULT_MUNICIPALITY`
2. Open `website/shared/config.js` and update:
   - `DEFAULT_SUPABASE_URL` = your **Project URL**
   - `DEFAULT_SUPABASE_ANON_KEY` = your **`anon` `public`** key
   - `SITE_NAME`, `MAIN_SITE_URL`, `PUBLIC_URL`

### Step 3: Initialize the Database Schema & RLS Policies
1. In Supabase Dashboard, open **SQL Editor -> New query**.
2. Run the migrations in chronological order:
   - Pre-existing base tables (`partners`, `claims`, `activity_logs`, `wallets`, `coupons`, `presentation_tokens`, `redemptions`, `newsletter_archive`, `press_articles`)
   - `supabase/migrations/SQL Fixes/000_init_town.sql` (plus `user_profiles` RLS policies, `is_staff()`, `vendor_events.vendor_id`, and `vendor_scrape_sources` columns)
   - `supabase/schema.sql`
   - All `2026*` and `2027*` migrations in `supabase/migrations/` and `supabase/migrations/SQL Fixes/` ending with `20270204_site_modules_and_maintenance.sql` and `20270208_bug_reports_and_sitemap_status.sql`.
3. This creates the `site_modules` table with **Maintenance Mode = ON** and all 10 optional modules **OFF** (Starter preset).

### Step 4: Configure Email Magic Link & Your First `super_admin`
1. In Supabase Dashboard, go to **Authentication -> URL Configuration**:
   - **Site URL:** `http://localhost:3000` (update to `https://yourdomain.ca` when hosting is ready)
   - **Redirect URLs:** add:
     - `http://localhost:3000/**`
     - `http://localhost:3000/staff/login.html`
     - *(When live, also add `https://yourdomain.ca/**` and `https://yourdomain.ca/staff/login.html`)*
2. Go to **Authentication -> Users -> Add user -> Create new user**:
   - Enter your admin email (e.g., `contact@welcomenewmarket.ca`) and check **Auto Confirm User**.
3. Copy that user's **User UID**, open **SQL Editor -> New query**, and run:
   ```sql
   INSERT INTO public.user_profiles (id, email, role, active, full_name)
   VALUES ('PASTE-USER-UID-HERE', 'contact@welcomenewmarket.ca', 'super_admin', true, 'Site Admin')
   ON CONFLICT (id) DO UPDATE SET role = 'super_admin', active = true;
   ```

### Step 5: Start & Test Locally
1. In `site-src/`, run:
   ```powershell
   npm install
   npm run dev
   ```
2. Open `http://localhost:3000/` in your browser:
   - Public visitors see the **Under Construction** page.
   - Click **Admin Sign In (Magic Link)** -> enter your admin email -> click the link in your email inbox.
   - You will land on `/staff/modules.html` (**Site Modules & Maintenance Mode**).
   - Open `http://localhost:3000/` in the same browser to see the amber **Admin Preview** banner, or open an **InPrivate / Incognito** window to confirm the public site is still hidden behind Maintenance Mode.

---

## Part 3: Module Expansion Guide (`/staff/modules.html`)

Use `/staff/modules.html` to turn features on in phases without overwhelming your launch:

### Quick Launch Presets
- **Starter:** Core Foundation + Business Directory only *(no extra API keys required)*.
- **Community Growth:** Starter + **Events & Weekend Planner**, **Dining & Menus**, **Local Sales & Offers**, and **Community Weather**.
- **Full Platform:** All 10 optional modules enabled.

### All 10 Toggleable Modules
| # | Module Key | What It Enables | Extra Keys Required |
| :-: | :--- | :--- | :--- |
| 1 | `events` | Events Calendar, Featured Events, Weekend Planner, Event Submissions | None |
| 2 | `dining` | Dining Directory, Menus, Dining Special Submissions | None |
| 3 | `sales` | Local Sales & Offers, All Offers Feed, Sale Submissions | None |
| 4 | `perks` | Welcome Hamper, Claim Benefits, Digital Wallet, Merchant Redemption | Brevo |
| 5 | `newsletter` | Newsletter Signup & Archive, 90-Day Newsroom, Pressroom, Corrections | Brevo, AI key (optional) |
| 6 | `ai_assistant` | Floating AI Chat Assistant, Resident Discovery, Knowledge Base | OpenAI / Anthropic |
| 7 | `community_maps` | Interactive Community Maps (Holiday Lights, Yard Sales, Trails) + Moderation | `CM_HASH_SALT`, `CM_TOKEN_SECRET` |
| 8 | `advertising` | Stripe Ad Checkout, Search Sponsors, Gallery Ads, Newsletter Inserts, Click Reports | Stripe + Webhook |
| 9 | `content_acquisition` | Lead Hunter, Snap & Read OCR, URL Import, Facebook Auto-Posting | Google Places, Gemini, Facebook |
| 10 | `weather` | 7-Day Community Weather & Forecast Widget | OpenWeatherMap |

> [!IMPORTANT]
> After clicking a preset or toggling checkboxes in `/staff/modules.html`, always click **Save Module Settings**. A green confirmation box below the button will list **Maintenance Mode** status, newly enabled/disabled modules, and all active modules.

---

## Part 4: Ongoing Maintenance & Launch Checklist

### Deploying Edge Functions & Secrets
When moving from local testing to production hosting:
1. Link your Supabase project (`supabase link --project-ref <PROJECT_REF>`).
2. Set Edge Function secrets (`supabase secrets set KEY=VALUE ...`) for `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_SERVICE_ROLE_KEY`, `SITE_NAME`, `SITE_DOMAIN`, `SITE_MUNICIPALITY`, `ADMIN_ALERT_EMAIL`, `TURNSTILE_SECRET_KEY`, and any enabled module keys.
3. Deploy all functions in `supabase/functions/` (`supabase functions deploy`).

### Inviting Staff & Moderators
- All staff/editors/admins sign in via **Email Magic Link** on `/staff/login.html`.
- Only `super_admin` accounts can use password sign-in (optional) and manage `/staff/modules.html`.

### Pre-Launch Verification
1. Run unit & lock tests in `site-src/`:
   ```powershell
   npm test
   npm run build
   ```
2. Scrub any `[TEST]` rows from `directory_listings`, `vendor_events`, `partners`, and `claims`.
3. Update Supabase **Authentication -> URL Configuration** from `http://localhost:3000` to your live `https://yourdomain.ca` URLs.
4. In `/staff/modules.html`, uncheck **Maintenance Mode Gate** and click **Save Module Settings** to go live!
