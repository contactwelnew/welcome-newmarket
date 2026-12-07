-- Modularization & Maintenance Gate (v3.16+)
-- Stores per-site feature module toggles, sub-feature configs (e.g., Community Maps),
-- and the Maintenance Mode switch so sites launch behind a Magic-Link admin gate.

CREATE TABLE IF NOT EXISTS public.site_modules (
  module_key TEXT PRIMARY KEY,
  enabled BOOLEAN NOT NULL DEFAULT false,
  config JSONB NOT NULL DEFAULT '{}'::jsonb,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_by UUID REFERENCES auth.users(id) ON DELETE SET NULL
);

ALTER TABLE public.site_modules ENABLE ROW LEVEL SECURITY;

-- Public & authenticated clients can read active modules and maintenance_mode
DROP POLICY IF EXISTS "Public can read site_modules" ON public.site_modules;
CREATE POLICY "Public can read site_modules"
  ON public.site_modules
  FOR SELECT
  TO anon, authenticated
  USING (true);

-- Only staff admins can insert/update/delete module settings
DROP POLICY IF EXISTS "Admins can manage site_modules" ON public.site_modules;
CREATE POLICY "Admins can manage site_modules"
  ON public.site_modules
  FOR ALL
  TO authenticated
  USING (
    EXISTS (
      SELECT 1 FROM public.user_profiles up
      WHERE up.id = auth.uid()
        AND lower(coalesce(up.role, '')) IN ('super_admin', 'second_admin', 'admin')
    )
  )
  WITH CHECK (
    EXISTS (
      SELECT 1 FROM public.user_profiles up
      WHERE up.id = auth.uid()
        AND lower(coalesce(up.role, '')) IN ('super_admin', 'second_admin', 'admin')
    )
  );

-- Seed Starter defaults: Maintenance Mode ON, optional modules OFF for structured rollout
INSERT INTO public.site_modules (module_key, enabled, config)
VALUES
  ('maintenance_mode', true, '{"message": "We are building something great for our community. Check back soon!"}'::jsonb),
  ('events', false, '{}'::jsonb),
  ('dining', false, '{}'::jsonb),
  ('sales', false, '{}'::jsonb),
  ('perks', false, '{}'::jsonb),
  ('newsletter', false, '{}'::jsonb),
  ('ai_assistant', false, '{}'::jsonb),
  ('community_maps', false, '{"maps": ["holiday_lights"]}'::jsonb),
  ('advertising', false, '{}'::jsonb),
  ('content_acquisition', false, '{}'::jsonb),
  ('weather', false, '{}'::jsonb)
ON CONFLICT (module_key) DO NOTHING;
