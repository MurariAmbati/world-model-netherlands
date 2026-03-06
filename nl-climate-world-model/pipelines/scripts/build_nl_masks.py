#!/usr/bin/env python
"""Build Netherlands mask grids at model resolution."""

import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import xarray as xr
import rasterio
from rasterio import features
from affine import Affine

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Netherlands bounding box in RD New (EPSG:28992)
NL_BOUNDS_RD = {
    "west": 0,
    "east": 280000,
    "south": 300000,
    "north": 625000,
}


def build_nl_mask(
    admin_path: Path,
    output_path: Path,
    resolution_m: int = 1000,
    crs: str = "EPSG:28992",
) -> None:
    """
    Build Netherlands mask grid.
    
    Parameters
    ----------
    admin_path : Path
        Path to admin boundary GeoPackage
    output_path : Path
        Output Zarr directory
    resolution_m : int
        Grid resolution in meters
    crs : str
        Coordinate reference system
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Load Netherlands boundary
    logger.info(f"Loading boundary from {admin_path}")
    gdf = gpd.read_file(admin_path)
    gdf = gdf.to_crs(crs)
    
    # Get bounds
    bounds = gdf.total_bounds  # [minx, miny, maxx, maxy]
    
    # Create grid
    width = int((bounds[2] - bounds[0]) / resolution_m)
    height = int((bounds[3] - bounds[1]) / resolution_m)
    
    logger.info(f"Creating grid: {width} x {height} @ {resolution_m}m")
    
    # Create transform
    transform = Affine.translation(bounds[0], bounds[3]) * Affine.scale(
        resolution_m, -resolution_m
    )
    
    # Rasterize geometry
    mask = features.rasterize(
        [(geom, 1) for geom in gdf.geometry],
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype=np.uint8,
    )
    
    # Create coordinates
    x = np.arange(bounds[0] + resolution_m / 2, bounds[2], resolution_m)
    y = np.arange(bounds[3] - resolution_m / 2, bounds[1], -resolution_m)
    
    # Create xarray DataArray
    da = xr.DataArray(
        mask,
        dims=["y", "x"],
        coords={"y": y, "x": x},
        name="mask",
        attrs={
            "crs": crs,
            "resolution_m": resolution_m,
            "description": "Netherlands land mask (1=land, 0=outside)",
        },
    )
    
    # Create Dataset
    ds = xr.Dataset({"mask": da})
    ds.attrs["crs"] = crs
    ds.attrs["resolution_m"] = resolution_m
    
    # Save to Zarr
    ds.to_zarr(output_path, mode="w")
    logger.info(f"Saved mask to {output_path}")
    logger.info(f"Land cells: {mask.sum()}, Total cells: {mask.size}")


if __name__ == "__main__":
    if "snakemake" in dir():
        build_nl_mask(
            admin_path=Path(snakemake.input.admin),
            output_path=Path(snakemake.output[0]),
        )
    else:
        import argparse
        
        parser = argparse.ArgumentParser(description="Build NL mask")
        parser.add_argument("--admin", type=Path, required=True)
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--resolution", type=int, default=1000)
        
        args = parser.parse_args()
        build_nl_mask(args.admin, args.output, args.resolution)
