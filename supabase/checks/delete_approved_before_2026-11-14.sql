-- Delete APPROVED listings (events, dining, sales) whose dates ended before 14 November 2026.
-- Undated listings (no start date) are NOT touched — update those by hand
-- (staff page → Events/Dining/Sales → Dates: Undated).
-- A listing counts as ended when its last day (end date, or start date if it has no end date)
-- is before 2026-11-14. Multi-day or recurring listings still running on/after 14 Nov are kept.
-- Run ONE STEP AT A TIME in the Supabase SQL editor.

-- STEP 1. Backup of everything this would delete -----------------------------------------
create table if not exists public.vendor_events_deleted_20261115 as
    select * from public.vendor_events
    where status = 'approved'
      and event_start_date is not null
      and coalesce(expires_after, event_start_date) < date '2026-11-14';
select count(*) as rows_backed_up from public.vendor_events_deleted_20261115;

-- STEP 2. Preview (nothing changes) ----------------------------------------------------------
select coalesce(category, '(none)') as category, count(*) as to_delete,
       min(coalesce(expires_after, event_start_date)) as oldest_end,
       max(coalesce(expires_after, event_start_date)) as newest_end
from public.vendor_events
where status = 'approved'
  and event_start_date is not null
  and coalesce(expires_after, event_start_date) < date '2026-11-14'
group by 1 order by 2 desc;

-- Undated approved listings that will be KEPT for you to update:
select id, category, business_name, title, event_date_label
from public.vendor_events
where status = 'approved' and event_start_date is null
order by created_at desc;

-- STEP 3. Delete -----------------------------------------------------------------------------
-- delete from public.vendor_events
-- where status = 'approved'
--   and event_start_date is not null
--   and coalesce(expires_after, event_start_date) < date '2026-11-14';

-- UNDO (only if needed): put them back
-- insert into public.vendor_events select * from public.vendor_events_deleted_20261115
--   where id not in (select id from public.vendor_events);
-- When you are happy: drop table public.vendor_events_deleted_20261115;
