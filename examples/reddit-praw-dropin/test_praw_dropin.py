#!/usr/bin/env python3
"""Offline unit tests for examples/reddit-praw-dropin/praw_dropin.py (network socket blocked)."""
from __future__ import annotations

import json, os, socket, sys, unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(__file__))
import praw_dropin as praw  # noqa: E402


class _FakeResp:
    def __init__(self, payload: dict):
        self._b = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False


class TestPrawDropin(unittest.TestCase):
    def setUp(self):
        self._orig_conn = socket.create_connection

        def _blocked(*_a, **_k):
            raise AssertionError("Real network access is forbidden during offline unit tests")

        socket.create_connection = _blocked

    def tearDown(self):
        socket.create_connection = self._orig_conn

    def test_subreddit_hot_new_top_search(self):
        seen = []

        def fake_urlopen(req, timeout=30):
            body = json.loads(req.data.decode("utf-8"))
            seen.append((req.full_url, body, req.headers.get("Authorization")))
            return _FakeResp({
                "data": [
                    {
                        "id": "abc123",
                        "url": "https://www.reddit.com/r/python/comments/abc123/demo/",
                        "title": "Demo Post",
                        "text": "Hello",
                        "author_username": "alice",
                        "community": "python",
                        "like_count": 42,
                        "comment_count": 7,
                        "posted_at": "2027-01-01T00:00:00Z",
                    }
                ]
            })

        # Legacy PRAW OAuth kwargs must be accepted and ignored cleanly
        reddit = praw.Reddit(client_id="old", client_secret="old", user_agent="old", api_key="ei_test_key")
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            hot = reddit.subreddit("r/python").hot(limit=5)
            new = reddit.subreddit("python").new(limit=5)
            top = reddit.subreddit("python").top(time_filter="week", limit=5)
            srch = reddit.subreddit("python").search("mcp", sort="new", time_filter="month", limit=5)

        self.assertEqual(hot[0].title, "Demo Post")
        self.assertEqual(hot[0].score, 42)
        self.assertEqual(hot[0].author, "alice")
        self.assertEqual(seen[0][1], {"platform": "reddit", "action": "subreddit_posts", "params": {"subreddit": "python", "sort": "popular"}, "max_cost_usd": 0.005})
        self.assertEqual(seen[1][1]["params"], {"subreddit": "python", "sort": "newest"})
        self.assertEqual(seen[2][1]["params"], {"subreddit": "python", "sort": "top", "date_range": "past_week"})
        self.assertEqual(seen[3][1], {"platform": "reddit", "action": "search", "params": {"keyword": "subreddit:python mcp", "sort": "newest", "date_range": "past_month"}, "max_cost_usd": 0.005})
        self.assertEqual(len(new) + len(top) + len(srch), 3)

    def test_submission_fetch_and_comments(self):
        seen = []

        def fake_urlopen(req, timeout=30):
            body = json.loads(req.data.decode("utf-8"))
            seen.append(body)
            if body["action"] == "post_detail":
                return _FakeResp({"data": {"id": "xyz9", "url": body["params"]["url"], "title": "Thread", "text": "Body", "author_username": "bob", "like_count": 99, "comment_count": 2}})
            return _FakeResp({"data": [{"id": "c1", "text": "Nice shim", "author_username": "carol", "like_count": 5, "url": "https://www.reddit.com/r/python/comments/xyz9/comment/c1/", "depth": 0}]})

        reddit = praw.Reddit(api_key="ei_test_key", max_cost_usd=0.01)
        with patch("urllib.request.urlopen", side_effect=fake_urlopen):
            sub = reddit.submission(id="xyz9").fetch()
            comments = sub.comments

        self.assertEqual(sub.title, "Thread")
        self.assertEqual(sub.score, 99)
        self.assertEqual(comments[0].body, "Nice shim")
        self.assertEqual(comments[0].author, "carol")
        self.assertEqual(seen[0], {"platform": "reddit", "action": "post_detail", "params": {"url": "https://www.reddit.com/comments/xyz9/"}, "max_cost_usd": 0.01})
        self.assertEqual(seen[1], {"platform": "reddit", "action": "comments", "params": {"url": "https://www.reddit.com/comments/xyz9/"}, "max_cost_usd": 0.01})

    def test_dry_run_and_read_only_guards(self):
        reddit = praw.Reddit(dry_run=True)
        self.assertEqual(reddit.subreddit("python").hot(limit=5), [])
        with self.assertRaises(NotImplementedError):
            reddit.subreddit("python").submit("hi")
        with self.assertRaises(NotImplementedError):
            reddit.submission(id="xyz9").reply("hi")
        with self.assertRaises(NotImplementedError):
            praw.Comment({"id": "c1"}).upvote()


if __name__ == "__main__":
    unittest.main(verbosity=2)
