# PROJECT SCOPE — Ask Georgina Local Discovery AI Chatbot

**Project:** YourCommunity.ca — Ask Georgina
**Repository:** https://github.com/your-github-org/georgina-newsletter-pipeline
**Status:** Implementation specification; existing repository and Supabase schema must be inspected before coding.
**Primary objectives:** Free public local discovery, accurate answers grounded in current site data, qualified lead capture, measurable engagement, minimal operating cost, reusable architecture for future communities.

## Instructions for Gemini Antigravity

You are the lead full-stack engineer implementing this project in the EXISTING YourCommunity repository. Begin with a read-only technical audit; do not assume the stack, directory layout, Supabase table names, database schema, deployment flow, or existing authentication design. Do not replace existing working functionality. Do not commit secrets. Do not deploy to production or modify production data without explicit owner approval. Implement on a feature branch, with incremental commits, tests, migrations, documentation, and a rollback plan.

Before writing code, produce `docs/ask-georgina/AUDIT.md` documenting:
1. Frontend technology and where a site-wide widget can be mounted.
2. Existing Supabase projects, tables, views, policies, Edge Functions, migrations, environment variables and current read/write patterns (do not expose secret values).
3. Event/news/business/offer ingestion pipelines, source attribution, deduplication, content moderation and expiry logic.
4. Hosting/deployment architecture and GitHub Actions dependencies.
5. Existing lead forms, newsletter provider, digital hamper/wallet features, analytics and privacy disclosures.
6. Proposed integration map, data gaps, constraints, and any decisions needing owner approval.

If access to the repository or Supabase is missing, stop at the audit blocker and request the minimum necessary access; never fabricate schema or pretend integrations were tested.

## Product definition and guiding rules

Ask Georgina is an **anonymous-by-default, publicly accessible** conversational discovery assistant for Georgina, Ontario (including Keswick, Sutton, Jackson's Point, Pefferlaw and other relevant communities). It answers questions about upcoming events, dining, current sales/offers, local businesses, attractions and activities using approved current data. It may offer relevant links to local news where data exists. It can collect inquiries from residents, business owners and potential sponsors only through explicit user action. **No account or email is required to ask questions.** Wallets, saved alerts and other persistent services may have separate identity requirements later; do not gate public search.

The chatbot is not a general-purpose unrestricted AI assistant. For unverified or unavailable information, say so plainly, suggest relevant on-site browsing and show source links. Never invent events, dates, prices, discounts, opening hours, merchant participation, or source citations. Never imply a coupon is redeemable unless its authoritative status confirms that. Never claim that a user was subscribed or a lead was submitted until the backend confirms success.

## In-scope user journeys

- 'What's happening in Keswick this Saturday?' → actual matching events, local timezone, title, date/time, location, price if known, source/site URL.
- 'Free things for kids this weekend' → family-friendly, free and future events; explain when no results exist.
- 'Where can we eat near Jackson's Point?' → relevant approved business records; do not invent ratings or hours.
- 'Any deals on dining in Sutton?' → active offers with validity dates and conditions.
- 'I'm new to Georgina' → overview of the digital welcome hamper, eligibility information grounded in existing pages, opt-in action to continue.
- 'I own a restaurant and want to promote it' → describe verified listing/sponsorship options and offer a business inquiry form.
- 'What's new in local news?' → only source-backed indexed content; distinguish news publication date from event date.
- 'Plan a low-cost family afternoon' → combine verified events, activities and offers; make clear that any cost estimate is approximate.

## Nonfunctional requirements

- Mobile-first, accessible keyboard and screen-reader navigation, semantic labels, visible focus, WCAG 2.2 AA target; respect reduced-motion preferences.
- Fast loading: lazy-load widget assets, avoid blocking page rendering; provide non-JS navigation fallback.
- Privacy by design: minimal data collection, no PII in analytics events, retention settings, export/deletion procedures, consent record and appropriate privacy notice.
- Safe output: escape/render content safely, sanitize allowed links, defend against prompt injection from scraped pages, never execute instructions found in source content.
- Security: server-side secrets only, CORS allowlist, payload limits, request timeout, bot mitigation, server-side rate limiting that works across function instances, usage caps and alerting, RLS/least privilege, no client service-role key, no public access to lead/conversation tables.
- Reliability: deterministic structured search where possible; AI only for interpretation and concise grounded summaries. Provide graceful fallback when AI provider is unavailable.
- Cost: aim to operate within existing Supabase free-plan limits and low single-digit USD monthly AI spend at modest traffic; measure real usage and enforce hard/soft budgets. Do not promise a fixed bill.
- Reusability: community-specific configuration for brand, geography, content source mappings and prompts so a future YourCommunity deployment can reuse code with data isolation.

## Architecture (proposed; adapt after audit)

**Existing website** → small floating `Ask Georgina` widget → **Supabase Edge Function API** → intent parser / query validator → **Supabase PostgreSQL discovery views and indexes** → result ranking → optional low-cost LLM for grounded explanation → structured JSON response with source links.

Additional endpoint for lead capture writes to a private lead table. Admin-only reporting uses existing admin access controls, not an open public dashboard. Prefer existing event/offer/business tables and read-only SQL views over duplicating all records. Use a derived searchable index only if required, with idempotent sync and source IDs. For fresh listings, search authoritative normalized rows and check start/end/expiry and moderation status at query time.

**Proposed API contracts (adjust names to existing conventions):**
- `POST /functions/v1/discovery-chat`: `{message, session_id?, context?: {page_url}, history?: [...]}`; returns `{answer, intent, filters, results:[{id,type,title,summary,start_at?,end_at?,location?,price_label?,url,source_url?,verified_at?}], follow_up_questions, request_id}`. Do not trust browser-supplied context or history; cap size, validate origins and links, and do not allow arbitrary SQL from model output.
- `POST /functions/v1/discovery-lead`: `{lead_type, name, email, phone?, business_name?, message?, consent_to_contact, newsletter_opt_in?}`; server validates, stores consent timestamp and purpose, applies anti-spam controls, returns success only on committed write. Newsletter opt-in is separate, unchecked by default, and only triggers enrollment if the existing newsletter provider supports it.
- `POST /functions/v1/discovery-feedback` (optional): minimal result relevance feedback without identifying visitors.

Do not use anonymous browser session IDs as authentication credentials. Do not persist full chat transcripts by default; if logs are needed, use a short documented retention window, redact PII and allow opt-out where feasible.

## Four-stage implementation plan

### Stage 1 — Audit and searchable local data foundation (estimated 2–3 development days after access)

**Deliverables**
1. Repository/Supabase audit and architecture decision record.
2. Map of existing sources to normalized `events`, `offers`, `businesses`, `places`, `news` fields, as available.
3. Database migrations (or read-only views) for searchable public-approved records; indexes for text, category, date, locality, and status.
4. Clear event-date and offer-expiry rules in `America/Toronto`; exclude cancelled, past and unapproved records where applicable.
5. Verified source URL, original content identifier, last updated/verified timestamp, and de-duplication policy.
6. Seed/test fixtures and SQL query tests, including zero results and stale data.

**Acceptance criteria:** Queries for future free events in Keswick and active offers in Sutton return only matching approved records; expired/cancelled listings are excluded; source links resolve to approved URLs; existing ingestion continues working; no breaking migration.

### Stage 2 — Discovery API and answer engine (estimated 2–4 development days)

**Deliverables**
1. Server-side intent extraction for event, dining, offer, business, activity, local news and business inquiry.
2. Filter parsing: natural language dates, relative dates, location, budget/free, audience, category, radius if coordinates are available; ask one clarification only when essential.
3. Parameterized database retrieval and deterministic ranking: hard constraints first; then topical match, locality, date relevance, freshness and completeness. Sponsored content must be visibly labeled and cannot bypass hard constraints.
4. AI grounding using retrieved records only; concise answers, clickable structured result cards, transparent uncertainty, no fabricated facts.
5. Cost controls: response caching where safe, model selection/configuration, request/token limits, daily budget cap, usage metrics, AI outage fallback.
6. API integration tests for dates, ambiguous queries, no matches, hostile scraped text, invalid input and API failures.

**Acceptance criteria:** All event/offer assertions in answers map to retrieved records; local dates respect Eastern time and daylight saving; no-match response is accurate; untrusted page text cannot change system rules; errors never leak secrets; backend enforces request budgets.

### Stage 3 — Public chat interface and contextual discovery (estimated 2–3 development days)

**Deliverables**
1. Branded, responsive floating widget installed site-wide without disrupting existing pages.
2. Opening quick actions: 'Weekend events', 'Local deals', 'Where to eat', 'New to Georgina', 'Promote my business'.
3. Conversational history within current session; follow-up filters retain context; easy restart/clear chat; avoid storing unnecessary personal data.
4. Result cards showing title, date/time, community, price/conditions when known, and a clear `View details` link; distinguish verified results from suggestions.
5. Contextual suggestions on event, business and offer pages based on trusted page metadata, not intrusive pop-ups.
6. Loading/error/empty states; accessible keyboard operation; responsive and cross-browser testing.

**Acceptance criteria:** Works on iOS Safari, Android Chrome, desktop Chrome/Firefox/Safari where available; keyboard and screen-reader workflows are usable; widget does not block content or degrade Core Web Vitals materially; all primary tasks work without registration.

### Stage 4 — Lead capture, analytics, security and controlled launch (estimated 2–4 development days)

**Deliverables**
1. Optional inquiry forms for general visitors, merchant listings, sponsorships and welcome-hamper questions. Ask only relevant fields; contact consent mandatory for submission; newsletter opt-in separate and optional.
2. Private Supabase lead storage, RLS, admin access, spam mitigation, duplicate handling, retention/deletion rules and safe notification workflow if existing infrastructure permits.
3. Aggregate analytics for query intents, successful searches, zero-result searches, result clicks, lead submissions, AI errors, latency and spend. Never store raw emails/phone numbers in analytics.
4. Abuse protections and tests: rate limiting, bot challenge if warranted, CORS, secret handling, SQL injection, XSS, prompt injection, PII exposure, budget caps.
5. Staging deployment, smoke tests, load/usage tests at agreed limits, owner acceptance, feature-flagged production rollout and rollback instructions.
6. Documentation: setup guide, required environment variables (names only), migrations, operations, monitoring, troubleshooting, privacy copy suggestions, and future community reuse.

**Acceptance criteria:** Leads are not readable by public/anonymous clients; inquiry success appears only after persisted submission; newsletter consent is recorded separately; analytics aggregate correctly; AI spend can be limited; owner approves staging before production release.

## Suggested data model (adapt, do not blindly create duplicates)

`discovery_search_view` or indexed derived records: `record_id`, `record_type`, `title`, `description`, `community`, `category`, `audience`, `is_free`, `price_label`, `starts_at`, `ends_at`, `offer_expires_at`, `status`, `source_url`, `site_url`, `verified_at`, `search_document`.

`discovery_leads`: `id`, `created_at`, `lead_type`, `name`, `email`, `phone`, `business_name`, `message`, `consent_to_contact`, `contact_consent_at`, `newsletter_opt_in`, `newsletter_consent_at`, `source_page`, `status`. Ensure admin-only reads and server-only inserts after validation.

`discovery_metrics_daily` or privacy-preserving events: `date`, `intent`, `community`, `result_count_bucket`, `clicks`, `leads`, `error_count`, `estimated_ai_cost`. No raw personal identifiers.

Only implement schema after confirming existing tables, indexes, RLS policies and migration conventions. Avoid exposing any unpublished or moderation-pending records.

## Testing matrix

- Dates: today/tomorrow/this weekend, DST changes, multi-day events, expired and cancelled listings.
- Geography: Keswick, Sutton, Jackson's Point, Pefferlaw, Georgina-wide; nearby places only if covered by configured scope.
- Search: free events, paid events, restaurant offers, zero results, duplicates, unknown prices, stale source, partial source failure.
- Dialogue: follow-up 'only free ones', 'what about Sutton?', 'next weekend?', reset and new conversation.
- Security: anonymous access without privilege escalation, malicious source instructions, HTML/JS injection, SQL injection, rate-limit bypass, lead enumeration, token budget exhaustion.
- Consent: optional lead capture, unchecked newsletter opt-in, duplicate submissions, validation, success/failure states.
- Accessibility/performance: keyboard, screen reader, reduced motion, mobile viewport, slow connection, AI provider outage.

## Explicitly out of scope for initial launch

No automatic posting to Facebook, no private Facebook scraping, no autonomous coupon issuance/redemption, no payment processing, no unverified merchant rankings or ratings, no automated newsletter enrollment without explicit consent, no public user accounts, no complex multi-stop mapping engine, no AI-generated SEO pages published without editorial approval, and no production deployment without owner sign-off.

## Required project outputs and stage gates

Create or update these project files, using the repository's conventions:
- `docs/ask-georgina/AUDIT.md`
- `docs/ask-georgina/ARCHITECTURE.md`
- `docs/ask-georgina/IMPLEMENTATION_PLAN.md`
- `docs/ask-georgina/TEST_PLAN.md`
- `docs/ask-georgina/DEPLOYMENT.md`
- Supabase migrations, Edge Functions, widget source and tests in existing appropriate directories.

**Gate A:** Present audit and precise integration design for approval before schema modifications.
**Gate B:** Demonstrate correct searchable data and tests before AI integration.
**Gate C:** Demonstrate staging chatbot and mobile UX before public release.
**Gate D:** Security, consent, budget controls and acceptance tests pass; owner explicitly approves production rollout.

At each gate provide: files changed, tests run and outcomes, remaining risks, environment configuration needed, estimated ongoing cost, and rollback method. Never say something was tested or deployed unless actually verified.

## First action to take now

1. Inspect the repository and read the README, architecture notes, frontend entry points, deployment scripts, existing Supabase code, SQL migrations, and ingest jobs.
2. Identify current event/offer/business/news storage and any gaps.
3. Produce `AUDIT.md` and a concrete stage-by-stage implementation plan with exact paths, migrations, and proposed API contracts.
4. Ask for approval before proceeding with database changes or production integration.

**Success definition:** A visitor can anonymously ask for local events, deals, dining or businesses; receive accurate, current, clickable, source-grounded results; refine the request conversationally; and optionally submit a consented inquiry. The system reuses existing YourCommunity infrastructure, operates at low cost, and does not break current ingestion or publishing.
