#!/usr/bin/env python3
"""
Dataset 1: ERA5 Single Levels
Role: R/C (Runtime driver / Calibration)
Module: CLIM (direct)
Outputs driven: t_mean, precip_total, heatwave_days, rx1day/rx5day, windiness, stagnation_days
Cascades to: WATER, AGRI, HEALTH, AIR

Source: Copernicus Climate Data Store
URL: https://cds.climate.copernicus.eu/cdsapp#!/dataset/reanalysis-era5-single-levels
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cds_client import CDSClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download, validate_netcdf_variables

logger = logging.getLogger(__name__)

DATASET_ID = "01"
DATASET_NAME = "era5_single_levels"
DOMAIN = "climate"

# Variables needed for climate indicators
VARIABLES_TEMPERATURE = [
    "2m_temperature",
    "2m_dewpoint_temperature",
    "maximum_2m_temperature_since_previous_post_processing",
    "minimum_2m_temperature_since_previous_post_processing",
]

VARIABLES_PRECIPITATION = [
    "total_precipitation",
    "large_scale_precipitation",
    "convective_precipitation",
]

VARIABLES_WIND = [
    "10m_u_component_of_wind",
    "10m_v_component_of_wind",
    "100m_u_component_of_wind",
    "100m_v_component_of_wind",
]

VARIABLES_RADIATION = [
    "surface_solar_radiation_downwards",
    "surface_net_solar_radiation",
    "surface_thermal_radiation_downwards",
]

VARIABLES_OTHER = [
    "surface_pressure",
    "mean_sea_level_pressure",
    "boundary_layer_height",  # For stagnation days
]

ALL_VARIABLES = (
    VARIABLES_TEMPERATURE
    + VARIABLES_PRECIPITATION
    + VARIABLES_WIND
    + VARIABLES_RADIATION
    + VARIABLES_OTHER
)


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    variables: Optional[List[str]] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract ERA5 single levels data for Netherlands.
    
    Args:
        years: Years to download (default: 1990-2024)
        output_dir: Output directory (default: data/raw/climate/era5_single_levels)
        variables: Variables to download (default: all needed for CLIM module)
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(1990, 2025))
    variables = variables or ALL_VARIABLES
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting ERA5 single levels for {len(years)} years")
    
    client = CDSClient()
    if not client.available:
        logger.error("CDS API not configured. Set up ~/.cdsapirc with your credentials.")
        logger.info("Get credentials at: https://cds.climate.copernicus.eu/api-how-to")
        return []
    
    downloaded = []
    
    for year in years:
        output_file = output_dir / f"era5_single_levels_nl_{year}.nc"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {year} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading ERA5 single levels for {year}...")
            client.retrieve_era5_single_levels(
                variables=variables,
                years=[year],
                months=list(range(1, 13)),
                output_path=output_file,
                time_resolution="daily",
            )
            
            if validate_download(output_file, min_size_bytes=1000000):
                downloaded.append(output_file)
                logger.info(f"Successfully downloaded {output_file.name}")
            else:
                logger.error(f"Validation failed for {output_file}")
                
        except Exception as e:
            logger.error(f"Failed to download ERA5 for {year}: {e}")
    
    logger.info(f"Extracted {len(downloaded)} ERA5 files")
    return downloaded


def validate(output_dir: Optional[Path] = None) -> bool:
    """Validate downloaded ERA5 data."""
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    
    required_vars = ["t2m", "tp"]  # Standard ERA5 short names
    
    files = list(output_dir.glob("era5_single_levels_nl_*.nc"))
    if not files:
        logger.error(f"No ERA5 files found in {output_dir}")
        return False
    
    all_valid = True
    for f in files:
        if not validate_download(f, min_size_bytes=1000000, expected_format="nc"):
            all_valid = False
    
    return all_valid


if __name__ == "__main__":
    import argparse
    
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract ERA5 single levels data")
    parser.add_argument("--years", nargs="+", type=int, help="Years to download")
    parser.add_argument("--output-dir", type=Path, help="Output directory")
    parser.add_argument("--force", action="store_true", help="Re-download existing files")
    parser.add_argument("--validate-only", action="store_true", help="Only validate existing files")
    
    args = parser.parse_args()
    
    if args.validate_only:
        valid = validate(args.output_dir)
        exit(0 if valid else 1)
    else:
        files = extract(
            years=args.years,
            output_dir=args.output_dir,
            force=args.force,
        )
        print(f"Downloaded {len(files)} files")
