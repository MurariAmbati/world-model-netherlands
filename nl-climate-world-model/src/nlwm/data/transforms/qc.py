"""Quality control transforms for data validation."""

from typing import Any

import numpy as np
import pandas as pd
import xarray as xr


def check_missing_fraction(
    data: pd.DataFrame | pd.Series | xr.Dataset | xr.DataArray,
    threshold: float = 0.1,
) -> dict[str, Any]:
    """
    Check fraction of missing values.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series | xr.Dataset | xr.DataArray
        Data to check
    threshold : float
        Maximum allowed missing fraction
        
    Returns
    -------
    dict
        QC results
    """
    if isinstance(data, pd.DataFrame):
        missing = data.isna().sum() / len(data)
        return {
            "passed": (missing <= threshold).all(),
            "missing_fraction": missing.to_dict(),
            "threshold": threshold,
        }
    elif isinstance(data, pd.Series):
        missing = data.isna().sum() / len(data)
        return {
            "passed": missing <= threshold,
            "missing_fraction": float(missing),
            "threshold": threshold,
        }
    elif isinstance(data, (xr.Dataset, xr.DataArray)):
        total = data.count()
        missing = data.isnull().sum() / (total + data.isnull().sum())
        if isinstance(data, xr.Dataset):
            return {
                "passed": all(float(v) <= threshold for v in missing.values()),
                "missing_fraction": {k: float(v) for k, v in missing.items()},
                "threshold": threshold,
            }
        else:
            return {
                "passed": float(missing) <= threshold,
                "missing_fraction": float(missing),
                "threshold": threshold,
            }
    
    raise TypeError(f"Unsupported type: {type(data)}")


def check_value_range(
    data: pd.DataFrame | pd.Series,
    ranges: dict[str, tuple[float, float]],
) -> dict[str, Any]:
    """
    Check if values are within expected ranges.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series
        Data to check
    ranges : dict
        Expected ranges {column: (min, max)}
        
    Returns
    -------
    dict
        QC results
    """
    if isinstance(data, pd.Series):
        data = data.to_frame()
    
    results = {}
    all_passed = True
    
    for col, (vmin, vmax) in ranges.items():
        if col not in data.columns:
            results[col] = {
                "passed": False,
                "error": "Column not found",
            }
            all_passed = False
            continue
        
        actual_min = data[col].min()
        actual_max = data[col].max()
        
        passed = (actual_min >= vmin) and (actual_max <= vmax)
        results[col] = {
            "passed": passed,
            "expected_range": (vmin, vmax),
            "actual_range": (float(actual_min), float(actual_max)),
            "out_of_range_count": ((data[col] < vmin) | (data[col] > vmax)).sum(),
        }
        
        if not passed:
            all_passed = False
    
    return {
        "passed": all_passed,
        "columns": results,
    }


def check_time_continuity(
    data: pd.DataFrame | pd.Series,
    expected_freq: str = "D",
    max_gap_factor: float = 2.0,
) -> dict[str, Any]:
    """
    Check for gaps in time series.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series
        Time series data
    expected_freq : str
        Expected frequency (D, H, etc.)
    max_gap_factor : float
        Maximum allowed gap as multiple of expected interval
        
    Returns
    -------
    dict
        QC results
    """
    if not isinstance(data.index, pd.DatetimeIndex):
        return {
            "passed": False,
            "error": "Index is not DatetimeIndex",
        }
    
    # Compute time differences
    diffs = data.index.to_series().diff()
    
    # Expected interval
    expected_interval = pd.Timedelta(expected_freq)
    max_allowed = expected_interval * max_gap_factor
    
    # Find gaps
    gaps = diffs > max_allowed
    gap_locations = diffs[gaps]
    
    return {
        "passed": gaps.sum() == 0,
        "expected_freq": expected_freq,
        "num_gaps": int(gaps.sum()),
        "gap_locations": gap_locations.index.tolist() if len(gap_locations) < 10 else "Too many to list",
        "max_gap": str(diffs.max()) if not diffs.isna().all() else None,
    }


def check_duplicates(
    data: pd.DataFrame | pd.Series,
    subset: list[str] | None = None,
) -> dict[str, Any]:
    """
    Check for duplicate rows.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series
        Data to check
    subset : list[str] | None
        Columns to check for duplicates
        
    Returns
    -------
    dict
        QC results
    """
    if isinstance(data, pd.Series):
        data = data.to_frame()
    
    if subset:
        duplicates = data.duplicated(subset=subset)
    else:
        duplicates = data.duplicated()
    
    return {
        "passed": duplicates.sum() == 0,
        "num_duplicates": int(duplicates.sum()),
        "duplicate_indices": duplicates[duplicates].index.tolist()[:10],
    }


def check_monotonicity(
    data: pd.Series,
    direction: str = "increasing",
) -> dict[str, Any]:
    """
    Check if series is monotonic.
    
    Parameters
    ----------
    data : pd.Series
        Data to check
    direction : str
        Expected direction (increasing, decreasing)
        
    Returns
    -------
    dict
        QC results
    """
    if direction == "increasing":
        passed = data.is_monotonic_increasing
    elif direction == "decreasing":
        passed = data.is_monotonic_decreasing
    else:
        raise ValueError(f"Unknown direction: {direction}")
    
    return {
        "passed": passed,
        "direction": direction,
    }


def check_statistical_properties(
    data: pd.Series,
    expected_mean: tuple[float, float] | None = None,
    expected_std: tuple[float, float] | None = None,
) -> dict[str, Any]:
    """
    Check statistical properties of data.
    
    Parameters
    ----------
    data : pd.Series
        Data to check
    expected_mean : tuple[float, float] | None
        Expected mean range (min, max)
    expected_std : tuple[float, float] | None
        Expected standard deviation range (min, max)
        
    Returns
    -------
    dict
        QC results
    """
    actual_mean = data.mean()
    actual_std = data.std()
    
    results = {
        "actual_mean": float(actual_mean),
        "actual_std": float(actual_std),
        "actual_skew": float(data.skew()) if hasattr(data, "skew") else None,
        "actual_kurtosis": float(data.kurtosis()) if hasattr(data, "kurtosis") else None,
    }
    
    all_passed = True
    
    if expected_mean:
        mean_passed = expected_mean[0] <= actual_mean <= expected_mean[1]
        results["mean_in_range"] = mean_passed
        results["expected_mean_range"] = expected_mean
        if not mean_passed:
            all_passed = False
    
    if expected_std:
        std_passed = expected_std[0] <= actual_std <= expected_std[1]
        results["std_in_range"] = std_passed
        results["expected_std_range"] = expected_std
        if not std_passed:
            all_passed = False
    
    results["passed"] = all_passed
    
    return results


def flag_outliers(
    data: pd.Series,
    method: str = "zscore",
    threshold: float = 3.0,
) -> pd.DataFrame:
    """
    Flag outliers in data.
    
    Parameters
    ----------
    data : pd.Series
        Data to check
    method : str
        Detection method (zscore, iqr, mad)
    threshold : float
        Outlier threshold
        
    Returns
    -------
    pd.DataFrame
        Data with outlier flags
    """
    result = pd.DataFrame({"value": data})
    
    if method == "zscore":
        z = (data - data.mean()) / data.std()
        result["zscore"] = z
        result["is_outlier"] = np.abs(z) > threshold
    
    elif method == "iqr":
        q1 = data.quantile(0.25)
        q3 = data.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        result["is_outlier"] = (data < lower) | (data > upper)
        result["lower_bound"] = lower
        result["upper_bound"] = upper
    
    elif method == "mad":
        median = data.median()
        mad = np.median(np.abs(data - median))
        z = 0.6745 * (data - median) / mad
        result["mad_score"] = z
        result["is_outlier"] = np.abs(z) > threshold
    
    return result


def run_qc_suite(
    data: pd.DataFrame,
    config: dict[str, Any],
) -> dict[str, Any]:
    """
    Run full QC suite on data.
    
    Parameters
    ----------
    data : pd.DataFrame
        Data to check
    config : dict
        QC configuration with tests to run
        
    Returns
    -------
    dict
        Full QC results
    """
    results = {}
    all_passed = True
    
    if "missing_threshold" in config:
        results["missing"] = check_missing_fraction(data, config["missing_threshold"])
        if not results["missing"]["passed"]:
            all_passed = False
    
    if "value_ranges" in config:
        results["ranges"] = check_value_range(data, config["value_ranges"])
        if not results["ranges"]["passed"]:
            all_passed = False
    
    if "time_freq" in config:
        results["continuity"] = check_time_continuity(data, config["time_freq"])
        if not results["continuity"]["passed"]:
            all_passed = False
    
    if config.get("check_duplicates", False):
        results["duplicates"] = check_duplicates(data)
        if not results["duplicates"]["passed"]:
            all_passed = False
    
    results["overall_passed"] = all_passed
    
    return results


def apply_qc_flags(
    data: pd.DataFrame,
    qc_results: dict[str, Any],
    action: str = "flag",
) -> pd.DataFrame:
    """
    Apply QC flags or filters to data.
    
    Parameters
    ----------
    data : pd.DataFrame
        Original data
    qc_results : dict
        QC results from run_qc_suite
    action : str
        Action to take (flag, filter, mask)
        
    Returns
    -------
    pd.DataFrame
        Data with QC applied
    """
    result = data.copy()
    
    if action == "flag":
        result["qc_passed"] = True
        
        if "ranges" in qc_results and not qc_results["ranges"]["passed"]:
            for col, col_result in qc_results["ranges"]["columns"].items():
                if col in result.columns and not col_result["passed"]:
                    vmin, vmax = col_result["expected_range"]
                    result.loc[(result[col] < vmin) | (result[col] > vmax), "qc_passed"] = False
    
    elif action == "filter":
        if "ranges" in qc_results:
            for col, col_result in qc_results["ranges"]["columns"].items():
                if col in result.columns:
                    vmin, vmax = col_result["expected_range"]
                    result = result[(result[col] >= vmin) & (result[col] <= vmax)]
    
    elif action == "mask":
        if "ranges" in qc_results:
            for col, col_result in qc_results["ranges"]["columns"].items():
                if col in result.columns:
                    vmin, vmax = col_result["expected_range"]
                    mask = (result[col] < vmin) | (result[col] > vmax)
                    result.loc[mask, col] = np.nan
    
    return result
