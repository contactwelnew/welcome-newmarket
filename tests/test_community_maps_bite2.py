import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RPC_SQL = ROOT / "supabase" / "migrations" / "20270109_community_maps_submit_rpcs.sql"
EDGE_FN = ROOT / "supabase" / "functions" / "maps-submit" / "index.ts"
HTACCESS = ROOT / "website" / ".htaccess"


class TestCommunityMapsBite2(unittest.TestCase):
    def setUp(self):
        self.sql = RPC_SQL.read_text(encoding="utf-8")
        self.fn = EDGE_FN.read_text(encoding="utf-8")
        self.ht = HTACCESS.read_text(encoding="utf-8")

    def test_all_bite2_rpcs_restricted_to_service_role(self):
        rpcs = [
            "cm_rpc_rate_allow(text, int, int)",
            "cm_rpc_geocode_get(text)",
            "cm_rpc_geocode_put(text, double precision, double precision, text, text)",
            "cm_rpc_create_submission(jsonb)",
            "cm_rpc_verify_submission_email(uuid)",
            "cm_rpc_record_photo(jsonb)",
            "cm_rpc_report_or_remove(jsonb)",
        ]
        for sig in rpcs:
            self.assertIn(f"revoke all on function public.{sig} from public, anon, authenticated;", self.sql)
            self.assertIn(f"grant execute on function public.{sig} to service_role;", self.sql)

    def test_edge_function_enforces_turnstile_cors_bounds_and_hmac(self):
        self.assertIn("https://challenges.cloudflare.com/turnstile/v0/siteverify", self.fn)
        self.assertIn("ALLOWED_ORIGINS", self.fn)
        self.assertIn("YORK_SIMCOE_BOUNDS", self.fn)
        self.assertIn("ALLOWED_PHOTO_EXT", self.fn)
        self.assertIn("verifyTokenSignature", self.fn)

    def test_htaccess_allows_turnstile_in_csp(self):
        self.assertIn("https://challenges.cloudflare.com", self.ht)


if __name__ == "__main__":
    unittest.main()
