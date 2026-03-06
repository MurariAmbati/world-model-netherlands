"""Temporal transforms for time series data."""

from typing import Literal

import numpy as np
import pandas as pd
import xarray as xr

Frequency = Literal["H", "D", "W", "M", "Q", "Y"]


def resample_timeseries(
    data: pd.DataFrame | pd.Series | xr.Dataset | xr.DataArray,
    freq: Frequency,
    method: Literal["mean", "sum", "min", "max", "first", "last"] = "mean",
) -> pd.DataFrame | pd.Series | xr.Dataset | xr.DataArray:
    """
    Resample time series to different frequency.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series | xr.Dataset | xr.DataArray
        Time series data
    freq : Frequency
        Target frequency (H=hourly, D=daily, W=weekly, M=monthly, Q=quarterly, Y=yearly)
    method : str
        Aggregation method
        
    Returns
    -------
    Resampled data
    """
    if isinstance(data, (pd.DataFrame, pd.Series)):
        resampled = data.resample(freq)
        return getattr(resampled, method)()
    else:
        resampled = data.resample(time=freq)
        return getattr(resampled, method)()


def compute_rolling_statistics(
    data: pd.DataFrame | pd.Series,
    window: int,
    stats: list[str] | None = None,
    center: bool = False,
) -> pd.DataFrame:
    """
    Compute rolling window statistics.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series
        Time series data
    window : int
        Window size
    stats : list[str] | None
        Statistics to compute
    center : bool
        Center the window
        
    Returns
    -------
    pd.DataFrame
        Rolling statistics
    """
    if stats is None:
        stats = ["mean", "std", "min", "max"]
    
    rolling = data.rolling(window=window, center=center)
    
    result = pd.DataFrame(index=data.index)
    for stat in stats:
        col_name = f"rolling_{stat}_{window}"
        result[col_name] = getattr(rolling, stat)()
    
    return result


def compute_anomalies(
    data: pd.DataFrame | pd.Series | xr.DataArray,
    baseline_period: tuple[str, str],
    method: Literal["difference", "percentage", "standardized"] = "difference",
) -> pd.DataFrame | pd.Series | xr.DataArray:
    """
    Compute anomalies relative to baseline period.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series | xr.DataArray
        Time series data
    baseline_period : tuple[str, str]
        Baseline period (start, end) as date strings
    method : str
        Anomaly type
        
    Returns
    -------
    Anomalies
    """
    start, end = baseline_period
    
    if isinstance(data, xr.DataArray):
        baseline = data.sel(time=slice(start, end))
        baseline_mean = baseline.mean(dim="time")
        baseline_std = baseline.std(dim="time")
    else:
        baseline = data.loc[start:end]
        baseline_mean = baseline.mean()
        baseline_std = baseline.std()
    
    if method == "difference":
        return data - baseline_mean
    elif method == "percentage":
        return ((data - baseline_mean) / baseline_mean) * 100
    elif method == "standardized":
        return (data - baseline_mean) / baseline_std
    else:
        raise ValueError(f"Unknown method: {method}")


def compute_climatology(
    data: pd.DataFrame | pd.Series | xr.DataArray,
    groupby: Literal["month", "dayofyear", "season"] = "month",
) -> pd.DataFrame | pd.Series | xr.DataArray:
    """
    Compute climatological means.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series | xr.DataArray
        Time series data
    groupby : str
        Grouping period
        
    Returns
    -------
    Climatology
    """
    if isinstance(data, xr.DataArray):
        if groupby == "month":
            return data.groupby("time.month").mean()
        elif groupby == "dayofyear":
            return data.groupby("time.dayofyear").mean()
        elif groupby == "season":
            return data.groupby("time.season").mean()
    else:
        if not isinstance(data.index, pd.DatetimeIndex):
            data = data.copy()
            data.index = pd.to_datetime(data.index)
        
        if groupby == "month":
            return data.groupby(data.index.month).mean()
        elif groupby == "dayofyear":
            return data.groupby(data.index.dayofyear).mean()
        elif groupby == "season":
            seasons = data.index.month.map({
                12: "DJF", 1: "DJF", 2: "DJF",
                3: "MAM", 4: "MAM", 5: "MAM",
                6: "JJA", 7: "JJA", 8: "JJA",
                9: "SON", 10: "SON", 11: "SON",
            })
            return data.groupby(seasons).mean()
    
    raise ValueError(f"Unknown groupby: {groupby}")


def compute_trend(
    data: pd.Series,
    method: Literal["linear", "theil_sen"] = "linear",
) -> dict:
    """
    Compute trend in time series.
    
    Parameters
    ----------
    data : pd.Series
        Time series data
    method : str
        Trend estimation method
        
    Returns
    -------
    dict
        Trend statistics
    """
    # Convert to numeric time
    if isinstance(data.index, pd.DatetimeIndex):
        x = (data.index - data.index[0]).days.values
    else:
        x = np.arange(len(data))
    
    y = data.values
    
    # Remove NaN
    mask = ~np.isnan(y)
    x = x[mask]
    y = y[mask]
    
    if len(x) < 2:
        return {"slope": np.nan, "intercept": np.nan, "r_squared": np.nan}
    
    if method == "linear":
        # Simple linear regression
        n = len(x)
        x_mean = x.mean()
        y_mean = y.mean()
        
        slope = np.sum((x - x_mean) * (y - y_mean)) / np.sum((x - x_mean) ** 2)
        intercept = y_mean - slope * x_mean
        
        # R-squared
        y_pred = slope * x + intercept
        ss_res = np.sum((y - y_pred) ** 2)
        ss_tot = np.sum((y - y_mean) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else np.nan
        
        return {
            "slope": slope,
            "slope_per_year": slope * 365.25,  # Convert daily to yearly
            "intercept": intercept,
            "r_squared": r_squared,
        }
    
    elif method == "theil_sen":
        # Theil-Sen estimator (robust to outliers)
        from scipy import stats
        
        result = stats.theilslopes(y, x)
        return {
            "slope": result[0],
            "slope_per_year": result[0] * 365.25,
            "intercept": result[1],
            "low_slope": result[2],
            "high_slope": result[3],
        }
    
    raise ValueError(f"Unknown method: {method}")


def fill_gaps(
    data: pd.DataFrame | pd.Series,
    method: Literal["linear", "nearest", "ffill", "bfill", "mean"] = "linear",
    limit: int | None = None,
) -> pd.DataFrame | pd.Series:
    """
    Fill gaps in time series.
    
    Parameters
    ----------
    data : pd.DataFrame | pd.Series
        Time series with gaps
    method : str
        Gap filling method
    limit : int | None
        Maximum consecutive gaps to fill
        
    Returns
    -------
    Gap-filled data
    """
    if method == "linear":
        return data.interpolate(method="linear", limit=limit)
    elif method == "nearest":
        return data.interpolate(method="nearest", limit=limit)
    elif method == "ffill":
        return data.ffill(limit=limit)
    elif method == "bfill":
        return data.bfill(limit=limit)
    elif method == "mean":
        return data.fillna(data.mean())
    else:
        raise ValueError(f"Unknown method: {method}")


def detect_outliers(
    data: pd.Series,
    method: Literal["zscore", "iqr", "mad"] = "zscore",
    threshold: float = 3.0,
) -> pd.Series:
    """
    Detect outliers in time series.
    
    Parameters
    ----------
    data : pd.Series
        Time series data
    method : str
        Detection method
    threshold : float
        Outlier threshold
        
    Returns
    -------
    pd.Series
        Boolean mask (True = outlier)
    """
    if method == "zscore":
        z = (data - data.mean()) / data.std()
        return np.abs(z) > threshold
    
    elif method == "iqr":
        q1 = data.quantile(0.25)
        q3 = data.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        return (data < lower) | (data > upper)
    
    elif method == "mad":
        median = data.median()
        mad = np.median(np.abs(data - median))
        z = 0.6745 * (data - median) / mad  # MAD scale factor
        return np.abs(z) > threshold
    
    raise ValueError(f"Unknown method: {method}")


def align_time_series(
    *series: pd.DataFrame | pd.Series,
    method: Literal["inner", "outer"] = "inner",
) -> list[pd.DataFrame | pd.Series]:
    """
    Align multiple time series to common timestamps.
    
    Parameters
    ----------
    *series
        Time series to align
    method : str
        Join method
        
    Returns
    -------
    list
        Aligned time series
    """
    if len(series) < 2:
        return list(series)
    
    # Get common index
    if method == "inner":
        common_index = series[0].index
        for s in series[1:]:
            common_index = common_index.intersection(s.index)
    else:
        common_index = series[0].index
        for s in series[1:]:
            common_index = common_index.union(s.index)
    
    return [s.reindex(common_index) for s in series]


def compute_return_period(
    data: pd.Series,
    values: list[float] | None = None,
    method: Literal["gumbel", "empirical"] = "empirical",
) -> pd.DataFrame:
    """
    Compute return periods for extreme values.
    
    Parameters
    ----------
    data : pd.Series
        Time series of extreme values
    values : list[float] | None
        Values for which to compute return periods
    method : str
        Estimation method
        
    Returns
    -------
    pd.DataFrame
        Return periods
    """
    if values is None:
        values = data.quantile([0.9, 0.95, 0.99]).tolist()
    
    n = len(data)
    
    if method == "empirical":
        results = []
        for v in values:
            exceedances = (data >= v).sum()
            prob = exceedances / n if n > 0 else 0
            return_period = 1 / prob if prob > 0 else np.inf
            results.append({
                "value": v,
                "exceedance_prob": prob,
                "return_period_years": return_period,
            })
        return pd.DataFrame(results)
    
    elif method == "gumbel":
        # Fit Gumbel distribution
        from scipy import stats
        
        params = stats.gumbel_r.fit(data)
        results = []
        for v in values:
            prob = 1 - stats.gumbel_r.cdf(v, *params)
            return_period = 1 / prob if prob > 0 else np.inf
            results.append({
                "value": v,
                "exceedance_prob": prob,
                "return_period_years": return_period,
            })
        return pd.DataFrame(results)
    
    raise ValueError(f"Unknown method: {method}")
