# Mandatory Project Rules & Guardrails (Your Community & Your Community)

These rules apply to **every** turn, edit, build, and release across both repositories:
- **Your Community:** `C:\Users\robel\WebProjects\welcomegeorgina-redesign` (`https://yourdomain.ca`, Supabase `YOUR_SUPABASE_PROJECT_REF`)
- **Your Community:** `C:\Users\robel\WebProjects\welcome-eg` (`https://yourdomain.ca`, Supabase `YOUR_SUPABASE_PROJECT_REF`)

## Hard Rules (Non-Negotiable)
1. **Never Create Production Files Until Explicitly Told:** Never run `_work/build_production.py` or generate production `.zip` packages until the user explicitly instructs you to build the production files.
2. **Always Increment Production Version Numbers:** Always update production file packages with sequential incremental `VERSION` numbers in `_work/build_production.py` on both repos before building `.zip` packages (currently `3.15`; next build must be `3.16`).
3. **Always Provide Full Windows File Paths:** Always display the complete, visible Windows path (e.g., `C:\full\path\to\file.ext` alongside a clickable `file://` link) for every file the user needs to work with (production zips, SQL migrations, backups, configs, scratch scripts) — never hide the path behind a basename-only link.
4. **Security Pentest Cadence:** Run a full security pentest **every two restarts, or sooner if a lot of features have changed and a lot of code has been updated** (covering RLS, RPC privileges, Edge Function JWT/origin/rate-limit checks, secret scanning, and XSS hygiene). Last completed: `2026-12-03` at `v3.15` (`0` Critical / `0` High / `0` Medium).
5. **Strict Dual-Site Feature Parity:** Every feature, fix, guide update, SQL migration, and Edge Function must ship at strict feature parity across both Your Community and Your Community.
6. **Strictly Surgical Edits Only:** Change the minimum code needed to satisfy the user's request—no hallucinations, no unrequested refactors, and no drift.
7. **Locked Header, Footer, Gallery, Forms & Sizing (Explicit Permission Required):**
   - **Header** (`Navbar.jsx`, static headers in `website/shared/config.js`), **Site-Wide Photo Gallery** (`HeroGallery.jsx`), **Footer** (`Footer.jsx`, static footers in `website/shared/config.js`), and **ALL Forms** (`GuidedFormPrimitives.jsx`, `submissionLogic.js`, `ListingSubmissionForm.jsx`, `SchedulePicker.jsx`, `DuplicateWarningModal.jsx`, `AgreementCheckboxes.jsx`, `ClaimBusinessModal.jsx`, `SomethingChangedModal.jsx`, `BugReportModal.jsx`, `Contact.jsx`, `ClaimBenefits.jsx`, `NewsletterSubscribe.jsx`, `website/shared/unified-form.js`, and `website/hamper/apply.html`) are **LOCKED from accidental changes**.
   - **You MUST ask the user for explicit permission before making any future edits to the Header, Footer, or any Form.**
   - Preserve locked sizing (`>= 16px` text & inputs, `>= 44px` touch targets, `19px` desktop top navigation; `site-src/tests/mobile_sizing_lock.test.js` and `site-src/tests/form_lock.test.js` must pass).
   - No automatic scroll-to-top behavior anywhere unless explicitly requested.
8. **Role-Based Admin Sign-In:** Only Super Admins (`admin@yourdomain.ca`, `contact@yourdomain.ca`) use password sign-in on `/staff/login.html`; all other staff roles use Email Magic Link.
