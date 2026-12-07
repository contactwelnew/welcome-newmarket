import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIGRATION = ROOT / "supabase" / "migrations" / "20270108_community_maps.sql"


class TestCommunityMapsSql(unittest.TestCase):
    def setUp(self):
        self.sql = MIGRATION.read_text(encoding="utf-8")

    def test_private_schema_not_exposed(self):
        self.assertIn("create schema if not exists community_maps;", self.sql)
        self.assertIn("revoke all on schema community_maps from public, anon, authenticated;", self.sql)
        self.assertIn("enable row level security", self.sql)

    def test_public_rpc_uses_safe_search_path_and_no_pii(self):
        self.assertIn("create or replace function public.cm_get_public_displays", self.sql)
        self.assertIn("set search_path = community_maps, public, pg_temp", self.sql)
        # Ensure private fields are never projected in cm_get_public_displays
        rpc_block = self.sql.split("create or replace function public.cm_get_public_displays")[1].split("$$;")[0]
        for forbidden in ("private_address", "email_hash", "private_evidence", "private_details", "private_key"):
            self.assertNotIn(forbidden, rpc_block)

    def test_pending_bucket_is_private(self):
        self.assertRegex(
            self.sql,
            r"\('maps-pending-photos',\s*'maps-pending-photos',\s*false,",
        )
        self.assertRegex(
            self.sql,
            r"\('maps-public-photos',\s*'maps-public-photos',\s*true,",
        )

    def test_reusable_map_types_seeded(self):
        self.assertIn("'christmas-lights'", self.sql)
        self.assertIn("'garage-sales'", self.sql)
        self.assertIn("'light-up-york-region-2026'", self.sql)


if __name__ == "__main__":
    unittest.main()
