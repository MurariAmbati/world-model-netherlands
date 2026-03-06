"""BRO (Basisregistratie Ondergrond) data loader.

Loads Dutch subsurface data including groundwater levels (GLD),
soil data (BHR), and geotechnical data.
"""

from pathlib import Path

import pandas as pd


def load_gld_parquet(path: Path) -> pd.DataFrame:
    """
    Load groundwater level data from parquet.
    
    Parameters
    ----------
    path : Path
        Path to parquet file
        
    Returns
    -------
    pd.DataFrame
        Groundwater level measurements
    """
    return pd.read_parquet(path)


def load_gld_csv(path: Path) -> pd.DataFrame:
    """
    Load groundwater level data from CSV.
    
    Parameters
    ----------
    path : Path
        Path to CSV file
        
    Returns
    -------
    pd.DataFrame
        Groundwater level data
    """
    df = pd.read_csv(path)
    
    # Parse date columns
    date_cols = ["observation_date", "MEETDATUM", "datum"]
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col])
            df = df.set_index(col)
            break
    
    return df


def compute_groundwater_stats(
    df: pd.DataFrame,
    value_col: str = "groundwater_level_m",
) -> pd.DataFrame:
    """
    Compute groundwater level statistics per year.
    
    Parameters
    ----------
    df : pd.DataFrame
        Groundwater data with datetime index
    value_col : str
        Column with groundwater level
        
    Returns
    -------
    pd.DataFrame
        Annual statistics
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    return df.groupby(df.index.year)[value_col].agg([
        ("mean", "mean"),
        ("min", "min"),
        ("max", "max"),
        ("range", lambda x: x.max() - x.min()),
        ("gvg", lambda x: _compute_gvg(x)),  # Gemiddelde Voorjaarsgrondwaterstand
        ("glg", lambda x: _compute_glg(x)),  # Gemiddelde Laagste Grondwaterstand
        ("ghg", lambda x: _compute_ghg(x)),  # Gemiddelde Hoogste Grondwaterstand
    ])


def _compute_gvg(series: pd.Series) -> float:
    """
    Compute GVG (spring groundwater level).
    
    Average of levels on 14 March, 28 March, and 14 April.
    """
    if not isinstance(series.index, pd.DatetimeIndex):
        return float("nan")
    
    # Get spring measurements
    spring_mask = (
        ((series.index.month == 3) & (series.index.day >= 14)) |
        ((series.index.month == 4) & (series.index.day <= 14))
    )
    spring_data = series[spring_mask]
    
    return spring_data.mean() if len(spring_data) > 0 else float("nan")


def _compute_glg(series: pd.Series) -> float:
    """
    Compute GLG (average lowest groundwater level).
    
    Average of the 3 lowest levels per year.
    """
    if len(series) < 3:
        return float("nan")
    
    return series.nsmallest(3).mean()


def _compute_ghg(series: pd.Series) -> float:
    """
    Compute GHG (average highest groundwater level).
    
    Average of the 3 highest levels per year.
    """
    if len(series) < 3:
        return float("nan")
    
    return series.nlargest(3).mean()


def compute_drought_indicator(
    df: pd.DataFrame,
    value_col: str = "groundwater_level_m",
    threshold_percentile: float = 10.0,
) -> pd.Series:
    """
    Compute groundwater drought indicator.
    
    Parameters
    ----------
    df : pd.DataFrame
        Groundwater level data
    value_col : str
        Level column
    threshold_percentile : float
        Percentile for drought threshold
        
    Returns
    -------
    pd.Series
        Days below drought threshold per year
    """
    if not isinstance(df.index, pd.DatetimeIndex):
        df = df.copy()
        df.index = pd.to_datetime(df.index)
    
    threshold = df[value_col].quantile(threshold_percentile / 100)
    below = df[value_col] < threshold
    
    return below.groupby(below.index.year).sum().rename("gw_drought_days")


def compute_subsidence_risk(
    glg_df: pd.DataFrame,
    soil_type: str = "peat",
) -> pd.DataFrame:
    """
    Estimate subsidence risk based on groundwater regime.
    
    Parameters
    ----------
    glg_df : pd.DataFrame
        Groundwater statistics with GLG
    soil_type : str
        Soil type (peat, clay, sand)
        
    Returns
    -------
    pd.DataFrame
        Subsidence risk indicators
    """
    # Subsidence rates by soil type and GLG depth (simplified)
    # mm/year per 10cm GLG below surface
    subsidence_rates = {
        "peat": 10.0,  # High subsidence in peat
        "clay": 2.0,   # Moderate in clay
        "sand": 0.5,   # Low in sand
    }
    
    rate = subsidence_rates.get(soil_type.lower(), 1.0)
    
    result = glg_df.copy()
    
    if "glg" in result.columns:
        # Assume GLG is in meters below surface (negative = below)
        result["subsidence_mm_yr"] = abs(result["glg"]) * 10 * rate
    else:
        result["subsidence_mm_yr"] = float("nan")
    
    return result


def aggregate_to_zones(
    gw_df: pd.DataFrame,
    zone_col: str = "zone_id",
) -> pd.DataFrame:
    """
    Aggregate groundwater data to spatial zones.
    
    Parameters
    ----------
    gw_df : pd.DataFrame
        Groundwater data with zone column
    zone_col : str
        Zone ID column
        
    Returns
    -------
    pd.DataFrame
        Zone-aggregated statistics
    """
    numeric_cols = gw_df.select_dtypes(include=["number"]).columns
    
    return gw_df.groupby(zone_col)[numeric_cols].agg(["mean", "min", "max", "std"])


def load_soil_map(path: Path) -> pd.DataFrame:
    """
    Load soil map data.
    
    Parameters
    ----------
    path : Path
        Path to soil map file
        
    Returns
    -------
    pd.DataFrame
        Soil type data
    """
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    else:
        return pd.read_csv(path)


def classify_soil_vulnerability(
    soil_df: pd.DataFrame,
    soil_type_col: str = "soil_type",
) -> pd.DataFrame:
    """
    Classify soil vulnerability to climate change.
    
    Parameters
    ----------
    soil_df : pd.DataFrame
        Soil data
    soil_type_col : str
        Soil type column
        
    Returns
    -------
    pd.DataFrame
        Soil with vulnerability classification
    """
    vulnerability_map = {
        "peat": "very_high",
        "veen": "very_high",
        "clay": "moderate",
        "klei": "moderate",
        "sand": "low",
        "zand": "low",
        "loess": "moderate",
        "loss": "moderate",
    }
    
    result = soil_df.copy()
    result["vulnerability"] = result[soil_type_col].str.lower().map(vulnerability_map)
    result["vulnerability"] = result["vulnerability"].fillna("unknown")
    
    return result
