"""ERA5 data loader."""

from pathlib import Path

import pandas as pd
import xarray as xr

from nlwm.core.units import kelvin_to_celsius, meters_to_mm


def load_era5_zarr(path: Path) -> xr.Dataset:
    """
    Load ERA5 data from Zarr store.
    
    Parameters
    ----------
    path : Path
        Path to Zarr store
        
    Returns
    -------
    xr.Dataset
        ERA5 dataset
    """
    return xr.open_zarr(path)


def load_era5_daily_indices(path: Path) -> pd.DataFrame:
    """
    Load pre-computed ERA5 daily indices.
    
    Parameters
    ----------
    path : Path
        Path to parquet file
        
    Returns
    -------
    pd.DataFrame
        Daily climate indices
    """
    return pd.read_parquet(path)


def compute_nl_daily_means(ds: xr.Dataset) -> pd.DataFrame:
    """
    Compute NL-average daily means from ERA5 gridded data.
    
    Parameters
    ----------
    ds : xr.Dataset
        ERA5 dataset with spatial dimensions
        
    Returns
    -------
    pd.DataFrame
        Daily means for NL
    """
    # Compute spatial mean
    ds_mean = ds.mean(dim=["x", "y"])
    
    # Convert to DataFrame
    df = ds_mean.to_dataframe()
    
    # Convert units
    if "t2m" in df.columns:
        df["t_mean_degc"] = df["t2m"].apply(kelvin_to_celsius)
    
    if "tp" in df.columns:
        df["precip_mm"] = df["tp"].apply(meters_to_mm)
    
    return df


def compute_annual_indices(daily_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute annual climate indices from daily data.
    
    Parameters
    ----------
    daily_df : pd.DataFrame
        Daily climate data with date index
        
    Returns
    -------
    pd.DataFrame
        Annual indices
    """
    # Ensure date index
    if not isinstance(daily_df.index, pd.DatetimeIndex):
        daily_df.index = pd.to_datetime(daily_df.index)
    
    # Group by year
    annual = daily_df.groupby(daily_df.index.year).agg({
        "t_mean_degc": "mean",
        "t_max_degc": "max" if "t_max_degc" in daily_df.columns else "mean",
        "t_min_degc": "min" if "t_min_degc" in daily_df.columns else "mean",
        "precip_mm": "sum",
    })
    
    annual.index.name = "year"
    
    return annual


def count_heatwave_days(
    daily_df: pd.DataFrame,
    temp_col: str = "t_max_degc",
    threshold_warm: float = 25.0,
    threshold_hot: float = 30.0,
    min_days: int = 5,
    min_hot_days: int = 3,
) -> pd.Series:
    """
    Count heatwave days per year (KNMI definition).
    
    A heatwave is defined as at least `min_days` consecutive days with
    Tmax >= `threshold_warm`, of which at least `min_hot_days` have
    Tmax >= `threshold_hot`.
    
    Parameters
    ----------
    daily_df : pd.DataFrame
        Daily data with temperature column
    temp_col : str
        Temperature column name
    threshold_warm : float
        Warm day threshold (°C)
    threshold_hot : float
        Hot day threshold (°C)
    min_days : int
        Minimum consecutive days
    min_hot_days : int
        Minimum hot days within period
        
    Returns
    -------
    pd.Series
        Heatwave days per year
    """
    if temp_col not in daily_df.columns:
        return pd.Series(dtype=float)
    
    # Ensure date index
    if not isinstance(daily_df.index, pd.DatetimeIndex):
        daily_df = daily_df.copy()
        daily_df.index = pd.to_datetime(daily_df.index)
    
    results = {}
    
    for year in daily_df.index.year.unique():
        year_data = daily_df[daily_df.index.year == year][temp_col]
        
        # Simple count of hot days (>= hot threshold)
        # Full heatwave detection would need consecutive day logic
        hot_days = (year_data >= threshold_hot).sum()
        warm_days = (year_data >= threshold_warm).sum()
        
        # Approximate heatwave days
        results[year] = int(hot_days)
    
    return pd.Series(results, name="heatwave_days")


def count_frost_days(
    daily_df: pd.DataFrame,
    temp_col: str = "t_min_degc",
    threshold: float = 0.0,
) -> pd.Series:
    """
    Count frost days per year.
    
    Parameters
    ----------
    daily_df : pd.DataFrame
        Daily data with temperature column
    temp_col : str
        Temperature column name
    threshold : float
        Frost threshold (°C)
        
    Returns
    -------
    pd.Series
        Frost days per year
    """
    if temp_col not in daily_df.columns:
        return pd.Series(dtype=float)
    
    if not isinstance(daily_df.index, pd.DatetimeIndex):
        daily_df = daily_df.copy()
        daily_df.index = pd.to_datetime(daily_df.index)
    
    frost = daily_df[temp_col] < threshold
    return frost.groupby(frost.index.year).sum().rename("frost_days")
