"""Regridding transforms for spatial data."""

from typing import Literal

import numpy as np
import xarray as xr

InterpMethod = Literal["bilinear", "nearest", "conservative"]


def regrid_to_target(
    source: xr.Dataset | xr.DataArray,
    target: xr.Dataset | xr.DataArray,
    method: InterpMethod = "bilinear",
) -> xr.Dataset | xr.DataArray:
    """
    Regrid source data to target grid.
    
    Parameters
    ----------
    source : xr.Dataset | xr.DataArray
        Source data to regrid
    target : xr.Dataset | xr.DataArray
        Target grid (uses x/y or lat/lon coordinates)
    method : InterpMethod
        Interpolation method
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Regridded data
    """
    # Determine coordinate names
    if "x" in target.dims and "y" in target.dims:
        x_coord, y_coord = "x", "y"
    elif "lon" in target.dims and "lat" in target.dims:
        x_coord, y_coord = "lon", "lat"
    else:
        raise ValueError("Target must have x/y or lon/lat dimensions")
    
    # Use xarray's built-in interpolation
    if method == "nearest":
        return source.interp(
            {x_coord: target[x_coord], y_coord: target[y_coord]},
            method="nearest",
        )
    else:
        return source.interp(
            {x_coord: target[x_coord], y_coord: target[y_coord]},
            method="linear",
        )


def regrid_to_resolution(
    data: xr.Dataset | xr.DataArray,
    resolution: float,
    method: InterpMethod = "bilinear",
) -> xr.Dataset | xr.DataArray:
    """
    Regrid data to specified resolution.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to regrid
    resolution : float
        Target resolution (same units as coordinates)
    method : InterpMethod
        Interpolation method
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Regridded data
    """
    # Determine coordinate names
    if "x" in data.dims and "y" in data.dims:
        x_coord, y_coord = "x", "y"
    elif "lon" in data.dims and "lat" in data.dims:
        x_coord, y_coord = "lon", "lat"
    else:
        raise ValueError("Data must have x/y or lon/lat dimensions")
    
    # Create new coordinates
    x_min, x_max = float(data[x_coord].min()), float(data[x_coord].max())
    y_min, y_max = float(data[y_coord].min()), float(data[y_coord].max())
    
    new_x = np.arange(x_min, x_max + resolution, resolution)
    new_y = np.arange(y_min, y_max + resolution, resolution)
    
    # Interpolate
    if method == "nearest":
        return data.interp({x_coord: new_x, y_coord: new_y}, method="nearest")
    else:
        return data.interp({x_coord: new_x, y_coord: new_y}, method="linear")


def coarsen_to_resolution(
    data: xr.Dataset | xr.DataArray,
    factor: int,
    method: Literal["mean", "sum", "min", "max"] = "mean",
) -> xr.Dataset | xr.DataArray:
    """
    Coarsen data by aggregation factor.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to coarsen
    factor : int
        Coarsening factor
    method : str
        Aggregation method
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Coarsened data
    """
    # Determine spatial dimensions
    if "x" in data.dims and "y" in data.dims:
        coarsen_dims = {"x": factor, "y": factor}
    elif "lon" in data.dims and "lat" in data.dims:
        coarsen_dims = {"lon": factor, "lat": factor}
    else:
        raise ValueError("Data must have x/y or lon/lat dimensions")
    
    coarsened = data.coarsen(coarsen_dims, boundary="trim")
    
    if method == "mean":
        return coarsened.mean()
    elif method == "sum":
        return coarsened.sum()
    elif method == "min":
        return coarsened.min()
    elif method == "max":
        return coarsened.max()
    else:
        raise ValueError(f"Unknown method: {method}")


def reproject_to_crs(
    data: xr.Dataset | xr.DataArray,
    target_crs: str,
    source_crs: str | None = None,
) -> xr.Dataset | xr.DataArray:
    """
    Reproject data to target CRS.
    
    Note: This is a placeholder - full reprojection requires rioxarray.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to reproject
    target_crs : str
        Target CRS (e.g., "EPSG:28992")
    source_crs : str | None
        Source CRS (if not in data attrs)
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Reprojected data
    """
    try:
        import rioxarray  # noqa: F401
        
        # Set CRS if not present
        if source_crs and not hasattr(data, "rio"):
            data = data.rio.write_crs(source_crs)
        
        return data.rio.reproject(target_crs)
    except ImportError:
        raise ImportError("rioxarray required for reprojection: pip install rioxarray")


def apply_mask(
    data: xr.Dataset | xr.DataArray,
    mask: xr.DataArray,
    mask_value: float = np.nan,
) -> xr.Dataset | xr.DataArray:
    """
    Apply spatial mask to data.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to mask
    mask : xr.DataArray
        Boolean mask (True = keep)
    mask_value : float
        Value for masked areas
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Masked data
    """
    return data.where(mask, mask_value)


def clip_to_bounds(
    data: xr.Dataset | xr.DataArray,
    bounds: tuple[float, float, float, float],
) -> xr.Dataset | xr.DataArray:
    """
    Clip data to bounding box.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to clip
    bounds : tuple
        Bounding box (xmin, ymin, xmax, ymax)
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Clipped data
    """
    xmin, ymin, xmax, ymax = bounds
    
    # Determine coordinate names
    if "x" in data.dims and "y" in data.dims:
        x_coord, y_coord = "x", "y"
    elif "lon" in data.dims and "lat" in data.dims:
        x_coord, y_coord = "lon", "lat"
    else:
        raise ValueError("Data must have x/y or lon/lat dimensions")
    
    return data.sel({
        x_coord: slice(xmin, xmax),
        y_coord: slice(ymin, ymax),
    })


# Netherlands bounding box in RD New (EPSG:28992)
NL_BOUNDS_RD = (10000, 300000, 280000, 625000)

# Netherlands bounding box in WGS84 (EPSG:4326)
NL_BOUNDS_WGS84 = (3.31, 50.75, 7.21, 53.47)


def clip_to_netherlands(
    data: xr.Dataset | xr.DataArray,
    crs: Literal["RD", "WGS84"] = "RD",
) -> xr.Dataset | xr.DataArray:
    """
    Clip data to Netherlands extent.
    
    Parameters
    ----------
    data : xr.Dataset | xr.DataArray
        Data to clip
    crs : str
        Coordinate system ("RD" or "WGS84")
        
    Returns
    -------
    xr.Dataset | xr.DataArray
        Clipped data
    """
    bounds = NL_BOUNDS_RD if crs == "RD" else NL_BOUNDS_WGS84
    return clip_to_bounds(data, bounds)
