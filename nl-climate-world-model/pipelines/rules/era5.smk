# ERA5 Data Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
INTERIM_DIR = Path(config.get("data", {}).get("interim", "data/interim"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_era5_year:
    """Fetch ERA5 data for a single year"""
    output:
        RAW_DIR / "era5/{year}/era5_nl_{year}.nc"
    params:
        year = lambda wildcards: wildcards.year,
        variables = ["2m_temperature", "total_precipitation", 
                     "10m_u_component_of_wind", "10m_v_component_of_wind"],
        bbox = [3.0, 50.5, 8.0, 54.0]  # NL bounding box
    log:
        "logs/era5/fetch_{year}.log"
    conda:
        "../envs/data.yaml"
    script:
        "../scripts/fetch_era5.py"


rule process_era5_to_zarr:
    """Convert ERA5 NetCDF files to Zarr store"""
    input:
        expand(RAW_DIR / "era5/{year}/era5_nl_{year}.nc", 
               year=range(1991, 2024))
    output:
        directory(INTERIM_DIR / "era5/nl_bbox.zarr")
    conda:
        "../envs/data.yaml"
    script:
        "../scripts/era5_to_zarr.py"


rule compute_era5_daily_indices:
    """Compute daily climate indices from ERA5"""
    input:
        INTERIM_DIR / "era5/nl_bbox.zarr"
    output:
        PROCESSED_DIR / "climate/era5_nl_daily_indices.parquet"
    params:
        indices = ["t_mean", "t_max", "t_min", "precip", 
                   "heatwave_day", "frost_day"]
    conda:
        "../envs/data.yaml"
    script:
        "../scripts/compute_climate_indices.py"


rule compute_era5_annual_indices:
    """Aggregate daily indices to annual"""
    input:
        PROCESSED_DIR / "climate/era5_nl_daily_indices.parquet"
    output:
        PROCESSED_DIR / "climate/era5_nl_annual_indices.parquet"
    script:
        "../scripts/aggregate_annual.py"
