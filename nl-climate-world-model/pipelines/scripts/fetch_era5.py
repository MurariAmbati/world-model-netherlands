#!/usr/bin/env python
"""Fetch ERA5 data from Copernicus Climate Data Store."""

import logging
from pathlib import Path

import cdsapi

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_era5(
    output_path: Path,
    year: int,
    variables: list[str],
    bbox: list[float],
    months: list[int] | None = None,
) -> None:
    """
    Fetch ERA5 single levels data for a given year and region.
    
    Parameters
    ----------
    output_path : Path
        Output NetCDF file path
    year : int
        Year to fetch
    variables : list[str]
        CDS variable names
    bbox : list[float]
        Bounding box [west, south, east, north]
    months : list[int], optional
        Months to fetch (default: all)
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    if months is None:
        months = list(range(1, 13))
    
    client = cdsapi.Client()
    
    request = {
        "product_type": "reanalysis",
        "format": "netcdf",
        "variable": variables,
        "year": str(year),
        "month": [f"{m:02d}" for m in months],
        "day": [f"{d:02d}" for d in range(1, 32)],
        "time": [f"{h:02d}:00" for h in range(0, 24, 6)],  # 6-hourly
        "area": [bbox[3], bbox[0], bbox[1], bbox[2]],  # N, W, S, E
    }
    
    logger.info(f"Fetching ERA5 data for {year}")
    logger.info(f"Variables: {variables}")
    logger.info(f"Bounding box: {bbox}")
    
    client.retrieve(
        "reanalysis-era5-single-levels",
        request,
        str(output_path)
    )
    
    logger.info(f"Saved to {output_path}")


if __name__ == "__main__":
    # Snakemake integration
    if "snakemake" in dir():
        fetch_era5(
            output_path=Path(snakemake.output[0]),
            year=int(snakemake.params.year),
            variables=snakemake.params.variables,
            bbox=snakemake.params.bbox,
        )
    else:
        # CLI usage
        import argparse
        
        parser = argparse.ArgumentParser(description="Fetch ERA5 data")
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--year", type=int, required=True)
        parser.add_argument("--variables", nargs="+", default=[
            "2m_temperature", "total_precipitation"
        ])
        parser.add_argument("--bbox", nargs=4, type=float, 
                            default=[3.0, 50.5, 8.0, 54.0])
        
        args = parser.parse_args()
        fetch_era5(args.output, args.year, args.variables, args.bbox)
