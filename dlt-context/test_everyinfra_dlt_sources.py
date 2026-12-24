"""100% offline mocked tests for everyinfra_dlt_sources.py (zero external network calls)."""

from __future__ import annotations

import json
import socket
import sys
from pathlib import Path
from typing import Any, Dict, List

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import everyinfra_dlt_sources as mod


@pytest.fixture(autouse=True)
def block_all_sockets(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hard-block real TCP sockets to guarantee zero external network calls."""
    def _blocked(*args: Any, **kwargs: Any) -> None:
        raise RuntimeError("NETWORK_BLOCKED_IN_OFFLINE_TEST")

    monkeypatch.setattr(socket.socket, "connect", _blocked)


def _mock_client(handler):
    return mod.EveryInfraClient(
        api_key="demo-key-offline-mock",
        transport=httpx.MockTransport(handler),
        sleep_fn=lambda _: None,
    )


def test_missing_api_key_surfaces_auth_and_catalog_flywheel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EVERYINFRA_API_KEY", raising=False)
    with pytest.raises(mod.EveryInfraAuthError) as exc:
        mod.EveryInfraClient(api_key="")
    msg = str(exc.value)
    assert "https://everyinfra.com/auth.md" in msg
    assert "https://api.everyinfra.com/api/v1/social/catalog?compact=1" in msg


def test_retry_503_reuses_idempotency_key_and_polls_202_job() -> None:
    seen_idem: List[str] = []
    calls = {"social": 0, "job": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/social":
            calls["social"] += 1
            seen_idem.append(request.headers["Idempotency-Key"])
            if calls["social"] == 1:
                return httpx.Response(503, json={"error": "temporary"})
            return httpx.Response(202, json={"job_id": "job-42", "status": "pending"})
        if request.url.path == "/api/v1/jobs/job-42":
            calls["job"] += 1
            if calls["job"] == 1:
                return httpx.Response(200, json={"job_id": "job-42", "status": "running"})
            return httpx.Response(200, json={"job_id": "job-42", "status": "completed", "results": [{"id": "ok-1"}]})
        raise AssertionError(f"Unexpected path {request.url.path}")

    cli = _mock_client(handler)
    res = cli.call_social("wildberries", "product_detail", {"product_id": "219572928"})
    assert len(seen_idem) == 2 and seen_idem[0] == seen_idem[1]
    assert res["results"] == [{"id": "ok-1"}]


def test_keeta_region_guard_allows_hk_gcc_and_rejects_unsupported() -> None:
    assert mod.KEETA_ALLOWED_REGIONS == frozenset({"hk", "sa", "ae", "qa", "kw", "bh"})
    cli = _mock_client(lambda req: httpx.Response(200, json={"results": []}))
    with pytest.raises(ValueError, match="Allowed regions"):
        mod.keeta_source(region="br", client=cli)
    with pytest.raises(ValueError, match="both lat and lng"):
        mod.keeta_source(region="hk", lat=22.3, client=cli)


def test_all_six_platform_sources_and_pagination_offline() -> None:
    recorded: List[Dict[str, Any]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode())
        recorded.append(body)
        p, a, params = body["platform"], body["action"], body["params"]
        if p == "keeta" and a == "restaurants":
            if "page_token" not in params:
                return httpx.Response(200, json={"results": [{"shop_id": "k1", "name": "Cafe HK"}], "next_page_token": "tok2"})
            return httpx.Response(200, json={"results": [{"shop_id": "k2", "name": "Bistro HK"}]})
        return httpx.Response(200, json={"results": [{"platform": p, "action": a, "ok": True}]})

    cli = _mock_client(handler)

    sources = [
        mod.wildberries_source(product_ids=["219572928"], seller_ids=["139652"], include_reviews=True, include_questions=True, max_pages=1, client=cli),
        mod.coupang_source(product_ids=["7335597976"], keywords=["이어폰"], include_best_sellers=True, max_pages=1, client=cli),
        mod.tiktok_shop_source(keywords=["serum"], product_ids=["1729384"], country="US", include_hot_products=True, client=cli),
        mod.xiaohongshu_source(keywords=["露营"], note_urls=["https://www.xiaohongshu.com/explore/abc"], product_keywords=["帐篷"], max_pages=1, client=cli),
        mod.amazon_source(keywords=["earbuds"], product_urls=["https://www.amazon.com/dp/B09XS7JWHH"], include_reviews=True, max_pages=1, client=cli),
        mod.keeta_source(region="hk", language="en", max_pages=2, client=cli),
    ]

    total_rows = 0
    for src in sources:
        for res in src.resources.values():
            rows = list(res)
            assert len(rows) >= 1
            total_rows += len(rows)

    assert total_rows >= 15
    pairs = {(r["platform"], r["action"]) for r in recorded}
    assert ("wildberries", "product_detail") in pairs
    assert ("wildberries", "reviews") in pairs
    assert ("wildberries", "questions") in pairs
    assert ("wildberries", "seller_info") in pairs
    assert ("coupang", "product_detail") in pairs
    assert ("coupang", "search") in pairs
    assert ("coupang", "best_sellers") in pairs
    assert ("tiktok", "shop_search") in pairs
    assert ("tiktok", "shop_product_detail") in pairs
    assert ("tiktok", "shop_hot_products") in pairs
    assert ("xiaohongshu", "search") in pairs
    assert ("xiaohongshu", "comments_batch") in pairs
    assert ("xiaohongshu", "product_search") in pairs
    assert ("amazon", "search") in pairs
    assert ("amazon", "profile") in pairs
    assert ("amazon", "reviews") in pairs
    assert ("keeta", "restaurants") in pairs
    keeta_calls = [r for r in recorded if r["platform"] == "keeta"]
    assert len(keeta_calls) == 2 and keeta_calls[1]["params"]["page_token"] == "tok2"


def test_real_dlt_duckdb_pipeline_load_offline(tmp_path: Path) -> None:
    import dlt

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode())
        return httpx.Response(200, json={"results": [{"sku": body["params"].get("product_id", "s1"), "price_usd": 19.9}]})

    cli = _mock_client(handler)
    db_file = tmp_path / "wb_offline.duckdb"
    pipeline = dlt.pipeline(
        pipeline_name="wb_offline_test",
        destination=dlt.destinations.duckdb(credentials=str(db_file)),
        dataset_name="wb_ds",
        pipelines_dir=str(tmp_path / ".dlt_pipes"),
    )
    info = pipeline.run(mod.wildberries_source(product_ids=["219572928"], include_reviews=False, client=cli))
    assert not info.has_failed_jobs
    assert db_file.exists()
