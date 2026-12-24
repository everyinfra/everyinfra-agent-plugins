"""Load Amazon search results, product profiles, and buyer reviews into DuckDB."""
import dlt
from everyinfra_dlt_sources import amazon_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_amazon_pipeline",
        destination="duckdb",
        dataset_name="amazon_public",
    )
    info = pipeline.run(
        amazon_source(
            keywords=["wireless earbuds"],
            domain="amazon.com",
            max_pages=1,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
