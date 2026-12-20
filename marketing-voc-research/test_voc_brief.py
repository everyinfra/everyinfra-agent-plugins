import io
import json
import unittest
from contextlib import redirect_stdout

import voc_brief


class TestMarketingVocResearch(unittest.TestCase):
    def test_build_research_plan_default_and_exact_params(self) -> None:
        plan = voc_brief.build_research_plan(
            brand="AcmeCRM",
            domain="acmecrm.com",
            landing_url="https://acmecrm.com",
        )
        by_ch = {item.channel: item for item in plan}
        self.assertEqual(set(by_ch), {"trustpilot", "g2", "app_store", "reddit", "tiktok", "landing_page"})
        self.assertEqual(by_ch["trustpilot"].payload, {"platform": "trustpilot", "action": "reviews", "params": {"company": "acmecrm.com"}})
        self.assertEqual(by_ch["g2"].payload, {"platform": "g2", "action": "search", "params": {"keyword": "AcmeCRM"}})
        self.assertEqual(by_ch["app_store"].payload, {"platform": "app_store", "action": "search", "params": {"keyword": "AcmeCRM"}})
        self.assertEqual(by_ch["reddit"].payload, {"platform": "reddit", "action": "painpoint", "params": {"keyword": "AcmeCRM"}})
        self.assertEqual(by_ch["tiktok"].payload, {"platform": "tiktok", "action": "search", "params": {"keyword": "AcmeCRM review"}})
        self.assertEqual(by_ch["landing_page"].endpoint, "/api/v1/search")
        self.assertEqual(by_ch["landing_page"].payload, {"tool": "read", "url": "https://acmecrm.com"})

    def test_build_research_plan_with_direct_g2_and_app_id(self) -> None:
        plan = voc_brief.build_research_plan(
            brand="AcmeCRM",
            domain="acmecrm.com",
            g2_url="https://www.g2.com/products/acmecrm/reviews",
            app_id="123456789",
        )
        by_ch = {item.channel: item for item in plan}
        self.assertEqual(by_ch["g2"].payload["action"], "reviews")
        self.assertEqual(by_ch["g2"].payload["params"], {"url": "https://www.g2.com/products/acmecrm/reviews"})
        self.assertEqual(by_ch["app_store"].payload["action"], "reviews")
        self.assertEqual(by_ch["app_store"].payload["params"], {"app_id": "123456789"})

    def test_extract_quotes_and_render_brief(self) -> None:
        sample_resp = {
            "results": [
                {
                    "text": "Onboarding took three weeks and reporting exports require the enterprise add-on.",
                    "rating": 2,
                    "url": "https://www.trustpilot.com/reviews/example-1",
                },
                {"text": "too short"},
            ]
        }
        quotes = voc_brief.extract_quotes("trustpilot", sample_resp, limit=3)
        self.assertEqual(len(quotes), 1)
        self.assertEqual(quotes[0].channel, "trustpilot")
        self.assertEqual(quotes[0].rating, "2")

        report = voc_brief.VocReport(
            brand="AcmeCRM",
            domain="acmecrm.com",
            landing_url="https://acmecrm.com",
            landing_excerpt="Launch your entire revenue workflow in 5 minutes with transparent pricing.",
            quotes=quotes,
        )
        md = voc_brief.render_voc_brief(report)
        self.assertIn("# VoC Campaign Brief — AcmeCRM", md)
        self.assertIn("https://everyinfra.com/app?ref=d1-mktvoc-b1", md)
        self.assertIn("Onboarding took three weeks", md)
        self.assertIn("Launch your entire revenue workflow in 5 minutes", md)

    def test_dry_run_cli_outputs_valid_json(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = voc_brief.main(["--brand", "AcmeCRM", "--domain", "acmecrm.com", "--dry-run"])
        self.assertEqual(rc, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(len(parsed), 5)


if __name__ == "__main__":
    unittest.main()
