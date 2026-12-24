"""Load Coupang KR + TW product details, keyword search, and best sellers into DuckDB."""
import dlt
from everyinfra_dlt_sources import coupang_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_coupang_pipeline",
        destination="duckdb",
        dataset_name="coupang_public",
    )
    info = pipeline.run(
        coupang_source(
            product_ids=["7335597976"],
            keywords=["무선 이어폰"],
            include_best_sellers=True,
            max_pages=1,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
