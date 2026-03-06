"""NDW (Nationale Databank Wegverkeersgegevens) data loader.

Loads Dutch traffic and mobility data from NDW.
"""

from pathlib import Path

import pandas as pd


def load_ndw_parquet(path: Path) -> pd.DataFrame:
    """
    Load NDW traffic data from parquet.

    Parameters
    ----------
    path : Path
        Path to parquet file

    Returns
    -------
    pd.DataFrame
        NDW traffic data
    """
    return pd.read_parquet(path)


def load_ndw_csv(path: Path, **kwargs) -> pd.DataFrame:
    """
    Load NDW traffic data from CSV.

    Parameters
    ----------
    path : Path
        Path to CSV file
    **kwargs
        Additional pandas read_csv arguments

    Returns
    -------
    pd.DataFrame
        NDW data
    """
    return pd.read_csv(path, sep=",", **kwargs)


def compute_daily_traffic_volume(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute daily traffic volumes from raw detector counts.

    Parameters
    ----------
    df : pd.DataFrame
        NDW detector data with ``datetime``, ``site_id``, ``count``

    Returns
    -------
    pd.DataFrame
        Daily volumes per site
    """
    df = df.copy()
    df["date"] = pd.to_datetime(df["datetime"]).dt.date
    return df.groupby(["site_id", "date"])["count"].sum().reset_index(name="daily_volume")


def compute_congestion_hours(
    df: pd.DataFrame,
    speed_threshold: float = 50.0,
) -> pd.DataFrame:
    """
    Estimate congestion hours from speed observations.

    Parameters
    ----------
    df : pd.DataFrame
        NDW data with ``datetime``, ``site_id``, ``avg_speed_kmh``
    speed_threshold : float
        Speed below which traffic is considered congested (km/h)

    Returns
    -------
    pd.DataFrame
        Monthly/annual congestion hours per site
    """
    df = df.copy()
    df["congested"] = df["avg_speed_kmh"] < speed_threshold
    df["date"] = pd.to_datetime(df["datetime"]).dt.date
    daily = df.groupby(["site_id", "date"])["congested"].sum().reset_index(name="congested_intervals")
    # Assume 5-minute intervals -> hours
    daily["congestion_hours"] = daily["congested_intervals"] * 5 / 60
    return daily


def compute_modal_split_proxy(
    traffic_df: pd.DataFrame,
    population_df: pd.DataFrame,
    merge_col: str = "gemeente",
) -> pd.DataFrame:
    """
    Estimate car modal split from traffic volumes and population.

    Parameters
    ----------
    traffic_df : pd.DataFrame
        Aggregated daily traffic volume per gemeente
    population_df : pd.DataFrame
        Population data per gemeente
    merge_col : str
        Column to merge on

    Returns
    -------
    pd.DataFrame
        Estimated car trips per capita
    """
    merged = traffic_df.merge(population_df, on=merge_col)
    merged["trips_per_capita"] = merged["daily_volume"] / merged["population"]
    return merged


def compute_weather_disruption_days(
    df: pd.DataFrame,
    volume_drop_pct: float = 30.0,
) -> pd.DataFrame:
    """
    Detect transport disruption days based on volume drops.

    A day is flagged as disrupted when traffic volume drops more
    than ``volume_drop_pct`` relative to the rolling 28-day median.

    Parameters
    ----------
    df : pd.DataFrame
        Daily traffic volume per site
    volume_drop_pct : float
        Threshold percentage drop

    Returns
    -------
    pd.DataFrame
        Disruption-flagged records
    """
    df = df.copy()
    df = df.sort_values(["site_id", "date"])
    df["rolling_median"] = (
        df.groupby("site_id")["daily_volume"]
        .transform(lambda s: s.rolling(28, min_periods=14).median())
    )
    df["pct_drop"] = (df["rolling_median"] - df["daily_volume"]) / df["rolling_median"] * 100
    df["disrupted"] = df["pct_drop"] > volume_drop_pct
    return df
