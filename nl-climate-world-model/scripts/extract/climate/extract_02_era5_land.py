#!/usr/bin/env python3
"""
Dataset 2: ERA5-Land
Role: R/C (Runtime driver / Calibration)
Module: CLIM (direct)
Outputs driven: drought_index (via improved land moisture/evap proxies)
Cascades to: WATER, AGRI, GW

Source: Copernicus Climate Data Store
URL: https://cds.climate.copernicus.eu/cdsapp#!/dataset/reanalysis-era5-land
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cds_client import CDSClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "02"
DATASET_NAME = "era5_land"
DOMAIN = "climate"

# Variables for land surface / drought analysis
VARIABLES = [
    "2m_temperature",
    "skin_temperature",
    "soil_temperature_level_1",
    "soil_temperature_level_2",
    "volumetric_soil_water_layer_1",
    "volumetric_soil_water_layer_2",
    "volumetric_soil_water_layer_3",
    "volumetric_soil_water_layer_4",
    "total_evaporation",
    "potential_evaporation",
    "evaporation_from_vegetation_transpiration",
    "total_precipitation",
    "runoff",
    "sub_surface_runoff",
    "snow_depth_water_equivalent",
    "leaf_area_index_low_vegetation",
    "leaf_area_index_high_vegetation",
]


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract ERA5-Land data for Netherlands.
    
    Higher resolution (9km vs 31km) land surface data for improved
    soil moisture, evapotranspiration, and drought index calculation.
    
    Args:
        years: Years to download (default: 2000-2024)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(2000, 2025))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting ERA5-Land for {len(years)} years")
    
    client = CDSClient()
    if not client.available:
        logger.error("CDS API not configured")
        return []
    
    downloaded = []
    
    for year in years:
        output_file = output_dir / f"era5_land_nl_{year}.nc"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {year} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading ERA5-Land for {year}...")
            client.retrieve_era5_land(
                variables=VARIABLES,
                years=[year],
                months=list(range(1, 13)),
                output_path=output_file,
            )
            
            if validate_download(output_file, min_size_bytes=500000):
                downloaded.append(output_file)
                
        except Exception as e:
            logger.error(f"Failed to download ERA5-Land for {year}: {e}")
    
    return downloaded


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract ERA5-Land data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
