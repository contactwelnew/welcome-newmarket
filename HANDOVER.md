# Your Community — Complete Project Handover & Verification Protocol

**Document Version:** 12.0 (Master Calendar Tabs, Local Dining Clean Slate, Batch Approvals & Direct Maps Engine)  
**Session Date:** November 5, 2026 (Ready for Production Deployment)  
**Primary Repositories:**
- **Pipeline & Backend:** `C:\Users\robel\Documents\Gemini Antigravity\Georgina Newsletter Pipeline` (Git: `origin/main` at `e1de85e`)
- **React/Vite CRM Site:** `C:\Users\robel\Documents\Gemini Antigravity\Your Community Newsletter CRM\website`
- **Active Production Bundle:** `dist/assets/index-5vdDs09t.js` (CSS: `dist/assets/index-DQYj618Y.css`)
- **Supabase Production Database:** `YOUR_SUPABASE_PROJECT_REF` (`https://YOUR_SUPABASE_PROJECT_REF.supabase.co`)

---

## 1. Summary of All Features Added & Upgraded

### Feature 1: Local Dining Major Category & Home Hero Section (`/dining`)
- **Home Page Hero Action Card:** Replaced "New Business" on the home page hero with a prominent **"Local Dining"** action card linking directly to `/dining`, with subtext *"Eat In, Take Out & Delivery"*.
- **Desktop & Mobile Navigation:** Added **"Local Dining"** (with `Utensils` icon) into both the desktop sticky navigation bar and the slide-out mobile drawer menu in `Navbar.jsx`.
- **Dedicated `/dining` Page (`Dining.jsx`):**
  - **Service Filter Pills:** Interactive filtering for `All`, `Eat In`, `Take Out`, and `Delivery`.
  - **Community Filter:** Dropdown filtering across Keswick, Sutton, Jackson's Point, Pefferlaw, and Udora.
  - **Live Search Field:** Real-time client-side search by dish, cuisine, restaurant name, or keywords.
  - **Submissions-Only Architecture (Strict Option B Clean Slate):** Strictly zero scraping and zero hardcoded demo restaurants. The page pulls exclusively from Supabase `vendor_events` where `status = 'approved'` and category = `'dining'`.
  - **Empty State:** When no listings are in the database yet, renders a clean invitation card: *"No active dining listings yet — We are currently accepting verified restaurant and dining submissions across Georgina"* with a direct submission button.
  - **Merchant Submission Modal:** Public submission form requiring:
    - Restaurant / business name
    - Multi-select restaurant service categories (`Eat In`, `Take Out`, `Delivery`)
    - Physical address & community selection
    - Contact email address
    - **Mandatory phone number** for staff telephone verification prior to approval
    - Listing start date and expiration (stop) date (defaults to 60-day active window)
    - Menu details & description

### Feature 2: Master Calendar View Tabs on `/events` (Arthur's Roadmap Fix 1)
- **Unified Calendar Layout (`EventsCalendar.jsx`):** Merged three previously separate layouts into one master multi-view selector:
  1. **`🎉 This Weekend`** — Curated Friday–Sunday weekend planner snapshot grouped by day.
  2. **`🗓️ 14-Day Outlook`** — Day-by-day upcoming community timeline.
  3. **`📅 6-Week Master Grid`** — Full multi-week matrix with month headers, week selectors, and recurring event indicators.
- **Deep Linking:** Synchronized active tab directly with URL query parameters (`/events?view=weekend`, `?view=14-day`, `?view=6-week`), allowing users and newsletter links to land directly on a specific view.

### Feature 3: Physical Address Surfacing & Direct Google Maps Links (Fix C)
- **Direct Address Display:** Full physical street addresses now display directly on the front face of cards without requiring click-throughs or modal popups.
- **One-Click Google Maps Integration:** Added direct external Google Maps links (`https://www.google.com/maps/search/?api=1&query=...`) with a map pin and external link icon to:
  - `Sales.jsx` (Local deals, store clearances, flash sales)
  - `WeekendPlanner.jsx` (Weekend event cards)
  - `Home.jsx` (Hero featured community cards)
  - `ResidentDiscovery.jsx` (Discovery search results)
  - `AllOffers.jsx` (Business Directory cards)
  - `Dining.jsx` (Restaurant listing cards)

### Feature 4: Audit & Admin Approvals Bulk Selection & Batch Actions
- **Master Header Checkbox:** Added `[✓] Select All` master checkboxes to `<thead>` of **Section 2 (Community Events)** and **Section 3 (Local Sales & Deals)** in `docs/admin-approvals.html`.
- **Row-Level Tracking:** Checkboxes per table row with active selection counters (`N items selected`).
- **One-Click Batch Execution:**
  - `batchApproveEvents()` / `batchRejectEvents()`
  - `batchApproveSales()` / `batchRejectSales()`
  - Updates multiple records in Supabase simultaneously with confirmation modals.
- **Dining Category Support:** Added `dining`: `"Local Dining (Eat In, Take Out, Delivery)"` into admin category lists and override dropdowns.

### Feature 5: Facebook Digest Generator & Formatting Cleanups
- **Underscore Suppression:** Removed horizontal box-drawing characters (`────`, `━━━━`) that converted to ugly underscores (`________`) when pasted into Facebook.
- **Typography & Spacing:** Integrated Unicode bold font transforms (`𝗧𝗿𝗶𝗯𝘂𝘁𝗲 𝘁𝗼 𝗘𝗱 𝗦𝗵𝗲𝗲𝗿𝗮𝗻`), left-aligned pins, and double line breaks.
- **URL Preservation:** Fixed trailing line breaks after links so Facebook never concatenates text onto URLs.
- **1-Click Clipboard Modal:** Built into `docs/admin-approvals.html` and updated `src/sender.py` with responsive `<pre>` display.

### Feature 6: Audit Suppression & Blacklist System
- **Blacklisted Items:** Suppressed recurring non-conforming items (`Clubroom Open`, `Progressive Euchre`) in `data/url_blacklist.json` and `src/supabase_client.py`.
- **Actions Column:** Added `🚫 Blacklist` and `🗑️ Delete` direct action buttons to Section 2 of `docs/audit.html`.

### Feature 7: Statement of Corrections System
- **Live Corrections Page:** Created dedicated `/corrections` route (`website/src/pages/Corrections.jsx`).
- **Footer Placement:** Linked strictly under Trust & Portals (`Statement of Corrections`) without altering the 4-column footer structure.
- **Alert Banner:** Added amber alert notification banner into `src/compiler.py` for editions containing corrections.
- **Admin Management:** Added Section 4 corrections management table and submission modal in `docs/admin-approvals.html`.

### Feature 8: Bug Report Modal & UI Polish
- **Floating Button:** Added fixed floating `🐞 Bug Reports` pill on the lower-left for desktop and tablet viewports routing to `contact@yourdomain.ca`.
- **Validation:** Added 50–500 character description validation, name, email, and current URL capture.
- **Badge Padding:** Added +6px padding on all sides to edition pills in `docs/audit.html`.

---

## 2. Step-by-Step Testing & Verification Instructions

### Test 1: Verify Local Dining Page & Empty State (`/dining`)
1. **Navigate to:** `http://localhost:5173/` (or live `https://yourdomain.ca/`).
2. **Hero Action Card Check:** Verify the 2nd action card in the home hero displays **"Local Dining"** with subtext *"Eat In, Take Out & Delivery"*. Click it; confirm it navigates to `/dining`.
3. **Navbar Check:** Verify **"Local Dining"** (with fork/knife icon) appears in the top navigation bar and inside the mobile drawer.
4. **Clean Slate Verification:** Since no dining listings have been approved yet, confirm the page displays:
   - Header: *Local Dining in Georgina*
   - Service filter pills: *All*, *Eat In*, *Take Out*, *Delivery*
   - Card area: Displays the clean empty state: *"No active dining listings yet"* with button *"Submit Restaurant Listing Free"*.

### Test 2: Test Restaurant Submission Flow (Merchant Perspective)
1. On `/dining`, click **"Submit Restaurant Listing Free"**.
2. **Fill out the form:**
   - Restaurant Name: `The Briars Lakefront Dining`
   - Select Services: Check `Eat In` and `Take Out`.
   - Community: Select `Jackson's Point`.
   - Street Address: `55 Hedge Rd, Jackson's Point, ON L0E 1L0`.
   - Submitter Email: `manager@briars.ca`.
   - Phone Number (Mandatory for Admin Verification): `(905) 722-3271`.
   - Start Date: Today's date; Stop Date: 60 days out.
   - Description: `Fine lakefront dining featuring Ontario prime rib, seasonal local vegetables, and harvest desserts.`
3. Click **"Submit Listing For Free Verification"**.
4. Confirm success banner appears: *"Listing Submitted for Admin Phone Verification!"*.

### Test 3: Test Admin Approval & Batch Actions (`admin-approvals.html`)
1. Open `https://yourdomain.ca/news/admin-approvals.html` (or `dist/news/admin-approvals.html`).
2. **Review Section 2 / Section 3:**
   - Verify the newly submitted dining listing appears under pending review with category `dining`.
   - Verify the submitter's telephone number is surfaced in the contact column for telephone verification.
3. **Test Bulk Selection:**
   - Check the `[✓]` master checkbox in table header. Confirm all row checkboxes become checked and counter reads `N items selected`.
   - Uncheck one row; confirm master checkbox unchecks and counter updates to `N-1`.
   - Click **"Batch Approve Selected"**; confirm prompt alerts and items are marked approved in Supabase.
4. **Return to `/dining`:**
   - Refresh `/dining`; confirm the approved restaurant now appears as an active card.
   - Click the physical address link; confirm Google Maps opens in a new tab with the exact location.
   - Click service filter tabs (`Eat In`, `Take Out`, `Delivery`); confirm card filters accurately.

### Test 4: Verify Master Calendar View Tabs (`/events`)
1. Navigate to `/events`.
2. **Test Tab Switching:**
   - Click **`🎉 This Weekend`**: Verify weekend events (Friday, Saturday, Sunday) are grouped into single-day columns. Confirm URL changes to `/events?view=weekend`.
   - Click **`🗓️ 14-Day Outlook`**: Verify upcoming 14-day timeline appears grouped by upcoming calendar days. Confirm URL changes to `/events?view=14-day`.
   - Click **`📅 6-Week Master Grid`**: Verify full 6-week matrix renders with month headers and week selectors. Confirm URL changes to `/events?view=6-week`.
3. **Card Address Check:** Verify physical street addresses and clickable Google Maps links display directly on every card.

### Test 5: Verify Direct Google Maps Links
1. Navigate to `/sales`.
2. Inspect any merchant sale card (e.g. Salvation Army boutique, Canadian Tire, Giant Tiger).
3. Confirm the physical street address is visible on the card front.
4. Click the address link; confirm it opens Google Maps with the pre-populated query.

### Test 6: Automated Vitest Test Suite Execution
Run the automated test suite in `website/`:
```bash
cd "C:\Users\robel\Documents\Gemini Antigravity\Your Community Newsletter CRM\website"
npm test -- --run
```
**Expected Result:**
```text
✓ tests/smoke.test.js  (2 tests)
✓ tests/render.test.jsx (16 tests)
Test Files: 2 passed (2)
Tests: 18 passed (18)
```

---

## 3. Production Deployment & Upload Checklist

Upload the updated files from `website/dist/` to your web server's `public_html/`:

| Source File in `website/dist/` | Destination on Production Server | Notes |
| :--- | :--- | :--- |
| `dist/index.html` | `public_html/index.html` | Updated HTML referencing new JS bundle |
| `dist/assets/index-5vdDs09t.js` | `public_html/assets/index-5vdDs09t.js` | Main production JavaScript bundle |
| `dist/assets/index-DQYj618Y.css` | `public_html/assets/index-DQYj618Y.css` | Production CSS stylesheet |
| `dist/news/admin-approvals.html` | `public_html/news/admin-approvals.html` | Approvals portal with bulk selection & dining category |
| `dist/news/audit.html` | `public_html/news/audit.html` | Audit portal with Blacklist & Delete action columns |

---

## 4. Quick Restart Prompt (Copy & Paste Into Next Session)

```text
Please read HANDOVER.md at C:\Users\robel\Documents\Gemini Antigravity\Georgina Newsletter Pipeline\HANDOVER.md (Version 12.0).

Current platform state:
- Active Production Bundle: dist/assets/index-5vdDs09t.js (CSS: dist/assets/index-DQYj618Y.css).
- Pipeline Repo: origin/main at e1de85e.
- Local Dining: Option B active (strict clean slate, submissions only, no scraping, mandatory phone verification).
- Master Calendar: Arthur's Fix 1 implemented on /events (Weekend, 14-Day, 6-Week unified tabs).
- Bulk Approvals: Batch select & action system live in admin-approvals.html.
- Direct Maps: Google Maps search links surfaced on all cards.
- Tests: 18/18 Vitest tests passing.

Please confirm you have read HANDOVER.md and await my instructions.
```
