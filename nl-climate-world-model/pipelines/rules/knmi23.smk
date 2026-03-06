# KNMI'23 Climate Scenarios Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_knmi23_tables:
    """Download KNMI'23 scenario tables"""
    output:
        RAW_DIR / "knmi23/KNMI23_scenario_tables.xlsx"
    params:
        url = "https://www.knmi.nl/klimaatscenarios/data/KNMI23_tables.xlsx"
    shell:
        """
        curl -L -o {output} {params.url} || \
        echo "Manual download required from knmi.nl"
        touch {output}
        """


rule process_knmi23_multipliers:
    """Process KNMI'23 tables into multiplier format"""
    input:
        RAW_DIR / "knmi23/KNMI23_scenario_tables.xlsx"
    output:
        PROCESSED_DIR / "climate/knmi23_multipliers.parquet"
    conda:
        "../envs/data.yaml"
    script:
        "../scripts/fetch_knmi.py"


rule build_knmi23_trajectories:
    """Build year-by-year trajectories from KNMI'23 target years"""
    input:
        PROCESSED_DIR / "climate/knmi23_multipliers.parquet"
    output:
        PROCESSED_DIR / "climate/knmi23_trajectories.parquet"
    params:
        interpolation = "linear",
        start_year = 2020,
        end_year = 2100
    script:
        "../scripts/interpolate_scenarios.py"
