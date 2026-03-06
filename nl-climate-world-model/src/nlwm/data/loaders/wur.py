"""WUR (Wageningen University & Research) data loader.

Loads agricultural and ecological data curated by WUR.
"""

from pathlib import Path

import pandas as pd


def load_wur_parquet(path: Path) -> pd.DataFrame:
    """
    Load WUR data from parquet.

    Parameters
    ----------
    path : Path
        Path to parquet file

    Returns
    -------
    pd.DataFrame
        WUR dataset
    """
    return pd.read_parquet(path)


def load_wur_csv(path: Path, **kwargs) -> pd.DataFrame:
    """
    Load WUR data from CSV.

    Parameters
    ----------
    path : Path
        Path to CSV file
    **kwargs
        Additional pandas read_csv arguments

    Returns
    -------
    pd.DataFrame
        WUR data
    """
    return pd.read_csv(path, **kwargs)


def load_crop_yield_data(path: Path) -> pd.DataFrame:
    """
    Load annual crop yield statistics.

    Expected columns: year, crop, yield_ton_ha, area_ha, region.

    Parameters
    ----------
    path : Path
        Path to crop-yield data

    Returns
    -------
    pd.DataFrame
        Crop yield data
    """
    return pd.read_parquet(path)


def compute_yield_anomaly(
    df: pd.DataFrame,
    baseline_start: int = 1991,
    baseline_end: int = 2020,
) -> pd.DataFrame:
    """
    Compute yield anomaly relative to a baseline period.

    Parameters
    ----------
    df : pd.DataFrame
        Crop yield data with ``year``, ``crop``, ``yield_ton_ha``
    baseline_start : int
        Start of baseline period
    baseline_end : int
        End of baseline period

    Returns
    -------
    pd.DataFrame
        DataFrame with ``yield_anomaly`` column (fraction)
    """
    baseline = (
        df[(df["year"] >= baseline_start) & (df["year"] <= baseline_end)]
        .groupby("crop")["yield_ton_ha"]
        .mean()
        .rename("baseline_yield")
    )
    merged = df.merge(baseline, on="crop")
    merged["yield_anomaly"] = (
        merged["yield_ton_ha"] - merged["baseline_yield"]
    ) / merged["baseline_yield"]
    return merged


def compute_nitrogen_surplus(
    input_df: pd.DataFrame,
    output_df: pd.DataFrame,
    merge_col: str = "farm_id",
) -> pd.DataFrame:
    """
    Compute nitrogen surplus per farm.

    Parameters
    ----------
    input_df : pd.DataFrame
        Nitrogen inputs (manure, fertiliser, deposition, fixation)
    output_df : pd.DataFrame
        Nitrogen outputs (crop removal, animal product)
    merge_col : str
        Column to merge on

    Returns
    -------
    pd.DataFrame
        Surplus in kg N/ha
    """
    merged = input_df.merge(output_df, on=merge_col, suffixes=("_in", "_out"))
    merged["n_surplus_kg_ha"] = merged["total_n_in"] - merged["total_n_out"]
    return merged


def load_livestock_census(path: Path) -> pd.DataFrame:
    """
    Load annual livestock census (Landbouwtelling) data.

    Parameters
    ----------
    path : Path
        Path to census data

    Returns
    -------
    pd.DataFrame
        Livestock counts per type and region
    """
    return pd.read_parquet(path)


def compute_livestock_emissions(
    df: pd.DataFrame,
    emission_factors: dict[str, float] | None = None,
) -> pd.DataFrame:
    """
    Estimate CH4 and N2O emissions from livestock census.

    Parameters
    ----------
    df : pd.DataFrame
        Livestock data with ``animal_type`` and ``count``
    emission_factors : dict | None
        kg CO2eq per animal per year. Defaults provided.

    Returns
    -------
    pd.DataFrame
        Emissions per type and total
    """
    if emission_factors is None:
        emission_factors = {
            "dairy_cow": 5_500,
            "beef_cattle": 2_800,
            "pig": 650,
            "poultry": 35,
            "sheep": 500,
        }
    df = df.copy()
    df["emission_kg_co2eq"] = df.apply(
        lambda r: r["count"] * emission_factors.get(r["animal_type"], 0),
        axis=1,
    )
    return df


def load_soil_organic_carbon(path: Path) -> pd.DataFrame:
    """
    Load soil organic carbon (SOC) data from WUR-BIS sampling.

    Parameters
    ----------
    path : Path
        Path to SOC dataset

    Returns
    -------
    pd.DataFrame
        SOC measurements (location, depth, soc_pct, year)
    """
    return pd.read_parquet(path)


def compute_peatland_emission_rate(
    groundwater_df: pd.DataFrame,
    peat_area_df: pd.DataFrame,
    merge_col: str = "zone",
    emission_per_cm: float = 0.5,
) -> pd.DataFrame:
    """
    Estimate peatland CO2 emissions as function of groundwater level.

    Parameters
    ----------
    groundwater_df : pd.DataFrame
        Mean summer groundwater per zone (``zone``, ``gw_summer_m``)
    peat_area_df : pd.DataFrame
        Peat area per zone (``zone``, ``peat_ha``)
    merge_col : str
        Column to merge on
    emission_per_cm : float
        Mt CO2 per cm average groundwater drop below -0.3 m NAP

    Returns
    -------
    pd.DataFrame
        Estimated CO2 emissions per zone
    """
    merged = groundwater_df.merge(peat_area_df, on=merge_col)
    merged["gw_drop_cm"] = (-0.3 - merged["gw_summer_m"]) * 100
    merged["co2_mt"] = merged["gw_drop_cm"].clip(lower=0) * emission_per_cm * merged["peat_ha"] / 1e6
    return merged
