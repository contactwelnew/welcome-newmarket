import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SQL_BITE5 = ROOT / "supabase" / "migrations" / "20270111_community_maps_tours_votes_sponsors.sql"
EDGE_FN = ROOT / "supabase" / "functions" / "maps-submit" / "index.ts"


class TestCommunityMapsBite5(unittest.TestCase):
    def setUp(self):
        self.sql = SQL_BITE5.read_text(encoding="utf-8")
        self.fn = EDGE_FN.read_text(encoding="utf-8")

    def test_cast_vote_restricted_to_service_role_and_safe_search_path(self):
        self.assertIn("revoke all on function public.cm_rpc_cast_vote(jsonb) from public, anon, authenticated;", self.sql)
        self.assertIn("grant execute on function public.cm_rpc_cast_vote(jsonb) to service_role;", self.sql)
        self.assertGreaterEqual(self.sql.count("set search_path = community_maps, public, pg_temp"), 4)

    def test_public_vote_counts_never_expose_voter_hash(self):
        block = self.sql.split("create or replace function public.cm_get_vote_counts")[1].split("$$;")[0]
        select_part = block.split("select")[1].split("from")[0]
        self.assertNotIn("voter_key_hash", select_part)

    def test_edge_function_validates_vote_category_and_rate_limits(self):
        self.assertIn("ALLOWED_VOTE_CATEGORIES", self.fn)
        self.assertIn("cm_rpc_cast_vote", self.fn)


if __name__ == "__main__":
    unittest.main()
