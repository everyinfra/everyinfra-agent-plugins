"""Load TikTok Shop search results, product details, and hot products into DuckDB."""
import dlt
from everyinfra_dlt_sources import tiktok_shop_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_tiktok_shop_pipeline",
        destination="duckdb",
        dataset_name="tiktok_shop_public",
    )
    info = pipeline.run(
        tiktok_shop_source(
            keywords=["vitamin c serum"],
            country="US",
            include_hot_products=True,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
