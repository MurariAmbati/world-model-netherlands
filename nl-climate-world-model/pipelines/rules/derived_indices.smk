# Derived Indices Pipeline Rules

from pathlib import Path

PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule compute_heatwave_index:
    """Compute heatwave index from daily temperatures"""
    input:
        PROCESSED_DIR / "climate/era5_nl_daily_indices.parquet"
    output:
        PROCESSED_DIR / "climate/heatwave_index.parquet"
    params:
        definition = "knmi",  # or "wmo"
        threshold_warm = 25.0,
        threshold_hot = 30.0,
        min_days = 5,
        min_hot_days = 3
    script:
        "../scripts/compute_heatwave.py"


rule compute_drought_index:
    """Compute SPEI drought index"""
    input:
        climate = PROCESSED_DIR / "climate/era5_nl_daily_indices.parquet"
    output:
        PROCESSED_DIR / "climate/drought_index.parquet"
    params:
        index_type = "SPEI",
        window_months = 3,
        calibration_period = [1991, 2020]
    script:
        "../scripts/compute_drought.py"


rule compute_flood_probability:
    """Compute flood probability from water levels and protection standards"""
    input:
        water_levels = PROCESSED_DIR / "water/rws_water_levels.parquet",
        slr = PROCESSED_DIR / "climate/knmi23_trajectories.parquet",
        dike_rings = PROCESSED_DIR / "admin/dike_rings.gpkg"
    output:
        PROCESSED_DIR / "water/flood_probability.parquet"
    params:
        fragility_curve = "dutch_standard"
    script:
        "../scripts/compute_flood_prob.py"


rule combine_baseline_indicators:
    """Combine all baseline indicators into single table"""
    input:
        climate = PROCESSED_DIR / "climate/era5_nl_annual_indices.parquet",
        heatwave = PROCESSED_DIR / "climate/heatwave_index.parquet",
        drought = PROCESSED_DIR / "climate/drought_index.parquet",
        flood = PROCESSED_DIR / "water/flood_probability.parquet"
    output:
        PROCESSED_DIR / "indicators/baseline_indicators.parquet"
    script:
        "../scripts/combine_indicators.py"
