"""Load Keeta delivery restaurants (Hong Kong + 5 GCC markets only: hk, sa, ae, qa, kw, bh) into DuckDB."""
import dlt
from everyinfra_dlt_sources import keeta_source


def run() -> None:
    pipeline = dlt.pipeline(
        pipeline_name="everyinfra_keeta_pipeline",
        destination="duckdb",
        dataset_name="keeta_hk_gcc",
    )
    info = pipeline.run(
        keeta_source(
            region="hk",
            language="en",
            max_pages=2,
        )
    )
    print(info)


if __name__ == "__main__":
    run()
