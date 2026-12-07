# North Huron — Client Startup Checklist

**Role:** First external client site built from the proven modular template (starts **after** Welcome Newmarket's modularization pass is tested).
**Status:** Hosting ready; Brand Kit being dropped into `modularization/brand-kits/north-huron/`.

---

## Phase 1: Accounts & Ownership (Client-Owned)
- [x] **Domain & Hosting:** `hnrdc.ca` (Ready)
- [x] **Dedicated / Client Email:** `support@hnrdc.ca`
- [ ] **GitHub Repository:**
  - [ ] Client creates empty repo on their own GitHub account (e.g., `welcome-north-huron`)
  - [ ] You are invited as a **Collaborator**
- [ ] **Supabase Project:**
  - [ ] Client creates Supabase project (`north-huron`) under their own account
  - [ ] You are invited as a member/developer in their Supabase organization
  - [ ] Save **Project URL** (`VITE_SUPABASE_URL`)
  - [ ] Save **`anon` / `public` key** (`VITE_SUPABASE_ANON_KEY`)
  - [ ] Save **Database Password**
- [ ] **Admin Magic-Link Emails:** List admin/staff emails that should access `/staff/login.html`

---

## Phase 2: Brand Kit & Local Geography
- [ ] **Drop Brand Kit files** into `C:\Users\robel\WebProjects\welcomegeorgina-redesign\modularization\brand-kits\north-huron\`
  - [ ] Header logo (transparent PNG)
  - [ ] Footer logo (transparent PNG)
  - [ ] `favicon.ico`
  - [ ] OG share image (`1200x630` JPG)
- [ ] **Site Identity & Geography:**
  - [ ] Site Name & Tagline
  - [ ] Primary Municipality: `North Huron, ON` (Huron County)
  - [ ] Wards / Communities (e.g., Wingham, Blyth, East Wawanosh, etc.)
  - [ ] Neighbouring / out-of-area towns list

---

## Phase 3: Client's Launch Module Selection
Check only the modules North Huron wants turned **ON** at launch:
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

## Phase 4: Client's Third-Party API Keys (Only for Selected Modules)
- [ ] **Cloudflare Turnstile:** Site Key & Secret Key
- [ ] **Brevo:** API Key
- [ ] **Optional Keys (only if those modules are ON):** Google Places, Gemini, Anthropic, Stripe, OpenWeatherMap, Facebook Page Token

---

## Phase 5: Launch Sequence (After Modular Template Is Ready)
- [ ] Copy clean modularized template into North Huron's repo
- [ ] Apply North Huron brand kit & `site.config.json`
- [ ] Initialize North Huron Supabase database & Magic Link auth
- [ ] Deploy to North Huron hosting in **Maintenance Mode**
- [ ] Client reviews behind Magic Link, then turn **Maintenance Mode OFF**
