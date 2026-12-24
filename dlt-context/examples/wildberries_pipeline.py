"""Load Wildberries product details, reviews, and seller info into DuckDB via EveryInfra."""
import dlt
from everyinfra_dlt_sources import wildberries_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_wildberries_pipeline",
        destination="duckdb",
        dataset_name="wildberries_public",
    )
    info = pipeline.run(
        wildberries_source(
            product_ids=["219572928"],
            seller_ids=["139652"],
            include_reviews=True,
            include_questions=True,
            max_pages=2,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
