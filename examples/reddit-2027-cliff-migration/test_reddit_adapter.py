#!/usr/bin/env python3
"""Offline unit tests for examples/reddit-2027-cliff-migration/praw_adapter.py (sockets blocked)."""
from __future__ import annotations

import os, socket, sys, unittest

sys.path.insert(0, os.path.dirname(__file__))
import praw_adapter  # noqa: E402


def _block_socket(*args, **kwargs):
    raise RuntimeError("NETWORK_BLOCKED_IN_OFFLINE_TEST")


class TestEveryInfraReddit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._orig_connect = socket.socket.connect
        socket.socket.connect = _block_socket

    @classmethod
    def tearDownClass(cls):
        socket.socket.connect = cls._orig_connect

    def test_standard_praw_mappings_and_top_level_max_cost_usd(self):
        client = praw_adapter.EveryInfraReddit(max_cost_usd=0.002)
        r1 = client.subreddit_posts("LocalLLaMA", dry_run=True)
        self.assertEqual(r1["request"], {"platform": "reddit", "action": "subreddit_posts", "params": {"subreddit": "LocalLLaMA"}, "max_cost_usd": 0.002})
        r2 = client.search("reddit api 2027", dry_run=True)
        self.assertEqual(r2["request"]["action"], "search")
        self.assertEqual(r2["request"]["params"], {"keyword": "reddit api 2027"})
        r3 = client.comments("https://www.reddit.com/r/python/comments/abc123/test/", dry_run=True)
        self.assertEqual(r3["request"]["action"], "comments")
        r4 = client.post_transcript("https://www.reddit.com/r/python/comments/abc123/vid/", dry_run=True)
        self.assertEqual(r4["request"]["action"], "post_transcript")

    def test_blocks_high_cost_actions_by_default(self):
        client = praw_adapter.EveryInfraReddit()
        with self.assertRaises(ValueError) as cm1:
            client.call("user_comments", {"username": "spez"}, dry_run=True)
        self.assertIn("32.40", str(cm1.exception))
        with self.assertRaises(ValueError) as cm2:
            client.call("painpoint", {"keyword": "crm"}, dry_run=True)
        self.assertIn("72.00", str(cm2.exception))

    def test_allows_high_cost_when_explicitly_opted_in(self):
        client = praw_adapter.EveryInfraReddit(max_cost_usd=0.10, allow_high_cost=True)
        r = client.call("user_comments", {"username": "spez"}, dry_run=True)
        self.assertEqual(r["request"]["action"], "user_comments")
        self.assertEqual(r["request"]["max_cost_usd"], 0.10)

    def test_live_call_requires_api_key(self):
        old = os.environ.pop("EVERYINFRA_API_KEY", None)
        try:
            with self.assertRaises(ValueError):
                praw_adapter.EveryInfraReddit(api_key="").profile("spez", dry_run=False)
        finally:
            if old is not None:
                os.environ["EVERYINFRA_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()
