-- Reset: remove crawler/import listings and undated crawler items, keep listings people submitted.
-- Run in the Supabase SQL editor ONE STEP AT A TIME, reading each result before the next step.
-- Step 1 makes a full copy of the table first, so everything can be put back.

-- STEP 1. Backup (a full copy of every listing) --------------------------------------------
create table if not exists public.vendor_events_backup_20261115 as
    select * from public.vendor_events;
select count(*) as rows_backed_up from public.vendor_events_backup_20261115;

-- STEP 2. Preview: what would be deleted (nothing is changed yet) --------------------------
-- 2a. Crawler / import listings, by type
select coalesce(category, '(none)') as category, count(*) as crawler_rows,
       count(*) filter (where event_start_date is null) as of_which_undated
from public.vendor_events
where lower(submitter_email) = 'crawler@yourdomain.ca'
group by 1 order by 2 desc;

-- 2b. Undated listings NOT from the crawler (these are KEPT; check the list)
select id, status, category, business_name, title, submitter_email, event_date_label
from public.vendor_events
where event_start_date is null
  and lower(coalesce(submitter_email, '')) <> 'crawler@yourdomain.ca'
order by created_at desc;

-- STEP 3. Delete the crawler / import listings ----------------------------------------------
-- delete from public.vendor_events
-- where lower(submitter_email) = 'crawler@yourdomain.ca';

-- STEP 4 (optional). Delete specific undated listings from 2b by id, e.g.
-- delete from public.vendor_events where id in ('paste-id-1', 'paste-id-2');

-- STEP 5. Rebuild: run the newsletter pipeline (GitHub → Actions → run_pipeline → Run workflow)
-- or the staff page's "Sync Scraped Events to Calendar". Undated items are now skipped.

-- UNDO (only if something went wrong): put the backup back
-- insert into public.vendor_events select * from public.vendor_events_backup_20261115
--   where id not in (select id from public.vendor_events);
-- When you are happy, the backup can be removed: drop table public.vendor_events_backup_20261115;
