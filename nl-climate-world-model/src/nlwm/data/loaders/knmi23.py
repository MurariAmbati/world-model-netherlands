"""KNMI'23 climate scenario data loader."""

from pathlib import Path
from typing import Literal

import pandas as pd
import xarray as xr

ScenarioName = Literal["GL", "GH", "WL", "WH"]


def load_knmi23_zarr(path: Path) -> xr.Dataset:
    """
    Load KNMI'23 scenario data from Zarr store.
    
    Parameters
    ----------
    path : Path
        Path to Zarr store
        
    Returns
    -------
    xr.Dataset
        KNMI'23 dataset
    """
    return xr.open_zarr(path)


def load_knmi23_delta_tables(path: Path) -> pd.DataFrame:
    """
    Load KNMI'23 delta tables (scenario change factors).
    
    Parameters
    ----------
    path : Path
        Path to parquet/CSV file
        
    Returns
    -------
    pd.DataFrame
        Delta table with columns: scenario, horizon, variable, delta, unit
    """
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    else:
        return pd.read_csv(path)


def get_scenario_delta(
    delta_df: pd.DataFrame,
    scenario: ScenarioName,
    horizon: int,
    variable: str,
) -> float:
    """
    Get delta value for specific scenario/horizon/variable.
    
    Parameters
    ----------
    delta_df : pd.DataFrame
        Delta table
    scenario : ScenarioName
        KNMI scenario (GL/GH/WL/WH)
    horizon : int
        Target year (2050 or 2100)
    variable : str
        Variable name
        
    Returns
    -------
    float
        Delta value
    """
    mask = (
        (delta_df["scenario"] == scenario) &
        (delta_df["horizon"] == horizon) &
        (delta_df["variable"] == variable)
    )
    
    matches = delta_df[mask]
    if len(matches) == 0:
        raise KeyError(f"No delta found for {scenario}/{horizon}/{variable}")
    
    return float(matches["delta"].iloc[0])


def apply_temperature_delta(
    baseline: pd.Series | xr.DataArray,
    delta_t: float,
) -> pd.Series | xr.DataArray:
    """
    Apply temperature delta to baseline data.
    
    Parameters
    ----------
    baseline : pd.Series | xr.DataArray
        Baseline temperature data
    delta_t : float
        Temperature delta (°C)
        
    Returns
    -------
    pd.Series | xr.DataArray
        Projected temperature
    """
    return baseline + delta_t


def apply_precipitation_factor(
    baseline: pd.Series | xr.DataArray,
    factor: float,
) -> pd.Series | xr.DataArray:
    """
    Apply precipitation change factor to baseline data.
    
    Parameters
    ----------
    baseline : pd.Series | xr.DataArray
        Baseline precipitation data
    factor : float
        Change factor (e.g., 1.10 for +10%)
        
    Returns
    -------
    pd.Series | xr.DataArray
        Projected precipitation
    """
    return baseline * factor


# KNMI'23 default deltas (illustrative - use official tables in production)
KNMI23_DEFAULTS = {
    # Temperature change (°C)
    ("GL", 2050, "delta_t_mean"): 1.0,
    ("GL", 2100, "delta_t_mean"): 1.2,
    ("GH", 2050, "delta_t_mean"): 1.4,
    ("GH", 2100, "delta_t_mean"): 2.0,
    ("WL", 2050, "delta_t_mean"): 1.8,
    ("WL", 2100, "delta_t_mean"): 2.8,
    ("WH", 2050, "delta_t_mean"): 2.2,
    ("WH", 2100, "delta_t_mean"): 4.0,
    
    # Summer precipitation factor
    ("GL", 2050, "factor_precip_summer"): 0.95,
    ("GL", 2100, "factor_precip_summer"): 0.90,
    ("GH", 2050, "factor_precip_summer"): 0.90,
    ("GH", 2100, "factor_precip_summer"): 0.85,
    ("WL", 2050, "factor_precip_summer"): 0.85,
    ("WL", 2100, "factor_precip_summer"): 0.75,
    ("WH", 2050, "factor_precip_summer"): 0.80,
    ("WH", 2100, "factor_precip_summer"): 0.65,
    
    # Winter precipitation factor
    ("GL", 2050, "factor_precip_winter"): 1.03,
    ("GL", 2100, "factor_precip_winter"): 1.05,
    ("GH", 2050, "factor_precip_winter"): 1.05,
    ("GH", 2100, "factor_precip_winter"): 1.10,
    ("WL", 2050, "factor_precip_winter"): 1.08,
    ("WL", 2100, "factor_precip_winter"): 1.15,
    ("WH", 2050, "factor_precip_winter"): 1.12,
    ("WH", 2100, "factor_precip_winter"): 1.25,
    
    # Sea level rise (cm)
    ("GL", 2050, "slr_cm"): 17,
    ("GL", 2100, "slr_cm"): 35,
    ("GH", 2050, "slr_cm"): 22,
    ("GH", 2100, "slr_cm"): 50,
    ("WL", 2050, "slr_cm"): 27,
    ("WL", 2100, "slr_cm"): 65,
    ("WH", 2050, "slr_cm"): 35,
    ("WH", 2100, "slr_cm"): 100,
}


def get_default_delta(
    scenario: ScenarioName,
    horizon: int,
    variable: str,
) -> float:
    """
    Get default KNMI'23 delta value.
    
    Parameters
    ----------
    scenario : ScenarioName
        KNMI scenario
    horizon : int
        Target year
    variable : str
        Variable name
        
    Returns
    -------
    float
        Delta value
    """
    key = (scenario, horizon, variable)
    if key not in KNMI23_DEFAULTS:
        raise KeyError(f"No default delta for {key}")
    return KNMI23_DEFAULTS[key]


def project_to_scenario(
    baseline_df: pd.DataFrame,
    scenario: ScenarioName,
    horizon: int,
    temp_col: str = "t_mean_degc",
    precip_col: str = "precip_mm",
) -> pd.DataFrame:
    """
    Project baseline data to a KNMI'23 scenario.
    
    Parameters
    ----------
    baseline_df : pd.DataFrame
        Baseline climate data
    scenario : ScenarioName
        Target scenario
    horizon : int
        Target year
    temp_col : str
        Temperature column
    precip_col : str
        Precipitation column
        
    Returns
    -------
    pd.DataFrame
        Projected climate data
    """
    result = baseline_df.copy()
    
    # Apply temperature delta
    if temp_col in result.columns:
        delta_t = get_default_delta(scenario, horizon, "delta_t_mean")
        result[temp_col] = apply_temperature_delta(result[temp_col], delta_t)
    
    # Apply precipitation factor (simplified - doesn't distinguish seasons)
    if precip_col in result.columns:
        # Use average of summer/winter factors
        factor_summer = get_default_delta(scenario, horizon, "factor_precip_summer")
        factor_winter = get_default_delta(scenario, horizon, "factor_precip_winter")
        factor_avg = (factor_summer + factor_winter) / 2
        result[precip_col] = apply_precipitation_factor(result[precip_col], factor_avg)
    
    return result
