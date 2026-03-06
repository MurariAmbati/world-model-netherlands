# BRO Groundwater Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_bro_wells:
    """Fetch groundwater well locations and metadata from BRO"""
    output:
        RAW_DIR / "bro/gld_wells_metadata.json"
    params:
        api_url = "https://publiek.broservices.nl/gm/gld/v1"
    script:
        "../scripts/fetch_bro_wells.py"


rule fetch_bro_timeseries:
    """Fetch groundwater level time series from BRO"""
    input:
        wells = RAW_DIR / "bro/gld_wells_metadata.json"
    output:
        RAW_DIR / "bro/gld_timeseries.parquet"
    params:
        api_url = "https://publiek.broservices.nl/gm/gld/v1",
        start_date = "1990-01-01",
        end_date = "2024-12-31"
    script:
        "../scripts/fetch_bro_timeseries.py"


rule interpolate_groundwater_grid:
    """Interpolate groundwater levels to 1km grid"""
    input:
        wells = RAW_DIR / "bro/gld_wells_metadata.json",
        timeseries = RAW_DIR / "bro/gld_timeseries.parquet",
        mask = PROCESSED_DIR / "grids/nl_mask_1km.zarr"
    output:
        PROCESSED_DIR / "water/bro_groundwater_grid.parquet"
    params:
        method = "kriging",
        frequency = "monthly"
    script:
        "../scripts/interpolate_groundwater.py"
