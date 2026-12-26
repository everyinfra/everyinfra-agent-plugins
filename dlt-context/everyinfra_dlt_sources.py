"""EveryInfra dlt (data load tool) REST sources for AI-assisted data pipelines.

Covers 6 high-demand e-commerce & local-commerce platforms plus a generic social source
for all 176 platforms (1,820 structured APIs, 11 categories) and 17 AI search tools
under one Bearer API key (`POST https://api.everyinfra.com/api/v1/social`).

Supported specialized source factories:
  - wildberries_source  (4 sync endpoints: product_detail, seller_info, reviews, questions)
  - coupang_source      (5 sync endpoints: product_detail, search, best_sellers, category_products, ranking)
  - tiktok_shop_source  (9 sync endpoints on platform="tiktok": shop_search, shop_product_detail, ...)
  - xiaohongshu_source  (23 sync endpoints: search, comments, comments_batch, product_search, ...)
  - amazon_source       (20 sync endpoints: search, profile, reviews, bestsellers, deals, ...)
  - keeta_source        (1 sync endpoint: restaurants across Hong Kong + 5 GCC markets ONLY: hk, sa, ae, qa, kw, bh)

Docs: https://everyinfra.com/en/docs?ref=d1-dlthub-ctx-b1
Auth onboarding: https://everyinfra.com/auth.md
Compact live catalog (no key): https://api.everyinfra.com/api/v1/social/catalog?compact=1
"""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, Callable, Dict, Iterable, Iterator, List, Optional, Sequence

import httpx

try:
    import dlt
except ImportError:  # pragma: no cover - allows static schema inspection without dlt installed
    dlt = None  # type: ignore[assignment]

BASE_URL = "https://api.everyinfra.com"
SOCIAL_ENDPOINT = "/api/v1/social"
AUTH_GUIDE_URL = "https://everyinfra.com/auth.md"
COMPACT_CATALOG_URL = "https://api.everyinfra.com/api/v1/social/catalog?compact=1"

# Keeta live coverage verified from https://api.everyinfra.com/openapi/keeta.json
# Hong Kong + 5 Gulf Cooperation Council (GCC) countries only.
KEETA_ALLOWED_REGIONS = frozenset({"hk", "sa", "ae", "qa", "kw", "bh"})

PLATFORM_CATALOG_SUMMARY: Dict[str, Dict[str, Any]] = {
    "wildberries": {
        "api_platform": "wildberries",
        "capabilities": {
            "product_detail": {"price_usd_per_1k": 0.83, "required": ["product_id"], "optional": []},
            "seller_info": {"price_usd_per_1k": 1.83, "required": ["seller_id"], "optional": []},
            "reviews": {"price_usd_per_1k": 4.83, "required": ["product_id"], "optional": ["page_token", "rating", "sort"]},
            "questions": {"price_usd_per_1k": 4.83, "required": ["product_id"], "optional": ["page_token"]},
        },
    },
    "coupang": {
        "api_platform": "coupang",
        "capabilities": {
            "product_detail": {"price_usd_per_1k": 2.44, "required": ["product_id"], "optional": ["item_id"]},
            "search": {"price_usd_per_1k": 25.00, "required": ["keyword"], "optional": ["max_price", "min_price", "page_token", "sort"]},
            "best_sellers": {"price_usd_per_1k": 28.40, "required": [], "optional": ["category", "limit"]},
            "category_products": {"price_usd_per_1k": 29.76, "required": ["category_id"], "optional": ["page_token"]},
            "ranking": {"price_usd_per_1k": 29.76, "required": [], "optional": ["list_type", "page_token"]},
        },
    },
    "tiktok_shop": {
        "api_platform": "tiktok",
        "capabilities": {
            "shop_search": {"price_usd_per_1k": 0.56, "required": ["keyword"], "optional": ["country", "page"]},
            "shop_creator": {"price_usd_per_1k": 0.56, "required": ["username"], "optional": ["country"]},
            "shop_hot_products": {"price_usd_per_1k": 0.81, "required": [], "optional": ["country"]},
            "shop_category_products": {"price_usd_per_1k": 0.81, "required": ["category_id"], "optional": ["country", "page_token"]},
            "shop_products": {"price_usd_per_1k": 0.81, "required": ["shop_id"], "optional": ["country", "page_token"]},
            "shop_product_reviews": {"price_usd_per_1k": 0.76, "required": ["product_id"], "optional": ["country", "page_token", "rating", "sort"]},
            "shop_product_detail": {"price_usd_per_1k": 0.79, "required": ["product_id"], "optional": ["country"]},
            "shop_categories": {"price_usd_per_1k": 0.56, "required": [], "optional": ["limit"]},
            "shop_resolve_store": {"price_usd_per_1k": 0.56, "required": ["url"], "optional": []},
        },
    },
    "xiaohongshu": {
        "api_platform": "xiaohongshu",
        "capabilities": {
            "search": {"price_usd_per_1k": 5.56, "required": ["keyword"], "optional": ["content_type", "date_range", "page_token", "sort"]},
            "note": {"price_usd_per_1k": 5.56, "required": ["url"], "optional": []},
            "comments": {"price_usd_per_1k": 5.56, "required": ["url"], "optional": ["page_token", "sort"]},
            "comments_batch": {"price_usd_per_1k": 5.56, "required": ["urls"], "optional": ["sort"]},
            "product_search": {"price_usd_per_1k": 5.56, "required": ["keyword"], "optional": ["page_token"]},
            "product_detail": {"price_usd_per_1k": 5.56, "required": ["product_id"], "optional": []},
            "reviews": {"price_usd_per_1k": 5.56, "required": ["product_id"], "optional": ["page_token", "sort"]},
            "pgy_content_square": {"price_usd_per_1k": 16.00, "required": ["keyword"], "optional": ["page_token"]},
            "transcript": {"price_usd_per_1k": 16.67, "required": ["url"], "optional": ["extract", "preset"]},
        },
    },
    "amazon": {
        "api_platform": "amazon",
        "capabilities": {
            "search": {"price_usd_per_1k": 2.24, "required": ["keyword"], "optional": ["domain", "fast", "lang", "page_token"]},
            "profile": {"price_usd_per_1k": 1.39, "required": ["url"], "optional": ["lang"]},
            "reviews": {"price_usd_per_1k": 1.39, "required": ["url"], "optional": ["domain", "page_token"]},
            "bestsellers": {"price_usd_per_1k": 1.39, "required": ["keyword"], "optional": ["lang", "page_token"]},
            "deals": {"price_usd_per_1k": 0.60, "required": [], "optional": ["category_id", "domain"]},
            "product_offers": {"price_usd_per_1k": 5.60, "required": ["url"], "optional": ["limit"]},
            "product_stock": {"price_usd_per_1k": 5.60, "required": ["url"], "optional": ["domain"]},
            "seller_products": {"price_usd_per_1k": 8.96, "required": ["seller_id"], "optional": ["page_token"]},
        },
    },
    "keeta": {
        "api_platform": "keeta",
        "capabilities": {
            "restaurants": {
                "price_usd_per_1k": 30.00,
                "required": [],
                "optional": ["language", "lat", "lng", "page_token", "region"],
                "allowed_regions": sorted(KEETA_ALLOWED_REGIONS),
            },
        },
    },
}


class EveryInfraAuthError(ValueError):
    """Raised when EVERYINFRA_API_KEY is missing."""


class EveryInfraClient:
    """Minimal resilient client for EveryInfra REST endpoints with Idempotency-Key and async polling."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = BASE_URL,
        timeout: float = 60.0,
        max_retries: int = 3,
        poll_interval: float = 1.5,
        max_poll_attempts: int = 40,
        transport: Optional[httpx.BaseTransport] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        resolved = (api_key or os.environ.get("EVERYINFRA_API_KEY") or "").strip()
        if not resolved:
            raise EveryInfraAuthError(
                "Missing EVERYINFRA_API_KEY. Set [sources.everyinfra] api_key in .dlt/secrets.toml "
                "or export EVERYINFRA_API_KEY. "
                f"Agent onboarding: {AUTH_GUIDE_URL} | Free compact catalog: {COMPACT_CATALOG_URL}"
            )
        self.api_key = resolved
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries
        self.poll_interval = poll_interval
        self.max_poll_attempts = max_poll_attempts
        self.transport = transport
        self.sleep_fn = sleep_fn

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout,
            transport=self.transport,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "User-Agent": "everyinfra-dlt-context/0.1.0",
            },
        )

    def call_social(self, platform: str, action: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        payload = {"platform": platform, "action": action, "params": params or {}}
        idem_key = f"dlt-{uuid.uuid4()}"
        with self._client() as client:
            response: Optional[httpx.Response] = None
            for attempt in range(self.max_retries):
                response = client.post(
                    SOCIAL_ENDPOINT,
                    json=payload,
                    headers={"Idempotency-Key": idem_key},
                )
                if response.status_code in (429, 502, 503, 504) and attempt < self.max_retries - 1:
                    self.sleep_fn(0.5 * (2**attempt))
                    continue
                break

            assert response is not None
            if response.status_code == 202:
                accepted = response.json()
                job_id = accepted.get("job_id") or accepted.get("id")
                if not job_id:
                    return accepted
                return self._poll_job(client, str(job_id))

            response.raise_for_status()
            return response.json()

    def _poll_job(self, client: httpx.Client, job_id: str) -> Dict[str, Any]:
        for _ in range(self.max_poll_attempts):
            res = client.get(f"/api/v1/jobs/{job_id}")
            res.raise_for_status()
            body = res.json()
            status = str(body.get("status", "")).lower()
            if status in ("completed", "succeeded", "done"):
                return body
            if status in ("failed", "error", "cancelled"):
                raise RuntimeError(f"EveryInfra async job {job_id} ended with status={status}: {body}")
            self.sleep_fn(self.poll_interval)
        raise TimeoutError(f"EveryInfra async job {job_id} timed out after {self.max_poll_attempts} polls")

    def paginate_social(
        self,
        platform: str,
        action: str,
        params: Optional[Dict[str, Any]] = None,
        max_pages: int = 3,
    ) -> Iterator[Dict[str, Any]]:
        base_params = dict(params or {})
        token: Optional[str] = base_params.pop("page_token", None)
        for _ in range(max(1, max_pages)):
            call_params = dict(base_params)
            if token:
                call_params["page_token"] = token
            body = self.call_social(platform=platform, action=action, params=call_params)
            for row in extract_rows(body):
                yield row
            next_token = body.get("next_page_token") or (
                body.get("data", {}).get("next_page_token") if isinstance(body.get("data"), dict) else None
            )
            if not next_token:
                break
            token = str(next_token)


def extract_rows(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Normalize EveryInfra social responses into flat record dicts for dlt."""
    for key in ("results", "items", "data"):
        val = payload.get(key)
        if isinstance(val, list):
            return [r if isinstance(r, dict) else {"value": r} for r in val]
        if isinstance(val, dict):
            for nested in ("items", "results", "list", "restaurants", "products", "reviews"):
                nval = val.get(nested)
                if isinstance(nval, list):
                    return [r if isinstance(r, dict) else {"value": r} for r in nval]
            return [val]
    return [payload]


def _make_resource(name: str, fn: Callable[[], Iterable[Dict[str, Any]]], write_disposition: str = "append") -> Any:
    if dlt is None:
        return fn
    return dlt.resource(fn, name=name, write_disposition=write_disposition)


def _wrap_source(name: str, resources: List[Any]) -> Any:
    if dlt is None:
        return resources

    @dlt.source(name=name)
    def _source() -> List[Any]:
        return resources

    return _source()


def wildberries_source(
    product_ids: Sequence[str],
    seller_ids: Sequence[str] = (),
    include_reviews: bool = True,
    include_questions: bool = False,
    max_pages: int = 2,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for Wildberries public data (product_detail, seller_info, reviews, questions)."""
    cli = client or EveryInfraClient(api_key=api_key)
    resources: List[Any] = []

    def _products() -> Iterator[Dict[str, Any]]:
        for pid in product_ids:
            for row in extract_rows(cli.call_social("wildberries", "product_detail", {"product_id": str(pid)})):
                yield {"_product_id": str(pid), **row}

    resources.append(_make_resource("wildberries_products", _products))

    if include_reviews:
        def _reviews() -> Iterator[Dict[str, Any]]:
            for pid in product_ids:
                for row in cli.paginate_social("wildberries", "reviews", {"product_id": str(pid), "sort": "newest"}, max_pages=max_pages):
                    yield {"_product_id": str(pid), **row}

        resources.append(_make_resource("wildberries_reviews", _reviews))

    if include_questions:
        def _questions() -> Iterator[Dict[str, Any]]:
            for pid in product_ids:
                for row in cli.paginate_social("wildberries", "questions", {"product_id": str(pid)}, max_pages=max_pages):
                    yield {"_product_id": str(pid), **row}

        resources.append(_make_resource("wildberries_questions", _questions))

    if seller_ids:
        def _sellers() -> Iterator[Dict[str, Any]]:
            for sid in seller_ids:
                for row in extract_rows(cli.call_social("wildberries", "seller_info", {"seller_id": str(sid)})):
                    yield {"_seller_id": str(sid), **row}

        resources.append(_make_resource("wildberries_sellers", _sellers))

    return _wrap_source("everyinfra_wildberries", resources)


def coupang_source(
    keywords: Sequence[str] = (),
    product_ids: Sequence[str] = (),
    include_best_sellers: bool = False,
    category: Optional[str] = None,
    max_pages: int = 1,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for Coupang KR + TW e-commerce (product_detail, search, best_sellers, ranking)."""
    cli = client or EveryInfraClient(api_key=api_key)
    resources: List[Any] = []

    if product_ids:
        def _details() -> Iterator[Dict[str, Any]]:
            for pid in product_ids:
                for row in extract_rows(cli.call_social("coupang", "product_detail", {"product_id": str(pid)})):
                    yield {"_product_id": str(pid), **row}

        resources.append(_make_resource("coupang_products", _details))

    if keywords:
        def _search() -> Iterator[Dict[str, Any]]:
            for kw in keywords:
                for row in cli.paginate_social("coupang", "search", {"keyword": kw, "sort": "bestAsc"}, max_pages=max_pages):
                    yield {"_keyword": kw, **row}

        resources.append(_make_resource("coupang_search", _search))

    if include_best_sellers:
        def _best_sellers() -> Iterator[Dict[str, Any]]:
            params: Dict[str, Any] = {"limit": 20}
            if category:
                params["category"] = category
            for row in extract_rows(cli.call_social("coupang", "best_sellers", params)):
                yield row

        resources.append(_make_resource("coupang_best_sellers", _best_sellers))

    return _wrap_source("everyinfra_coupang", resources)


def tiktok_shop_source(
    keywords: Sequence[str] = (),
    product_ids: Sequence[str] = (),
    country: str = "US",
    include_hot_products: bool = False,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for TikTok Shop via platform='tiktok' (shop_search, shop_product_detail, shop_hot_products)."""
    cli = client or EveryInfraClient(api_key=api_key)
    resources: List[Any] = []

    if keywords:
        def _search() -> Iterator[Dict[str, Any]]:
            for kw in keywords:
                for row in extract_rows(cli.call_social("tiktok", "shop_search", {"keyword": kw, "country": country})):
                    yield {"_keyword": kw, "_country": country, **row}

        resources.append(_make_resource("tiktok_shop_search", _search))

    if product_ids:
        def _details() -> Iterator[Dict[str, Any]]:
            for pid in product_ids:
                for row in extract_rows(cli.call_social("tiktok", "shop_product_detail", {"product_id": str(pid), "country": country})):
                    yield {"_product_id": str(pid), "_country": country, **row}

        resources.append(_make_resource("tiktok_shop_products", _details))

    if include_hot_products:
        def _hot() -> Iterator[Dict[str, Any]]:
            for row in extract_rows(cli.call_social("tiktok", "shop_hot_products", {"country": country})):
                yield {"_country": country, **row}

        resources.append(_make_resource("tiktok_shop_hot_products", _hot))

    return _wrap_source("everyinfra_tiktok_shop", resources)


def xiaohongshu_source(
    keywords: Sequence[str] = (),
    note_urls: Sequence[str] = (),
    product_keywords: Sequence[str] = (),
    max_pages: int = 1,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for Xiaohongshu / RedNote (search, comments_batch, product_search)."""
    cli = client or EveryInfraClient(api_key=api_key)
    resources: List[Any] = []

    if keywords:
        def _notes() -> Iterator[Dict[str, Any]]:
            for kw in keywords:
                for row in cli.paginate_social("xiaohongshu", "search", {"keyword": kw, "sort": "general"}, max_pages=max_pages):
                    yield {"_keyword": kw, **row}

        resources.append(_make_resource("xiaohongshu_notes", _notes))

    if note_urls:
        def _comments() -> Iterator[Dict[str, Any]]:
            for row in extract_rows(cli.call_social("xiaohongshu", "comments_batch", {"urls": list(note_urls)})):
                yield row

        resources.append(_make_resource("xiaohongshu_comments", _comments))

    if product_keywords:
        def _products() -> Iterator[Dict[str, Any]]:
            for kw in product_keywords:
                for row in cli.paginate_social("xiaohongshu", "product_search", {"keyword": kw}, max_pages=max_pages):
                    yield {"_keyword": kw, **row}

        resources.append(_make_resource("xiaohongshu_products", _products))

    return _wrap_source("everyinfra_xiaohongshu", resources)


def amazon_source(
    keywords: Sequence[str] = (),
    product_urls: Sequence[str] = (),
    domain: str = "amazon.com",
    include_reviews: bool = False,
    max_pages: int = 1,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for Amazon public e-commerce data (search, profile, reviews)."""
    cli = client or EveryInfraClient(api_key=api_key)
    resources: List[Any] = []

    if keywords:
        def _search() -> Iterator[Dict[str, Any]]:
            for kw in keywords:
                for row in cli.paginate_social("amazon", "search", {"keyword": kw, "domain": domain}, max_pages=max_pages):
                    yield {"_keyword": kw, "_domain": domain, **row}

        resources.append(_make_resource("amazon_search", _search))

    if product_urls:
        def _profiles() -> Iterator[Dict[str, Any]]:
            for url in product_urls:
                for row in extract_rows(cli.call_social("amazon", "profile", {"url": url})):
                    yield {"_url": url, **row}

        resources.append(_make_resource("amazon_products", _profiles))

        if include_reviews:
            def _reviews() -> Iterator[Dict[str, Any]]:
                for url in product_urls:
                    for row in cli.paginate_social("amazon", "reviews", {"url": url, "domain": domain}, max_pages=max_pages):
                        yield {"_url": url, **row}

            resources.append(_make_resource("amazon_reviews", _reviews))

    return _wrap_source("everyinfra_amazon", resources)


def keeta_source(
    region: str = "hk",
    language: Optional[str] = None,
    lat: Optional[float] = None,
    lng: Optional[float] = None,
    max_pages: int = 2,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """dlt source for Keeta delivery restaurants in Hong Kong + 5 GCC markets ONLY (hk, sa, ae, qa, kw, bh)."""
    norm_region = region.strip().lower()
    if norm_region not in KEETA_ALLOWED_REGIONS:
        raise ValueError(
            f"Unsupported Keeta region {region!r}. Allowed regions are Hong Kong + 5 GCC markets only: "
            f"{sorted(KEETA_ALLOWED_REGIONS)}."
        )
    if (lat is None) != (lng is None):
        raise ValueError("Provide both lat and lng together, or omit both to use the region's main city center.")

    cli = client or EveryInfraClient(api_key=api_key)
    params: Dict[str, Any] = {"region": norm_region}
    if language:
        params["language"] = language
    if lat is not None and lng is not None:
        params["lat"] = lat
        params["lng"] = lng

    def _restaurants() -> Iterator[Dict[str, Any]]:
        for row in cli.paginate_social("keeta", "restaurants", params, max_pages=max_pages):
            yield {"_region": norm_region, **row}

    return _wrap_source("everyinfra_keeta", [_make_resource("keeta_restaurants", _restaurants)])


def everyinfra_social_source(
    platform: str,
    action: str,
    params: Optional[Dict[str, Any]] = None,
    resource_name: Optional[str] = None,
    max_pages: int = 1,
    api_key: Optional[str] = None,
    client: Optional[EveryInfraClient] = None,
) -> Any:
    """Generic dlt source for any of the 176 EveryInfra platforms (1,820 structured APIs)."""
    cli = client or EveryInfraClient(api_key=api_key)
    rname = resource_name or f"{platform}_{action}"

    def _rows() -> Iterator[Dict[str, Any]]:
        for row in cli.paginate_social(platform, action, params or {}, max_pages=max_pages):
            yield row

    return _wrap_source(f"everyinfra_{platform}", [_make_resource(rname, _rows)])
