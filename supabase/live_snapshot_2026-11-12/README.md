# Live database snapshot — 2026-11-12 (pre-lockdown)

These two files capture the Supabase project's functions and row-level-security
policies as they existed on 2026-11-12, BEFORE the migration
`20261112_lock_down_functions_and_policies.sql` was applied.

- `policies_and_function_metadata.json` — every table's RLS policies, plus each
  SECURITY DEFINER function's flags (definer, anon_can_run, checks_admin).
- `function_source_and_triggers.json` — full source of every SECURITY DEFINER
  function, triggers, `user_profiles` columns, and row counts.

Kept for reference only. They contain no credentials (function bodies and policy
definitions only). See HANDOVER_2026-11-12.md section 6 for the current model.
