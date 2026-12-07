# Client Site Startup Checklist (Template — Parity v3.21)

Use this checklist whenever launching a new community site from the modularized Community Platform template (`v3.21` parity: `bug_reports` & `sitemap_runs` tables, Claimed Business Manager, Sitemap & IndexNow Manager, 30s radial Spotlight countdown, 7am FB daily digest, desktop bottom nav, role-scoped Ask KB). Keep each client's accounts, keys, and brand kit isolated so ownership can be handed over cleanly later.

---

## Phase 1: Core Accounts & Ownership (Client-Owned)
- [ ] **Dedicated Site Email:** Create or designate a project email (e.g., `admin@yourdomain.ca`) for all site accounts.
- [ ] **Domain & Hosting (cPanel / StackCP):**
  - [ ] Domain pointed to document root (`public_html/`)
  - [ ] AutoSSL / HTTPS active
  - [ ] Primary contact mailbox (`contact@yourdomain.ca`) created
  - [ ] Flyer/menu submission mailbox (`submission@yourdomain.ca`) created *(if using Content Acquisition module)*
- [ ] **GitHub Repository:**
  - [ ] Client creates empty repo on their own GitHub account (e.g., `welcome-townname`)
  - [ ] Maintainer invited as a **Collaborator** (*Settings -> Collaborators*)
- [ ] **Supabase Project (Free Tier = 2 active projects per account):**
  - [ ] Client creates Supabase project under their own account/email
  - [ ] Maintainer invited as a member/developer in the Supabase organization
  - [ ] Save **Project URL** (`VITE_SUPABASE_URL`)
  - [ ] Save **`anon` / `public` key** (`VITE_SUPABASE_ANON_KEY`)
  - [ ] Save **Database Password** (and DB connection string for backups)
- [ ] **Admin Magic-Link Setup:**
  - [ ] Confirm Admin Email(s) for `/staff/login.html` Email Magic Link access
  - [ ] Set Supabase **Auth -> URL Configuration** (`Site URL` + `Redirect URLs`)

---

## Phase 2: Brand Kit & Local Configuration
- [ ] **Municipality & Geography:**
  - [ ] Site Name, Short Name/Acronym, Tagline
  - [ ] Primary Municipality & Province (e.g., `Town, ON`)
  - [ ] Map Center (`lat`, `lng`) and coverage radius
  - [ ] List of local communities, wards, or hamlets
  - [ ] Neighbouring/out-of-area towns list
- [ ] **Visual Assets (Drop into site's brand-kit folder):**
  - [ ] `favicon.ico`
  - [ ] Header logo (transparent PNG, dark text for light header)
  - [ ] Footer logo (transparent PNG, white text for dark footer)
  - [ ] Default OpenGraph share image (`1200x630` JPG)
  - [ ] Transparent watermark PNG

---

## Phase 3: Launch Module Selection (Starter Preset & Toggles)
Choose which modules are **ON** at launch (all others remain **OFF** and hidden from menus/routes until ready):

- [x] **Core Foundation** *(Always ON: Home, Directory, Contact, Privacy/Terms, Maintenance Gate, Staff Auth)*
- [ ] **Module 1: Events & Weekend Planner**
- [ ] **Module 2: Dining & Menus**
- [ ] **Module 3: Local Sales & Offers**
- [ ] **Module 4: Welcome Perks & Merchant Wallet** (`/hamper`)
- [ ] **Module 5: Newsletter & Pressroom**
- [ ] **Module 6: AI Assistant & Resident Discovery**
- [ ] **Module 7: Community Maps** (specify which map types)
- [ ] **Module 8: Self-Serve Advertising** (Stripe)
- [ ] **Module 9: Content Acquisition & Social** (Lead Hunter, Snap & Read, Facebook Auto-Post)
- [ ] **Module 10: Community Weather**

---

## Phase 4: Third-Party API Keys (Only for Enabled Modules)
- [ ] **Cloudflare Turnstile** *(Core forms)* — Site Key & Secret Key
- [ ] **Brevo** *(Core emails + Module 5 Newsletter)* — API Key
- [ ] **Google Cloud** *(Module 9 Lead Hunter / Snap & Read + optional GA4)* — Places API Key, Gemini API Key, GTM/GA4 ID
- [ ] **Anthropic** *(Module 5 Pressroom AI + Module 6 Ask Assistant)* — Claude API Key
- [ ] **Stripe** *(Module 8 Ads)* — Payment Links, Secret Key, Webhook Secret
- [ ] **OpenWeatherMap** *(Module 10 Weather)* — API Key
- [ ] **Meta / Facebook** *(Module 9 Social)* — Page ID & never-expiring Page Access Token

---

## Phase 5: Build, Test Behind Maintenance Gate & Go Live
- [ ] Site starts in **Maintenance Mode** (public sees Maintenance Page; admins log in via Email Magic Link)
- [ ] Initialize Supabase schema & migrations
- [ ] Configure enabled modules in `/staff/modules.html`
- [ ] Scrub any `[TEST]` placeholder entries
- [ ] Turn **Maintenance Mode OFF** when ready to go live
