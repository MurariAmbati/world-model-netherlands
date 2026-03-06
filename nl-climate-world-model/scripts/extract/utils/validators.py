"""
Data validation utilities for downloaded datasets.
"""
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd

logger = logging.getLogger(__name__)


def validate_download(
    filepath: Path,
    min_size_bytes: int = 100,
    expected_format: Optional[str] = None,
) -> bool:
    """
    Validate a downloaded file.
    
    Args:
        filepath: Path to file
        min_size_bytes: Minimum expected file size
        expected_format: Expected file format/extension
        
    Returns:
        True if valid
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        logger.error(f"File does not exist: {filepath}")
        return False
    
    size = filepath.stat().st_size
    if size < min_size_bytes:
        logger.error(f"File too small ({size} bytes): {filepath}")
        return False
    
    if expected_format:
        if not filepath.suffix.lower() == f".{expected_format.lower()}":
            logger.warning(f"Unexpected format: {filepath.suffix} (expected .{expected_format})")
    
    logger.info(f"Validated: {filepath} ({size:,} bytes)")
    return True


def check_file_integrity(filepath: Path) -> Dict[str, Any]:
    """
    Check file integrity and return metadata.
    
    Args:
        filepath: Path to file
        
    Returns:
        Dict with file metadata
    """
    filepath = Path(filepath)
    
    result = {
        "path": str(filepath),
        "exists": filepath.exists(),
        "size_bytes": 0,
        "format": filepath.suffix.lower(),
        "valid": False,
        "error": None,
    }
    
    if not filepath.exists():
        result["error"] = "File not found"
        return result
    
    result["size_bytes"] = filepath.stat().st_size
    
    # Format-specific checks
    try:
        suffix = filepath.suffix.lower()
        
        if suffix == ".csv":
            df = pd.read_csv(filepath, nrows=5)
            result["columns"] = list(df.columns)
            result["valid"] = True
            
        elif suffix == ".parquet":
            df = pd.read_parquet(filepath)
            result["columns"] = list(df.columns)
            result["rows"] = len(df)
            result["valid"] = True
            
        elif suffix in [".nc", ".nc4"]:
            try:
                import xarray as xr
                ds = xr.open_dataset(filepath)
                result["variables"] = list(ds.data_vars)
                result["dimensions"] = dict(ds.dims)
                result["valid"] = True
                ds.close()
            except ImportError:
                result["valid"] = result["size_bytes"] > 0
                
        elif suffix in [".tif", ".tiff"]:
            try:
                import rasterio
                with rasterio.open(filepath) as src:
                    result["crs"] = str(src.crs)
                    result["shape"] = src.shape
                    result["bounds"] = list(src.bounds)
                    result["valid"] = True
            except ImportError:
                result["valid"] = result["size_bytes"] > 0
                
        elif suffix in [".gpkg", ".shp", ".geojson"]:
            try:
                import geopandas as gpd
                gdf = gpd.read_file(filepath, rows=1)
                result["crs"] = str(gdf.crs)
                result["geometry_type"] = gdf.geometry.type.iloc[0] if len(gdf) > 0 else None
                result["valid"] = True
            except ImportError:
                result["valid"] = result["size_bytes"] > 0
                
        elif suffix == ".json":
            import json
            with open(filepath) as f:
                data = json.load(f)
            result["keys"] = list(data.keys()) if isinstance(data, dict) else f"list[{len(data)}]"
            result["valid"] = True
            
        else:
            # Generic check
            result["valid"] = result["size_bytes"] > 0
            
    except Exception as e:
        result["error"] = str(e)
        result["valid"] = False
    
    return result


def validate_netcdf_variables(
    filepath: Path,
    required_variables: List[str],
) -> bool:
    """Check that NetCDF file contains required variables."""
    try:
        import xarray as xr
        ds = xr.open_dataset(filepath)
        available = set(ds.data_vars)
        ds.close()
        
        missing = set(required_variables) - available
        if missing:
            logger.error(f"Missing variables in {filepath}: {missing}")
            return False
        return True
    except Exception as e:
        logger.error(f"Failed to validate NetCDF {filepath}: {e}")
        return False


def validate_csv_columns(
    filepath: Path,
    required_columns: List[str],
) -> bool:
    """Check that CSV file contains required columns."""
    try:
        df = pd.read_csv(filepath, nrows=0)
        available = set(df.columns)
        
        missing = set(required_columns) - available
        if missing:
            logger.error(f"Missing columns in {filepath}: {missing}")
            return False
        return True
    except Exception as e:
        logger.error(f"Failed to validate CSV {filepath}: {e}")
        return False
