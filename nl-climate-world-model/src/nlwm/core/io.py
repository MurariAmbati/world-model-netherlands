"""I/O utilities for reading and writing model data."""

from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd
import xarray as xr


def read_parquet(path: Path) -> pd.DataFrame:
    """Read parquet file."""
    return pd.read_parquet(path)


def write_parquet(df: pd.DataFrame, path: Path) -> None:
    """Write DataFrame to parquet."""
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)


def read_zarr(path: Path) -> xr.Dataset:
    """Read Zarr store."""
    return xr.open_zarr(path)


def write_zarr(ds: xr.Dataset, path: Path, mode: str = "w") -> None:
    """Write Dataset to Zarr."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ds.to_zarr(path, mode=mode)


def read_geopackage(path: Path, layer: str | None = None) -> gpd.GeoDataFrame:
    """Read GeoPackage file."""
    return gpd.read_file(path, layer=layer)


def write_geopackage(gdf: gpd.GeoDataFrame, path: Path, layer: str = "data") -> None:
    """Write GeoDataFrame to GeoPackage."""
    path.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_file(path, driver="GPKG", layer=layer)


def read_netcdf(path: Path) -> xr.Dataset:
    """Read NetCDF file."""
    return xr.open_dataset(path)


def write_netcdf(ds: xr.Dataset, path: Path) -> None:
    """Write Dataset to NetCDF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ds.to_netcdf(path)


def save_run_outputs(
    output_dir: Path,
    indicators: pd.DataFrame,
    grids: dict[str, xr.DataArray] | None = None,
    vectors: dict[str, gpd.GeoDataFrame] | None = None,
    config: dict[str, Any] | None = None,
) -> None:
    """
    Save complete run outputs.
    
    Parameters
    ----------
    output_dir : Path
        Output directory
    indicators : pd.DataFrame
        Indicator time series
    grids : dict, optional
        Grid layers
    vectors : dict, optional
        Vector layers
    config : dict, optional
        Configuration to save
    """
    import json
    import yaml
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save indicators
    write_parquet(indicators, output_dir / "indicators.parquet")
    indicators.to_csv(output_dir / "indicators.csv")
    
    # Save grids
    if grids:
        grids_dir = output_dir / "maps"
        grids_dir.mkdir(exist_ok=True)
        for name, data in grids.items():
            ds = xr.Dataset({name: data})
            write_zarr(ds, grids_dir / f"{name}.zarr")
    
    # Save vectors
    if vectors:
        maps_dir = output_dir / "maps"
        maps_dir.mkdir(exist_ok=True)
        for name, gdf in vectors.items():
            write_geopackage(gdf, maps_dir / f"{name}.gpkg")
    
    # Save config
    if config:
        with open(output_dir / "config_resolved.yaml", "w") as f:
            yaml.dump(config, f, default_flow_style=False)
