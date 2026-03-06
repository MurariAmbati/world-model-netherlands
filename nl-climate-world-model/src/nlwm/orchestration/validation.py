"""Validation utilities for model inputs and outputs."""

from dataclasses import dataclass
from typing import Any

import pandas as pd

from nlwm.core.state import State


@dataclass
class ValidationResult:
    """
    Result of a validation check.
    
    Attributes
    ----------
    passed : bool
        Whether validation passed
    errors : list[str]
        List of error messages
    warnings : list[str]
        List of warning messages
    """
    
    passed: bool
    errors: list[str]
    warnings: list[str]
    
    def __bool__(self) -> bool:
        return self.passed


def validate_scenario(scenario: dict[str, Any]) -> ValidationResult:
    """
    Validate scenario configuration.
    
    Parameters
    ----------
    scenario : dict
        Scenario configuration
        
    Returns
    -------
    ValidationResult
        Validation result
    """
    errors = []
    warnings = []
    
    # Check required fields
    if "name" not in scenario:
        warnings.append("Scenario has no name")
    
    # Validate KNMI scenario
    knmi = scenario.get("knmi_scenario")
    if knmi and knmi not in ["GL", "GH", "WL", "WH"]:
        errors.append(f"Invalid KNMI scenario: {knmi}. Must be GL/GH/WL/WH")
    
    # Validate horizon
    horizon = scenario.get("horizon")
    if horizon and horizon not in [2050, 2100]:
        warnings.append(f"Non-standard horizon: {horizon}. Typically 2050 or 2100")
    
    # Validate policy levers
    for lever in ["flood_adaptation_investment", "health_adaptation"]:
        value = scenario.get(lever)
        if value is not None:
            if not isinstance(value, (int, float)):
                errors.append(f"{lever} must be numeric")
            elif value < 0:
                errors.append(f"{lever} must be non-negative")
            elif value > 10:
                warnings.append(f"{lever}={value} is unusually high")
    
    return ValidationResult(
        passed=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


def validate_state(
    state: State,
    expected_keys: list[str] | None = None,
) -> ValidationResult:
    """
    Validate model state.
    
    Parameters
    ----------
    state : State
        Model state to validate
    expected_keys : list[str] | None
        Expected state keys
        
    Returns
    -------
    ValidationResult
        Validation result
    """
    errors = []
    warnings = []
    
    # Check expected keys
    if expected_keys:
        missing = set(expected_keys) - set(state.ts.keys())
        if missing:
            errors.append(f"Missing state keys: {missing}")
    
    # Check for NaN values
    for key, value in state.ts.items():
        if isinstance(value, float) and pd.isna(value):
            warnings.append(f"NaN value in state.ts['{key}']")
    
    # Check for negative values where inappropriate
    non_negative_keys = [
        "climate.heatwave_days",
        "climate.frost_days",
        "health.heat_mortality",
        "governance.adaptation_cost_eur",
    ]
    
    for key in non_negative_keys:
        value = state.ts.get(key)
        if value is not None and isinstance(value, (int, float)) and value < 0:
            warnings.append(f"Unexpected negative value: {key}={value}")
    
    return ValidationResult(
        passed=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


def validate_timeseries(
    df: pd.DataFrame,
    required_columns: list[str] | None = None,
) -> ValidationResult:
    """
    Validate timeseries output.
    
    Parameters
    ----------
    df : pd.DataFrame
        Timeseries data
    required_columns : list[str] | None
        Required columns
        
    Returns
    -------
    ValidationResult
        Validation result
    """
    errors = []
    warnings = []
    
    # Check for required columns
    if required_columns:
        missing = set(required_columns) - set(df.columns)
        if missing:
            errors.append(f"Missing columns: {missing}")
    
    # Check for all-NaN columns
    all_nan = df.columns[df.isna().all()]
    if len(all_nan) > 0:
        warnings.append(f"Columns with all NaN values: {list(all_nan)}")
    
    # Check for monotonic year index
    if df.index.name == "year":
        if not df.index.is_monotonic_increasing:
            errors.append("Year index is not monotonically increasing")
    
    # Check for reasonable value ranges
    range_checks = {
        "climate.t_mean": (-10, 25),
        "climate.heatwave_days": (0, 100),
        "water.sea_level_rise_cm": (-10, 300),
        "health.heat_mortality": (0, 10000),
        "governance.gdp_impact_pct": (-5, 20),
    }
    
    for col, (vmin, vmax) in range_checks.items():
        if col in df.columns:
            actual_min = df[col].min()
            actual_max = df[col].max()
            if actual_min < vmin or actual_max > vmax:
                warnings.append(
                    f"{col} outside expected range [{vmin}, {vmax}]: "
                    f"actual [{actual_min:.2f}, {actual_max:.2f}]"
                )
    
    return ValidationResult(
        passed=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


def validate_consistency(
    df: pd.DataFrame,
) -> ValidationResult:
    """
    Check physical consistency of outputs.
    
    Parameters
    ----------
    df : pd.DataFrame
        Timeseries data
        
    Returns
    -------
    ValidationResult
        Validation result
    """
    errors = []
    warnings = []
    
    # Temperature checks
    if "climate.t_mean" in df.columns and "climate.delta_t" in df.columns:
        # Delta should be consistent with mean change
        first_year = df.index[0]
        last_year = df.index[-1]
        actual_change = df.loc[last_year, "climate.t_mean"] - df.loc[first_year, "climate.t_mean"]
        expected_change = df.loc[last_year, "climate.delta_t"] - df.loc[first_year, "climate.delta_t"]
        
        if abs(actual_change - expected_change) > 0.5:
            warnings.append(
                f"Temperature change inconsistency: "
                f"actual={actual_change:.2f}, expected={expected_change:.2f}"
            )
    
    # SLR should be monotonically increasing
    if "water.sea_level_rise_cm" in df.columns:
        if not df["water.sea_level_rise_cm"].is_monotonic_increasing:
            warnings.append("Sea level rise is not monotonically increasing")
    
    # Frost days should decrease as temperature increases
    if "climate.frost_days" in df.columns and "climate.delta_t" in df.columns:
        frost_trend = df["climate.frost_days"].diff().mean()
        temp_trend = df["climate.delta_t"].diff().mean()
        
        if frost_trend > 0 and temp_trend > 0:
            warnings.append("Frost days increasing despite warming")
    
    # Energy emissions should decrease with higher renewable share
    if "energy.emissions_mt_co2" in df.columns and "energy.renewable_share" in df.columns:
        emissions_trend = df["energy.emissions_mt_co2"].diff().mean()
        renewable_trend = df["energy.renewable_share"].diff().mean()
        
        if emissions_trend > 0 and renewable_trend > 0:
            warnings.append("Emissions increasing despite higher renewable share")
    
    return ValidationResult(
        passed=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


def run_all_validations(
    df: pd.DataFrame,
    scenario: dict[str, Any] | None = None,
    state: State | None = None,
) -> dict[str, ValidationResult]:
    """
    Run all validations on simulation output.
    
    Parameters
    ----------
    df : pd.DataFrame
        Timeseries output
    scenario : dict | None
        Scenario config (if available)
    state : State | None
        Final state (if available)
        
    Returns
    -------
    dict[str, ValidationResult]
        Validation results by check name
    """
    results = {}
    
    results["timeseries"] = validate_timeseries(df)
    results["consistency"] = validate_consistency(df)
    
    if scenario:
        results["scenario"] = validate_scenario(scenario)
    
    if state:
        results["state"] = validate_state(state)
    
    return results
