-- ============================================================================
-- Your Community — Deduplicate Listings & Events + Public Business Submission RPC
-- File: C:\Users\robel\WebProjects\welcomegeorgina-redesign\supabase\migrations\20270126_deduplicate_listings_and_events.sql
-- Safe to re-run (idempotent). Preserves removed slugs in old_slugs for redirects.
-- ============================================================================

-- 1. Safe public business directory submission RPC (used by /claim-benefits)
--    Forces status = 'pending' and checks canonical duplicates before inserting.
create or replace function public.wg_submit_business_listing(
    p_name text,
    p_category text,
    p_community text,
    p_location text,
    p_phone text default null,
    p_link text default null,
    p_contact_email text default null,
    p_notes text default null
)
returns jsonb
language plpgsql
security definer
set search_path = public
as $$
declare
    v_name text := btrim(coalesce(p_name, ''));
    v_cat text := btrim(coalesce(p_category, 'Local Business'));
    v_comm text := coalesce(nullif(btrim(coalesce(p_community, '')), ''), 'Georgina');
    v_loc text := btrim(coalesce(p_location, ''));
    v_phone text := nullif(btrim(coalesce(p_phone, '')), '');
    v_link text := nullif(btrim(coalesce(p_link, '')), '');
    v_email text := nullif(lower(btrim(coalesce(p_contact_email, ''))), '');
    v_notes text := nullif(btrim(coalesce(p_notes, '')), '');
    v_norm text;
    v_existing record;
    v_id uuid;
    v_slug text;
begin
    if length(v_name) < 2 then
        return jsonb_build_object('ok', false, 'error', 'Please enter a valid business name.');
    end if;
    if length(v_loc) < 3 then
        return jsonb_build_object('ok', false, 'error', 'Please enter a business location or service area.');
    end if;

    v_norm := regexp_replace(lower(regexp_replace(v_name, '^the\s+', '', 'i')), '[^a-z0-9]+', '', 'g');

    select id, name, slug, community, status
      into v_existing
      from public.directory_listings
     where regexp_replace(lower(regexp_replace(coalesce(name, ''), '^the\s+', '', 'i')), '[^a-z0-9]+', '', 'g') = v_norm
        or (v_phone is not null and regexp_replace(coalesce(phone, ''), '\D+', '', 'g') = regexp_replace(v_phone, '\D+', '', 'g') and length(regexp_replace(v_phone, '\D+', '', 'g')) >= 10)
     order by (status = 'approved') desc, created_at asc
     limit 1;

    if v_existing.id is not null then
        return jsonb_build_object(
            'ok', false,
            'duplicate', true,
            'existing_id', v_existing.id,
            'existing_name', v_existing.name,
            'existing_slug', v_existing.slug,
            'existing_community', v_existing.community,
            'existing_status', v_existing.status,
            'error', 'This business already exists in our directory. Please update or claim the existing listing instead of creating a duplicate.'
        );
    end if;

    insert into public.directory_listings (
        name, category, community, location, phone, link, contact_email, notes,
        status, source, listing_type
    ) values (
        v_name,
        coalesce(nullif(v_cat, ''), 'Local Business'),
        v_comm,
        v_loc,
        v_phone,
        v_link,
        v_email,
        v_notes,
        'pending',
        'public_submission',
        'business'
    )
    returning id, slug into v_id, v_slug;

    return jsonb_build_object('ok', true, 'id', v_id, 'slug', v_slug);
end;
$$;

revoke all on function public.wg_submit_business_listing(text, text, text, text, text, text, text, text) from public;
grant execute on function public.wg_submit_business_listing(text, text, text, text, text, text, text, text) to anon, authenticated;

-- 2. Merge & deduplicate confirmed duplicate directory_listings and vendor_events
do $$
declare
    v_pair record;
    v_keep_id uuid;
    v_drop_id uuid;
    v_has_dir_id_col boolean;
    v_has_scrape_state boolean;
    v_has_admin_notes boolean;
    v_drop_slug text;
    v_drop_old text[];
begin
    select exists (
        select 1 from information_schema.columns
         where table_schema = 'public' and table_name = 'vendor_events' and column_name = 'directory_listing_id'
    ) into v_has_dir_id_col;

    select exists (
        select 1 from information_schema.tables
         where table_schema = 'public' and table_name = 'business_scrape_state'
    ) into v_has_scrape_state;

    select exists (
        select 1 from information_schema.tables
         where table_schema = 'public' and table_name = 'directory_listing_admin_notes'
    ) into v_has_admin_notes;

    -- Confirmed duplicate directory_listings pairs (keep_slug, drop_slug)
    for v_pair in
        select * from (values
            ('georgina-farmers-market', 'georgina-farmers-market-2'),
            ('routes-connecting-communities', 'routes-connecting-communities-2'),
            ('the-belvedere-cookhouse-and-saloon', 'the-belvedere-cookhouse-and-saloon-2'),
            ('baileys-homestead-restaurant', 'baileys-homestead-restaurant-2'),
            ('cheerful-media', 'cheerful-media-2'),
            ('autism-unplugged-learning-centre', 'autism-unplugged-learning-centre-keswick'),
            ('kings-tavern-keswick', 'kings-tavern'),
            ('mansion-house-restaurant', 'the-mansion-house-restaurant-and-bar'),
            ('krates-marina', 'krates-keswick'),
            ('club-55-keswick-seniors-centre', 'club-55-keswick'),
            ('town-of-georgina-civic-centre', 'town-of-georgina'),
            ('the-salvation-army-jacksons-point-conference-centre', 'the-salvation-army'),
            ('high-street-commercial-district', 'downtown-sutton-business-improvement-area'),
            ('the-queensway-barbershop', 'ottothebarber-inc'),
            ('solas-presents-solas-canada', 'solas-canada'),
            ('the-link-georgina-arts-and-community-centre', 'the-link')
        ) as t(keep_slug, drop_slug)
    loop
        select id into v_keep_id from public.directory_listings where slug = v_pair.keep_slug limit 1;
        select id, slug, old_slugs into v_drop_id, v_drop_slug, v_drop_old from public.directory_listings where slug = v_pair.drop_slug limit 1;

        if v_keep_id is not null and v_drop_id is not null and v_keep_id <> v_drop_id then
            -- Merge missing metadata from drop into keep + preserve drop slug in old_slugs
            update public.directory_listings k
               set phone = coalesce(nullif(btrim(k.phone), ''), nullif(btrim(d.phone), '')),
                   link = case
                       when k.link is null or btrim(k.link) = '' or k.link ~* 'profile\.cheerfulmedia\.ca' or k.link ~* 'facebook\.com/events/' or k.link ~* 'eventbrite\.' or k.link ~* '\.pdf$'
                       then coalesce(nullif(btrim(d.link), ''), k.link)
                       else k.link
                   end,
                   location = coalesce(nullif(btrim(k.location), ''), nullif(btrim(d.location), '')),
                   notes = coalesce(nullif(btrim(k.notes), ''), nullif(btrim(d.notes), '')),
                   contact_email = coalesce(nullif(btrim(k.contact_email), ''), nullif(btrim(d.contact_email), '')),
                   image_url = coalesce(nullif(btrim(k.image_url), ''), nullif(btrim(d.image_url), '')),
                   menu_items = coalesce(k.menu_items, d.menu_items),
                   old_slugs = (
                       select array_agg(distinct s)
                         from unnest(coalesce(k.old_slugs, '{}') || array[d.slug] || coalesce(d.old_slugs, '{}')) as s
                        where s is not null and s <> '' and s <> k.slug
                   )
              from public.directory_listings d
             where k.id = v_keep_id and d.id = v_drop_id;

            if v_has_dir_id_col then
                execute 'update public.vendor_events set directory_listing_id = $1 where directory_listing_id = $2'
                using v_keep_id, v_drop_id;
            end if;

            if v_has_scrape_state then
                execute 'delete from public.business_scrape_state where directory_listing_id = $1'
                using v_drop_id;
            end if;

            if v_has_admin_notes then
                execute 'delete from public.directory_listing_admin_notes where business_id = $1 and exists (select 1 from public.directory_listing_admin_notes where business_id = $2)'
                using v_drop_id, v_keep_id;
                execute 'update public.directory_listing_admin_notes set business_id = $1 where business_id = $2'
                using v_keep_id, v_drop_id;
            end if;

            delete from public.directory_listings where id = v_drop_id;
        end if;
    end loop;

    -- Remove Eventbrite aggregator stub rows from Business Directory
    delete from public.directory_listings where slug in ('eventbrite', 'eventbrite-georgina');

    -- Clear accidentally saved Cheerful Media phone from Vanto Bar & Grill
    update public.directory_listings
       set phone = null
     where slug = 'vanto-bar-and-grill'
       and regexp_replace(coalesce(phone, ''), '\D+', '', 'g') = '9059991464';

    -- Confirmed duplicate vendor_events pairs (keep_slug, drop_slug)
    for v_pair in
        select * from (values
            ('sharon-house-tap-and-kitchen-daily-specials-georgina', 'sharon-house-tap-and-kitchen-daily-specials-georgina-2'),
            ('sharon-house-tap-and-kitchen-daily-specials-georgina', 'sharon-house-tap-and-kitchen-daily-specials-georgina-3'),
            ('saturday-specials-ribs-and-wings-georgina', 'saturday-specials-ribs-and-wings-georgina-2'),
            ('ring-in-2027-new-years-eve-gala-at-the-briars-georgina', 'ring-in-2027-new-years-eve-gala-at-the-briars-georgina-2'),
            ('christmas-snowman-paint-night-at-the-briars-georgina', 'christmas-snowman-paint-night-at-the-briars-georgina-2'),
            ('a-little-winter-wonderland-under-the-northern-lights-georgina', 'a-little-winter-wonderland-under-the-northern-lights-georgina-2'),
            ('headshot-day-georgina', 'headshot-day-georgina-2'),
            ('the-bomb-a-retro-80s-live-experience-georgina', 'the-bomb-a-retro-80s-live-experience-georgina-2'),
            ('an-elvis-christmas-georgina', 'an-elvis-christmas-georgina-2'),
            ('council-new-years-levee-georgina', 'council-new-years-levee-georgina-2'),
            ('marking-remembrance-day-and-more-this-november-in-georgina', 'marking-remembrance-day-and-more-this-november-in-georgina-2'),
            ('georginas-official-election-results', 'georginas-official-election-results-2'),
            ('classic-albums-live-stevie-ray-vaughan-texas-flood-georgina', 'sltpa-presents-classic-albums-live-stevie-ray-vaughan-texas-georgina'),
            ('the-devin-cuddy-band-georgina', 'sltpa-presents-the-devin-cuddy-band-georgina'),
            ('essence-of-the-nutcracker-georgina', 'sltpa-presents-essence-of-the-nutcracker-georgina'),
            ('brent-butt-georgina', 'sltpa-presents-brent-butt-georgina'),
            ('link-winter-market-georgina', 'the-link-winter-market-georgina-2'),
            ('link-winter-market-georgina-2', 'the-link-winter-market-georgina'),
            ('winter-skate-keswick', 'free-winter-skate-keswick'),
            ('gtapreneurs-december-15-2026-newmarket-business-networking-georgina', 'gtapreneurs-december-15-2026-newmarket-holiday-business-georgina'),
            ('georgina-holiday-market', 'georgina-holiday-market-at-autism-unplugged-learning-centre'),
            ('christmas-sale-at-the-salvation-army-georgina', 'sale-christmas-sale-at-the-salvation-army-georgina-cc'),
            ('read-between-the-wines-book-club-november-meetup-georgina-2', 'november-2025-meetup-night-1-georgina'),
            ('read-between-the-wines-book-club-november-meetup-georgina', 'november-2025-meetup-night-2-georgina')
        ) as t(keep_slug, drop_slug)
    loop
        select id into v_keep_id from public.vendor_events where slug = v_pair.keep_slug limit 1;
        select id into v_drop_id from public.vendor_events where slug = v_pair.drop_slug limit 1;

        if v_keep_id is not null and v_drop_id is not null and v_keep_id <> v_drop_id then
            update public.vendor_events k
               set summary = case when length(coalesce(k.summary, '')) < length(coalesce(d.summary, '')) then d.summary else k.summary end,
                   link = case
                       when k.link is null or btrim(k.link) = '' or k.link ~* '^https?://(www\.)?welcomegeorgina\.ca/?$'
                       then coalesce(nullif(btrim(d.link), ''), k.link)
                       else k.link
                   end,
                   image_url = coalesce(nullif(btrim(k.image_url), ''), nullif(btrim(d.image_url), '')),
                   category = case when k.category is null or btrim(k.category) = '' or k.category = 'Community' then coalesce(nullif(btrim(d.category), ''), k.category) else k.category end,
                   old_slugs = (
                       select array_agg(distinct s)
                         from unnest(coalesce(k.old_slugs, '{}') || array[d.slug] || coalesce(d.old_slugs, '{}')) as s
                        where s is not null and s <> '' and s <> k.slug
                   )
              from public.vendor_events d
             where k.id = v_keep_id and d.id = v_drop_id;

            delete from public.vendor_events where id = v_drop_id;
        end if;
    end loop;

    -- Remove exact-duplicate pending vendor_events when an approved copy already exists
    delete from public.vendor_events p
     where p.status = 'pending'
       and exists (
           select 1 from public.vendor_events a
            where a.status = 'approved'
              and a.id <> p.id
              and regexp_replace(lower(coalesce(a.title, '')), '[^a-z0-9]+', '', 'g')
                  = regexp_replace(lower(coalesce(p.title, '')), '[^a-z0-9]+', '', 'g')
              and (
                  (a.event_start_date is not null and a.event_start_date = p.event_start_date)
                  or (a.category = 'dining' and p.category = 'dining' and lower(btrim(coalesce(a.business_name, ''))) = lower(btrim(coalesce(p.business_name, ''))))
              )
       );

    -- Normalize closely worded / messy directory_listings categories to the single canonical list
    update public.directory_listings set category = 'Retail & Shopping' where lower(btrim(category)) in ('retail & shopping area', 'special_sale', 'farmers'' market');
    update public.directory_listings set category = 'Dining & Restaurant' where lower(btrim(category)) in ('dining & food', 'dining');
    update public.directory_listings set category = 'Health & Wellness' where lower(btrim(category)) in ('healthcare & wellness', 'healthcare & compassionate care');
    update public.directory_listings set category = 'Arts & Culture' where lower(btrim(category)) in ('artisanal studio', 'community & arts hub', 'entertainment & venue', 'museum & heritage', 'theatre & performing arts');
    update public.directory_listings set category = 'Marine & Waterfront' where lower(btrim(category)) in ('marina & resort', 'marina & waterfront', 'marine & boating', 'marine & resort', 'marine & transportation', 'waterfront & beach', 'waterfront & pier');
    update public.directory_listings set category = 'Recreation & Parks' where lower(btrim(category)) in ('arena & community complex', 'arena & recreation complex', 'conservation & nature trails', 'education & fitness', 'fitness & recreation', 'outdoor sports & recreation', 'provincial park & camping', 'recreation & fitness', 'recreation & trails', 'sports & golf');
    update public.directory_listings set category = 'Community Organization' where lower(btrim(category)) in ('charitable organization', 'community hall & arena', 'community hall & venue', 'community service club', 'community support', 'community transportation', 'fairgrounds & events', 'seniors & community centre', 'social & community club', 'veterans & community hall', 'wildlife rescue & education', 'upcoming_events');
    update public.directory_listings set category = 'Library & Learning' where lower(btrim(category)) in ('agriculture & education', 'vocational & skills training', 'library_events');
    update public.directory_listings set category = 'Tourism & Accommodation' where lower(btrim(category)) in ('conference centre & camp', 'resort & event venue');
    update public.directory_listings set category = 'Municipal Government' where lower(btrim(category)) in ('municipal_news');
    update public.directory_listings set category = 'Local Business' where lower(btrim(category)) in ('business & networking', 'local business event & networking', 'media & broadcasting', 'eventbrite_meetup');

    -- Backfill directory_listing_id on vendor_events matching an approved business by canonical name
    -- (handles spacing/prefix variants such as "The Cornerhouse Bistro" -> "Corner House Bistro")
    if v_has_dir_id_col then
        execute $sql$
            update public.vendor_events ve
               set directory_listing_id = dl.id
              from public.directory_listings dl
             where ve.directory_listing_id is null
               and dl.status = 'approved'
               and length(regexp_replace(lower(regexp_replace(coalesce(ve.business_name, ''), '^the\s+', '', 'i')), '[^a-z0-9]+', '', 'g')) >= 4
               and regexp_replace(lower(regexp_replace(coalesce(ve.business_name, ''), '^the\s+', '', 'i')), '[^a-z0-9]+', '', 'g')
                 = regexp_replace(lower(regexp_replace(coalesce(dl.name, ''), '^the\s+', '', 'i')), '[^a-z0-9]+', '', 'g')
        $sql$;
    end if;
end;
$$;

notify pgrst, 'reload schema';
