"""RIVM (Rijksinstituut voor Volksgezondheid en Milieu) data loader.

Loads Dutch health and environmental data from RIVM open-data sources.
"""

from pathlib import Path

import pandas as pd


def load_rivm_parquet(path: Path) -> pd.DataFrame:
    """
    Load RIVM data from parquet.

    Parameters
    ----------
    path : Path
        Path to parquet file

    Returns
    -------
    pd.DataFrame
        RIVM health / environment data
    """
    return pd.read_parquet(path)


def load_rivm_csv(path: Path, **kwargs) -> pd.DataFrame:
    """
    Load RIVM data from CSV.

    Parameters
    ----------
    path : Path
        Path to CSV file
    **kwargs
        Additional pandas read_csv arguments

    Returns
    -------
    pd.DataFrame
        RIVM data
    """
    return pd.read_csv(path, sep=";", **kwargs)


def load_air_quality_stations(path: Path) -> pd.DataFrame:
    """
    Load RIVM air-quality monitoring station data (LML network).

    Parameters
    ----------
    path : Path
        Path to station-level data file

    Returns
    -------
    pd.DataFrame
        Station measurements with columns: station_id, datetime, component,
        value, unit
    """
    return pd.read_parquet(path)


def compute_heat_mortality(
    mortality_df: pd.DataFrame,
    temperature_df: pd.DataFrame,
    threshold_c: float = 25.0,
) -> pd.DataFrame:
    """
    Estimate heat-attributable excess mortality.

    Uses a simple threshold approach: days where daily mean temperature
    exceeds ``threshold_c`` accumulate excess deaths proportional to
    the exceedance.

    Parameters
    ----------
    mortality_df : pd.DataFrame
        Daily mortality counts (``date``, ``deaths``)
    temperature_df : pd.DataFrame
        Daily temperature (``date``, ``t_mean``)
    threshold_c : float
        Temperature threshold for heat excess

    Returns
    -------
    pd.DataFrame
        Annual excess deaths attributable to heat
    """
    merged = mortality_df.merge(temperature_df, on="date")
    merged["excess"] = merged["t_mean"].apply(
        lambda t: max(0, t - threshold_c) * 0.5  # ~0.5 deaths per degree-day
    )
    merged["year"] = pd.to_datetime(merged["date"]).dt.year
    return merged.groupby("year")["excess"].sum().reset_index(name="heat_excess_deaths")


def compute_cold_mortality(
    mortality_df: pd.DataFrame,
    temperature_df: pd.DataFrame,
    threshold_c: float = 5.0,
) -> pd.DataFrame:
    """
    Estimate cold-attributable excess mortality.

    Parameters
    ----------
    mortality_df : pd.DataFrame
        Daily mortality counts
    temperature_df : pd.DataFrame
        Daily temperature
    threshold_c : float
        Temperature threshold for cold excess

    Returns
    -------
    pd.DataFrame
        Annual excess deaths attributable to cold
    """
    merged = mortality_df.merge(temperature_df, on="date")
    merged["excess"] = merged["t_mean"].apply(
        lambda t: max(0, threshold_c - t) * 0.3
    )
    merged["year"] = pd.to_datetime(merged["date"]).dt.year
    return merged.groupby("year")["excess"].sum().reset_index(name="cold_excess_deaths")


def compute_pm25_exposure(
    df: pd.DataFrame,
    pm25_col: str = "pm25_ug_m3",
) -> pd.DataFrame:
    """
    Compute population-weighted PM2.5 exposure.

    Parameters
    ----------
    df : pd.DataFrame
        Station/gridded PM2.5 data with population weights
    pm25_col : str
        Column with PM2.5 concentrations

    Returns
    -------
    pd.DataFrame
        Annual population-weighted exposure
    """
    df = df.copy()
    df["year"] = pd.to_datetime(df["date"]).dt.year
    weighted = df.groupby("year").apply(
        lambda g: (g[pm25_col] * g["population_weight"]).sum() / g["population_weight"].sum(),
        include_groups=False,
    )
    return weighted.reset_index(name="pw_pm25")


def compute_vector_disease_risk(
    temperature_df: pd.DataFrame,
    min_active_temp: float = 10.0,
) -> pd.DataFrame:
    """
    Estimate tick/mosquito activity index from daily temperature.

    Parameters
    ----------
    temperature_df : pd.DataFrame
        Daily mean temperature (``date``, ``t_mean``)
    min_active_temp : float
        Minimum temperature for vector activity (degC)

    Returns
    -------
    pd.DataFrame
        Annual vector-activity-days index
    """
    df = temperature_df.copy()
    df["active"] = df["t_mean"] > min_active_temp
    df["year"] = pd.to_datetime(df["date"]).dt.year
    return df.groupby("year")["active"].sum().reset_index(name="vector_activity_days")


def compute_uhi_health_risk(
    uhi_df: pd.DataFrame,
    vulnerable_pop_df: pd.DataFrame,
    merge_col: str = "gemeente",
) -> pd.DataFrame:
    """
    Combine urban heat island data with vulnerable population share
    to compute a heat-health-risk index per municipality.

    Parameters
    ----------
    uhi_df : pd.DataFrame
        UHI intensity per gemeente
    vulnerable_pop_df : pd.DataFrame
        Population 65+ share per gemeente
    merge_col : str
        Column to merge on

    Returns
    -------
    pd.DataFrame
        Heat-health risk index per gemeente
    """
    merged = uhi_df.merge(vulnerable_pop_df, on=merge_col)
    merged["heat_health_risk"] = merged["uhi_intensity"] * merged["pop_65_plus_share"]
    return merged
