"""Load Xiaohongshu (RedNote) notes, batch comments, and product search into DuckDB."""
import dlt
from everyinfra_dlt_sources import xiaohongshu_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_xiaohongshu_pipeline",
        destination="duckdb",
        dataset_name="xiaohongshu_public",
    )
    info = pipeline.run(
        xiaohongshu_source(
            keywords=["露营装备"],
            product_keywords=["户外电源"],
            max_pages=1,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
