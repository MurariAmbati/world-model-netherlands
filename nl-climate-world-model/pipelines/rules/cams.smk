# CAMS Air Quality Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_cams_year:
    """Fetch CAMS European AQ data for a year"""
    output:
        RAW_DIR / "cams/{year}/cams_eu_aq_{year}.nc"
    params:
        year = lambda wildcards: wildcards.year,
        variables = ["particulate_matter_2.5um", "particulate_matter_10um",
                     "nitrogen_dioxide", "ozone"],
        bbox = [3.0, 50.5, 8.0, 54.0]
    log:
        "logs/cams/fetch_{year}.log"
    conda:
        "../envs/data.yaml"
    script:
        "../scripts/fetch_cams.py"


rule process_cams_daily:
    """Process CAMS to daily NL averages"""
    input:
        expand(RAW_DIR / "cams/{year}/cams_eu_aq_{year}.nc",
               year=range(2013, 2024))
    output:
        PROCESSED_DIR / "air_quality/cams_nl_daily.parquet"
    script:
        "../scripts/process_cams.py"
