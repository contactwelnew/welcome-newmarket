# Security & consistency review — 2026-11-15

Method: three independent code reviews (today's changes, every submission/edit form, white-box security of site + Supabase + PHP + edge functions) plus read-only checks against the live site (HTTP status codes and anon-key row counts only; no data read, nothing written).

## Live checks (yourdomain.ca, anon key)
- Private tables (newsletter_subscribers, claims, user_profiles, partners, hamper_*, unapproved vendor_events) return no rows to the public key. Good.
- `.env`, `.git` → 403. Good.
- **`/wg_production_deploy_2026-11-15_v63.zip` is downloadable** (left after extracting). Delete it in cPanel. New `.htaccess` also blocks `.zip/.sql/.md/...`.
- **Public key can read `submitter_email` (and phone/contact name) of approved listings and approved scrape sources.** Not fixed yet (needs a decision, see below).
- No HSTS / CSP headers. HSTS added; CSP not yet.

## Fixed in code (commit after 2c70986)
High
- H1 Stored XSS on staff Blacklist page via business name/URL from a public submission → data now passed with `jsArg`.
- H3 `javascript:` image URL opened from staff thumbnails → images limited to https/data:image, opened with `noopener` (`wgOpenImage`).
- H4 XSS on staff Scraper page buttons (also the "Approve All fails with ' or &" bug) → `jsArg`.
- H2 send-email `partner`/`claim` could send branded "sign-in" email with any link to any address → staff-only, link limited to yourdomain.ca and escaped. **Needs function redeploy.**
Medium/Low
- M1 Special Edition email link not escaped; previews now sandboxed (special-edition, test).
- L2 CSV exports neutralise `= + - @` formulas.
- L4 `.htaccess`: blocks zips/backups/SQL/notes and hidden folders; HSTS.
- L8 React `href` from listing data limited to http(s) (`safeHref`).
- Secrets: `.gitignore` covers `.env.*`, `brevo smtp key for supabase.txt`, `SUPABASE_SERVICE_KEY.txt`.
- Rollback SQL moved out of `supabase/migrations/` to `supabase/rollback/`.

Database (file `supabase/migrations/20261124_security_hardening.sql`, **run in SQL editor**)
- M2 public inserts can't pre-set verification token (stops verifying/subscribing a stranger's email).
- M3a public newsletter inserts must be `pending` (double opt-in).
- H3 DB guard: `image_url` must be https or data:image (new/edited rows).
- M7 retired coupon functions not callable anonymously.

## Second batch (v63.6)
- M4 fixed: public pages request explicit columns (`PUBLIC_LISTING_COLUMNS`); migration `20261125_hide_submitter_contact.sql` stops the public key reading submitter email, contact name and verification fields. **Run it only after v63.6 is live.** Side effect: the "Host: <name>" line on dining pages disappears.
- M5 fixed: migration `20261126_viewers_read_only.sql` makes viewer accounts read-only on all staff-managed tables (one trigger, covers policies and functions). Some staff-page buttons may still say "saved" when a viewer's change is refused.
- CSP added in report-only mode (`.htaccess`); switch to enforcing after a clean console check.
- Public Sale form: removed the category dropdown that was never saved.
- Removed unreachable pages/components: AdminDashboard, DirectoryAdmin, PressroomAdmin, AdminEventScraper, HamperPerks, MerchantSubmitListing, ClaimForm, PartnerForm, RedemptionPortal, ClaimConfirmed.

## Still open
- Press articles are rendered as raw HTML (only admin/staff can write them now); add a sanitizer if non-admins ever get write access.
- M3b `unsubscribe_reader` works with just an email (no token); requiring a token would break existing unsubscribe links.
- M6 `espocrm-bridge` edge function has no auth (anyone can create CRM leads). Nothing on the site calls it: delete it in Supabase → Edge Functions unless the CRM uses it.
- Other no-login email types (`newsletter_resend`, `wallet_activated`, `newsletter_confirmed`) can be triggered for any address (fixed content); add rate limiting.

## Third batch (v63.7)
- L3 fixed: migration `20261127_definer_search_path.sql` pins search_path on every SECURITY DEFINER function.
- CSP report-only checked live on /, /events, /dining, /sales, /submission, /hamper: nothing would be blocked (GTM and Clarity included). `api.github.com` added for the audit page's pipeline button. Staff pages checked from source only (not signed in).
- Removed the unused inline dining form from Dining.jsx (421 lines).
- Test suite: 5 outdated tests updated to current wording / relative dates; 55/55 pass.

## Pen test 2 (v64.3 → fixes in v64.4)
Live probes (read-only) + independent code review. No critical findings; live tables, private columns and admin functions all refused the public key; "Confirm email" is on.

Fixed in v64.4 (site upload + `20261201_pen_test_fixes.sql` + redeploy `send-email` and `admin-extract-listing`):
- Staff Blacklist "Unblock" button passed listing data unsafely (third sink, missed before) → `jsArg`.
- Signed-in visitors could read submitter emails (only `anon` had been restricted) → column grants for `authenticated`; staff pages read through the admin functions. **Run the SQL after the v64.4 upload.**
- Newsletter: client-chosen confirm token (double opt-in bypass) → insert trigger; sign-up function can no longer rewrite an active subscriber (can only switch an edition on).
- Public inserts could forge hidden fields (featured, counts, aliases, confidence, category, created time) → guard trigger resets them, caps lengths, whitelists category, forces http(s) links. Owner direct UPDATE policy replaced by staff-only; owners edit via `update_my_submission` (no category change, link check, caps; unconfirmed stays unconfirmed).
- send-email: viewers are not staff; rate limit decided atomically in SQL per inbox (Gmail dots/+tags folded) with an overall hourly cap, counted after validation; resend/confirmed only for active subscribers; staff-alert limit for signed-in submitters; listing text capped; wallet/live links escaped.
- http → https redirect (`X-Forwarded-Proto`); more blocked file types.
- CSV exports (dining, audit, blacklist) neutralise formulas; missing Events export added; newsletter send reads all subscribers (was capped at 1,000).
- AI import saves as Pending by default; confidence capped at 79 when the AI flagged anything or the link is on another site; page text cannot close its own wrapper.
- Newsroom/business links limited to http(s); public newsletter preview sandboxed.
- Old notes file with a one-time link and personal email removed from the repository (kept locally; still in git history).

Still open: CSP allows inline scripts (needs staff pages rewritten to listeners + nonces; pairs with the Turnstile phase); unsubscribe by email without token; AI import SSRF edge cases (DNS rebinding, NAT64); a rejected listing can be resubmitted by its owner (goes back to staff review).
