"""Rijkswaterstaat (RWS) water data loader."""

from pathlib import Path

import pandas as pd


def load_rws_parquet(path: Path) -> pd.DataFrame:
    """
    Load RWS water data from parquet.
    
    Parameters
    ----------
    path : Path
        Path to parquet file
        
    Returns
    -------
    pd.DataFrame
        Water measurement data
    """
    return pd.read_parquet(path)


def load_waterinfo_csv(path: Path) -> pd.DataFrame:
    """
    Load data from waterinfo.rws.nl CSV export.
    
    Parameters
    ----------
    path : Path
        Path to CSV file
        
    Returns
    -------
    pd.DataFrame
        Water data with datetime index
    """
    df = pd.read_csv(path, sep=";", decimal=",")
    
    # Parse datetime columns (common formats)
    if "WAARNEMINGDATUM" in df.columns and "WAARNEMINGTIJD" in df.columns:
        df["datetime"] = pd.to_datetime(
            df["WAARNEMINGDATUM"] + " " + df["WAARNEMINGTIJD"],
            format="%d-%m-%Y %H:%M:%S",
            errors="coerce",
        )
        df = df.set_index("datetime")
    
    return df


def compute_water_level_stats(
    df: pd.DataFrame,
    value_col: str = "NUMERIEKEWAARDE",
) -> pd.DataFrame:
    """
    Compute water level statistics per year.
    
    Parameters
    ----------
    df : pd.DataFrame
        Water level data with datetime index
    value_col : str
        Column containing water level values
        
    Returns
    -------
    pd.DataFrame
        Annual statistics
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    annual = df.groupby(df.index.year)[value_col].agg([
        ("mean", "mean"),
        ("min", "min"),
        ("max", "max"),
        ("std", "std"),
        ("p5", lambda x: x.quantile(0.05)),
        ("p95", lambda x: x.quantile(0.95)),
    ])
    
    annual.index.name = "year"
    
    return annual


def count_high_water_events(
    df: pd.DataFrame,
    value_col: str = "NUMERIEKEWAARDE",
    threshold_cm: float = 200.0,
    min_duration_hours: int = 6,
) -> pd.Series:
    """
    Count high water events per year.
    
    Parameters
    ----------
    df : pd.DataFrame
        Water level data
    value_col : str
        Value column
    threshold_cm : float
        High water threshold (cm NAP)
    min_duration_hours : int
        Minimum event duration
        
    Returns
    -------
    pd.Series
        Event counts per year
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    # Flag values above threshold
    above = df[value_col] > threshold_cm
    
    # Simple count of exceedances (not proper event detection)
    return above.groupby(above.index.year).sum().rename("high_water_events")


def count_low_water_events(
    df: pd.DataFrame,
    value_col: str = "NUMERIEKEWAARDE",
    threshold_cm: float = -100.0,
) -> pd.Series:
    """
    Count low water events per year.
    
    Parameters
    ----------
    df : pd.DataFrame
        Water level data
    value_col : str
        Value column
    threshold_cm : float
        Low water threshold (cm NAP)
        
    Returns
    -------
    pd.Series
        Event counts per year
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    below = df[value_col] < threshold_cm
    return below.groupby(below.index.year).sum().rename("low_water_events")


def compute_flood_risk_indicator(
    water_level_df: pd.DataFrame,
    slr_cm: float = 0.0,
    subsidence_cm_per_year: float = 0.5,
    years_ahead: int = 0,
) -> pd.DataFrame:
    """
    Compute flood risk indicator with SLR and subsidence.
    
    Parameters
    ----------
    water_level_df : pd.DataFrame
        Historical water level data
    slr_cm : float
        Sea level rise (cm)
    subsidence_cm_per_year : float
        Annual subsidence rate (cm/year)
    years_ahead : int
        Years into future for projection
        
    Returns
    -------
    pd.DataFrame
        Flood risk indicators
    """
    # Get baseline statistics
    baseline_max = water_level_df.max().max() if hasattr(water_level_df, "max") else 0
    
    # Project with SLR and subsidence
    total_rise = slr_cm + (subsidence_cm_per_year * years_ahead)
    projected_max = baseline_max + total_rise
    
    return pd.DataFrame({
        "baseline_max_cm": [baseline_max],
        "slr_cm": [slr_cm],
        "subsidence_cm": [subsidence_cm_per_year * years_ahead],
        "total_rise_cm": [total_rise],
        "projected_max_cm": [projected_max],
    })


def compute_drought_index(
    discharge_df: pd.DataFrame,
    value_col: str = "discharge_m3s",
    threshold_percentile: float = 10.0,
) -> pd.Series:
    """
    Compute drought index based on discharge.
    
    Parameters
    ----------
    discharge_df : pd.DataFrame
        Discharge data
    value_col : str
        Discharge column
    threshold_percentile : float
        Percentile for low flow
        
    Returns
    -------
    pd.Series
        Days below threshold per year
    """
    if not isinstance(discharge_df.index, pd.DatetimeIndex):
        discharge_df = discharge_df.copy()
        discharge_df.index = pd.to_datetime(discharge_df.index)
    
    threshold = discharge_df[value_col].quantile(threshold_percentile / 100)
    below = discharge_df[value_col] < threshold
    
    return below.groupby(below.index.year).sum().rename("drought_days")


def aggregate_to_daily(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
    """
    Aggregate sub-daily data to daily.
    
    Parameters
    ----------
    df : pd.DataFrame
        Sub-daily data with datetime index
    value_col : str
        Value column
        
    Returns
    -------
    pd.DataFrame
        Daily aggregated data
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    return df.resample("D").agg({
        value_col: ["mean", "min", "max"],
    })
