# Welcome Newmarket — Client Information, Accounts & Quick-Launch Data List

Use this checklist as your **one-stop intake sheet** to gather everything needed to finish configuring **Welcome Newmarket** (`welcomenewmarket.ca`) and populate it quickly so the site works end-to-end.

> **Fillable & Lockable PDF Version:** `C:\Users\robel\WebProjects\welcomegeorgina-redesign\modularization\welcome-newmarket\CLIENT_ONBOARDING_AND_DATA_CHECKLIST.pdf` (Landscape US Letter, `18pt+` text, 28 pages, 130 fillable fields, per-field `[L]` Lock/Unlock checkboxes, 10-row wrapped description/settings boxes, plus **Lock All Fields** / **Unlock All Fields** buttons — save the PDF after filling to store all values).

---

## 1. Accounts, Logins & Access (Basic Setup)

### Already Completed
- [x] **Dedicated Site Email:** `contact@welcomenewmarket.ca`
- [x] **Supabase Project:** `welcome-newmarket` (`https://kuvsdqvljswwafoprtct.supabase.co`) — schema, RLS, and `super_admin` Magic Link are live.

### Still Needed for Basic Launch
| Item | Where to Set Up / Link | What to Save / Share |
| :--- | :--- | :--- |
| **Domain Registrar & DNS** | [Cloudflare Dashboard](https://dash.cloudflare.com) | Domain `welcomenewmarket.ca` pointed to hosting + SSL enabled |
| **Cloudflare Turnstile** *(anti-spam on forms)* | [Cloudflare Turnstile](https://dash.cloudflare.com/?to=/:account/turnstile) | `TURNSTILE_SITE_KEY` (public) & `TURNSTILE_SECRET_KEY` (Supabase secret) |
| **GitHub Repository** | [GitHub](https://github.com/new) | Repo `welcome-newmarket` under client-owned account |
| **Static Web Hosting** | [Cloudflare Pages](https://pages.cloudflare.com) / [Netlify](https://app.netlify.com) / [Vercel](https://vercel.com) | Connected to GitHub (`site-src` build -> `dist`, plus `website/` static staff & shared files) |
| **Supabase Service Role Key & DB Password** | [Supabase API Keys](https://supabase.com/dashboard/project/kuvsdqvljswwafoprtct/settings/api-keys) | `SUPABASE_SERVICE_ROLE_KEY` (for Edge Functions only — never in frontend) + DB Password |

---

## 2. Optional Module Accounts (Only Add If Enabling Those Modules)

| Module | Service & Signup Link | Keys / Secrets Needed |
| :--- | :--- | :--- |
| **4. Perks** & **5. Newsletter/Pressroom** | [Brevo](https://app.brevo.com) | `BREVO_API_KEY` + verified sender domain (`welcomenewmarket.ca` SPF/DKIM) |
| **5. Newsletter (AI)** & **6. AI Assistant** | [OpenAI Platform](https://platform.openai.com/api-keys) or [Anthropic Console](https://console.anthropic.com) | `OPENAI_API_KEY` (or Anthropic key) |
| **7. Community Maps** | Internal only (no external account) | Random 32+ char strings for `CM_HASH_SALT` and `CM_TOKEN_SECRET` |
| **8. Self-Serve Advertising** | [Stripe Dashboard](https://dashboard.stripe.com) | `STRIPE_PUBLISHABLE_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` |
| **9. Lead Hunter, OCR & Auto-Social** | [Google Cloud Console](https://console.cloud.google.com) (Places API), [Google AI Studio](https://aistudio.google.com) (Gemini), [Meta Developers](https://developers.facebook.com) | Google Places API Key, `GEMINI_API_KEY`, Facebook Page Access Token |
| **10. Community Weather** | [OpenWeatherMap](https://home.openweathermap.org/api_keys) | OpenWeatherMap API Key |

---

## 3. Brand Kit & Visual Assets to Prepare

Replace the template placeholder images inside `C:\Users\robel\WebProjects\welcomegeorgina-redesign\modularization\welcome-newmarket\site-src\public\`:

- [ ] **Header Logo:** `welcomegeorgina-logo-header.png` / `welcomegeorgina-TRANS350x70-1.svg` *(recommended `350x70` transparent PNG/SVG)*
- [ ] **Footer Logo:** `welcomegeorgina-logo-footer.png` *(light/white version for dark footer)*
- [ ] **Favicon & Square Emblem:** `favicon.ico`, `welcome-georgina-logo.svg`, `welcome-georgina-logo.png`
- [ ] **Default Social Share Image (OG):** `welcome-georgina-og.jpg` *(recommended `1200x630`)*
- [ ] **Section Share Images (optional):** `eatlocal-welcome-georgina.png`, `shoplocal-welcome-georgina.png`, `business-spotlight-welcome-georgina.png`
- [ ] **Hero Gallery Photos (3–6 local photos):** Place in `site-src\public\hero\` or upload via `/staff/` (e.g., Main Street South, Fairy Lake Park, Riverwalk Commons, Newmarket Farmers' Market, Magna Centre).

---

## 4. Newmarket Geography, Neighbourhoods & Official Reference Links

### Recommended Newmarket Neighbourhoods / Communities List
Use this list for the **Home page**, **Directory filters**, **Weather spots**, and **Submission dropdowns**:
1. **Downtown Newmarket (Main Street)**
2. **Armitage**
3. **Bristol-London**
4. **Glenway**
5. **Gorham-College Manor**
6. **Huron Heights**
7. **Stonehaven-Wyndham**
8. **Woodland Hill**
9. **Summerhill Estates**
10. **Copper Hills**

*(For regional/border context when needed: Aurora, East Gwillimbury, Bradford, King, York Region.)*

### Official Websites to Pull Accurate Local Info & Events
- **Town of Newmarket (Official Site & Events):** https://www.newmarket.ca
- **Town of Newmarket Events Calendar:** https://www.newmarket.ca/ThingsToDo/Pages/Events.aspx
- **Newmarket Public Library (Events & Programs):** https://www.newmarketpl.ca
- **Downtown Newmarket BIA (Businesses, Dining, Street Events):** https://www.newmarketdowntown.ca
- **Newmarket Chamber of Commerce (Business Directory):** https://www.newmarketchamber.ca
- **Newmarket Farmers' Market:** https://www.newmarketfarmersmarket.com
- **York Region Open Data / Community Portal:** https://www.york.ca
- **Experience York Region (Tourism & Attractions):** https://www.experienceyorkregion.com
- **Weather Coordinates for Newmarket, ON:** Latitude `44.0592`, Longitude `-79.4613`

---

## 5. Quick-Launch Data to Upload First (Day-1 Readiness)

To make the site look complete and useful right away without manual one-by-one typing:
1. **Starter Business Directory (15–30 Anchor Listings):**
   - Gather **Business Name, Category, Neighbourhood, Street Address, Phone, Website, Short Description** for top local cafes, restaurants, salons, fitness, home services, and Main Street shops (from the BIA & Chamber links above).
2. **Auto-Scrape Event & News Sources (5–10 URLs):**
   - Add the Town Events Calendar, Newmarket Public Library, Downtown BIA, and Farmers' Market URLs in `/staff/` so events populate automatically.
3. **5–10 Upcoming Local Events:**
   - Seed a handful of real upcoming Newmarket events (Farmers' Market Saturdays, Riverwalk Commons concerts/skating, Library workshops) so **Events** and **This Weekend** are never empty.
4. **Contact & Social Links:**
   - Confirm public email (`contact@welcomenewmarket.ca`), phone (if any), and social handles (Facebook / Instagram) for the Footer & Contact page.
