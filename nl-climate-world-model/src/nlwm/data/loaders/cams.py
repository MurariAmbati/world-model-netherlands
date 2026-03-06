"""CAMS (Copernicus Atmosphere Monitoring Service) data loader."""

from pathlib import Path

import pandas as pd
import xarray as xr


def load_cams_zarr(path: Path) -> xr.Dataset:
    """
    Load CAMS air quality data from Zarr store.
    
    Parameters
    ----------
    path : Path
        Path to Zarr store
        
    Returns
    -------
    xr.Dataset
        CAMS dataset
    """
    return xr.open_zarr(path)


def load_cams_parquet(path: Path) -> pd.DataFrame:
    """
    Load CAMS station/aggregated data from parquet.
    
    Parameters
    ----------
    path : Path
        Path to parquet file
        
    Returns
    -------
    pd.DataFrame
        CAMS data
    """
    return pd.read_parquet(path)


def compute_aqi_nl(
    pm25: float | pd.Series,
    pm10: float | pd.Series,
    no2: float | pd.Series,
    o3: float | pd.Series,
) -> float | pd.Series:
    """
    Compute Dutch Air Quality Index (LKI - Luchtkwaliteitsindex).
    
    The Dutch AQI uses a 1-12 scale based on WHO guidelines.
    
    Parameters
    ----------
    pm25 : float | pd.Series
        PM2.5 concentration (µg/m³)
    pm10 : float | pd.Series
        PM10 concentration (µg/m³)
    no2 : float | pd.Series
        NO2 concentration (µg/m³)
    o3 : float | pd.Series
        O3 concentration (µg/m³)
        
    Returns
    -------
    float | pd.Series
        AQI value (1-12, 1=good, 12=very poor)
    """
    # Simplified LKI calculation - actual uses more complex breakpoints
    
    def _single_component_index(value: float, breakpoints: list[tuple[float, int]]) -> int:
        """Get index for single component."""
        for threshold, index in breakpoints:
            if value <= threshold:
                return index
        return breakpoints[-1][1]
    
    # Breakpoints: (concentration, index)
    pm25_breaks = [(5, 1), (10, 2), (15, 3), (20, 4), (25, 5), (30, 6),
                   (40, 7), (50, 8), (70, 9), (90, 10), (100, 11), (float("inf"), 12)]
    pm10_breaks = [(10, 1), (20, 2), (30, 3), (40, 4), (50, 5), (60, 6),
                   (70, 7), (80, 8), (100, 9), (150, 10), (200, 11), (float("inf"), 12)]
    no2_breaks = [(10, 1), (20, 2), (30, 3), (40, 4), (50, 5), (70, 6),
                  (100, 7), (150, 8), (200, 9), (300, 10), (400, 11), (float("inf"), 12)]
    o3_breaks = [(25, 1), (50, 2), (80, 3), (100, 4), (120, 5), (140, 6),
                 (160, 7), (180, 8), (200, 9), (240, 10), (300, 11), (float("inf"), 12)]
    
    if isinstance(pm25, pd.Series):
        # Vectorized calculation
        pm25_idx = pd.Series([_single_component_index(v, pm25_breaks) for v in pm25], index=pm25.index)
        pm10_idx = pd.Series([_single_component_index(v, pm10_breaks) for v in pm10], index=pm10.index)
        no2_idx = pd.Series([_single_component_index(v, no2_breaks) for v in no2], index=no2.index)
        o3_idx = pd.Series([_single_component_index(v, o3_breaks) for v in o3], index=o3.index)
        
        return pd.concat([pm25_idx, pm10_idx, no2_idx, o3_idx], axis=1).max(axis=1)
    else:
        indices = [
            _single_component_index(pm25, pm25_breaks),
            _single_component_index(pm10, pm10_breaks),
            _single_component_index(no2, no2_breaks),
            _single_component_index(o3, o3_breaks),
        ]
        return max(indices)


def compute_annual_exposure(daily_df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute annual average pollutant exposure.
    
    Parameters
    ----------
    daily_df : pd.DataFrame
        Daily air quality data
        
    Returns
    -------
    pd.DataFrame
        Annual averages
    """
    if not isinstance(daily_df.index, pd.DatetimeIndex):
        daily_df = daily_df.copy()
        daily_df.index = pd.to_datetime(daily_df.index)
    
    return daily_df.groupby(daily_df.index.year).mean()


def count_exceedance_days(
    daily_df: pd.DataFrame,
    pm25_limit: float = 25.0,
    pm10_limit: float = 50.0,
    no2_limit: float = 200.0,
    o3_limit: float = 120.0,
) -> pd.DataFrame:
    """
    Count days exceeding EU/WHO limits per year.
    
    Parameters
    ----------
    daily_df : pd.DataFrame
        Daily air quality data
    pm25_limit : float
        PM2.5 daily limit (µg/m³) - WHO guideline
    pm10_limit : float
        PM10 daily limit (µg/m³) - EU limit
    no2_limit : float
        NO2 1-hour limit (µg/m³) - EU limit
    o3_limit : float
        O3 8-hour limit (µg/m³) - EU target
        
    Returns
    -------
    pd.DataFrame
        Exceedance day counts per year
    """
    if not isinstance(daily_df.index, pd.DatetimeIndex):
        daily_df = daily_df.copy()
        daily_df.index = pd.to_datetime(daily_df.index)
    
    exceedances = pd.DataFrame(index=daily_df.index.year.unique())
    exceedances.index.name = "year"
    
    if "pm25" in daily_df.columns:
        exceed_pm25 = daily_df["pm25"] > pm25_limit
        exceedances["pm25_exceed_days"] = exceed_pm25.groupby(exceed_pm25.index.year).sum()
    
    if "pm10" in daily_df.columns:
        exceed_pm10 = daily_df["pm10"] > pm10_limit
        exceedances["pm10_exceed_days"] = exceed_pm10.groupby(exceed_pm10.index.year).sum()
    
    if "no2" in daily_df.columns:
        exceed_no2 = daily_df["no2"] > no2_limit
        exceedances["no2_exceed_days"] = exceed_no2.groupby(exceed_no2.index.year).sum()
    
    if "o3" in daily_df.columns:
        exceed_o3 = daily_df["o3"] > o3_limit
        exceedances["o3_exceed_days"] = exceed_o3.groupby(exceed_o3.index.year).sum()
    
    return exceedances


def estimate_health_impact_pm25(
    pm25_annual: float,
    population: int,
    baseline_mortality_rate: float = 0.009,
    concentration_response: float = 0.006,
) -> dict:
    """
    Estimate mortality attributable to PM2.5 exposure.
    
    Uses log-linear concentration-response function.
    
    Parameters
    ----------
    pm25_annual : float
        Annual mean PM2.5 (µg/m³)
    population : int
        Exposed population
    baseline_mortality_rate : float
        Baseline annual mortality rate
    concentration_response : float
        Relative risk per 10 µg/m³
        
    Returns
    -------
    dict
        Health impact estimates
    """
    import math
    
    # Counterfactual: WHO guideline (5 µg/m³)
    cf = 5.0
    
    # Relative risk
    if pm25_annual > cf:
        rr = math.exp(concentration_response * (pm25_annual - cf) / 10)
    else:
        rr = 1.0
    
    # Population attributable fraction
    paf = (rr - 1) / rr
    
    # Attributable deaths
    baseline_deaths = population * baseline_mortality_rate
    attributable_deaths = baseline_deaths * paf
    
    return {
        "pm25_annual": pm25_annual,
        "relative_risk": rr,
        "paf": paf,
        "baseline_deaths": baseline_deaths,
        "attributable_deaths": attributable_deaths,
    }
