#!/usr/bin/env python
"""Fetch CAMS European Air Quality data."""

import logging
from pathlib import Path

import cdsapi

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_cams(
    output_path: Path,
    year: int,
    variables: list[str],
    bbox: list[float],
) -> None:
    """
    Fetch CAMS European air quality reanalysis data.
    
    Parameters
    ----------
    output_path : Path
        Output NetCDF file path
    year : int
        Year to fetch
    variables : list[str]
        ADS variable names
    bbox : list[float]
        Bounding box [west, south, east, north]
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    client = cdsapi.Client(url="https://ads.atmosphere.copernicus.eu/api/v2")
    
    request = {
        "model": "ensemble",
        "date": f"{year}-01-01/{year}-12-31",
        "format": "netcdf",
        "variable": variables,
        "type": "validated_reanalysis",
        "time": ["00:00", "06:00", "12:00", "18:00"],
        "level": "0",
        "area": [bbox[3], bbox[0], bbox[1], bbox[2]],  # N, W, S, E
    }
    
    logger.info(f"Fetching CAMS data for {year}")
    
    client.retrieve(
        "cams-europe-air-quality-reanalyses",
        request,
        str(output_path)
    )
    
    logger.info(f"Saved to {output_path}")


if __name__ == "__main__":
    if "snakemake" in dir():
        fetch_cams(
            output_path=Path(snakemake.output[0]),
            year=int(snakemake.params.year),
            variables=snakemake.params.variables,
            bbox=snakemake.params.bbox,
        )
    else:
        import argparse
        
        parser = argparse.ArgumentParser(description="Fetch CAMS data")
        parser.add_argument("--output", type=Path, required=True)
        parser.add_argument("--year", type=int, required=True)
        parser.add_argument("--variables", nargs="+", default=[
            "particulate_matter_2.5um", "particulate_matter_10um"
        ])
        parser.add_argument("--bbox", nargs=4, type=float,
                            default=[3.0, 50.5, 8.0, 54.0])
        
        args = parser.parse_args()
        fetch_cams(args.output, args.year, args.variables, args.bbox)
