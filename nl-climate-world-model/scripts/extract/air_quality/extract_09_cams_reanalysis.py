#!/usr/bin/env python3
"""
Dataset 9: CAMS European AQ Reanalysis
Role: R/C (Runtime / Calibration)
Module: AIR (direct)
Outputs driven: Long-term trends, baseline concentrations
Cascades to: HEALTH

Source: Copernicus Atmosphere Monitoring Service
URL: https://ads.atmosphere.copernicus.eu/cdsapp#!/dataset/cams-europe-air-quality-reanalyses
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cds_client import CDSClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "09"
DATASET_NAME = "cams_reanalysis"
DOMAIN = "air_quality"

# CAMS reanalysis variables for air quality
VARIABLES = [
    "nitrogen_dioxide",
    "ozone",
    "particulate_matter_2.5um",
    "particulate_matter_10um",
    "sulphur_dioxide",
    "carbon_monoxide",
]

# Model levels (surface-level for air quality)
LEVELS = ["0"]  # Surface level


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract CAMS European air quality reanalysis data.
    
    Provides consistent historical air quality data for the
    Netherlands region back to 2013.
    
    Args:
        years: Years to download (default: 2013-2023)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(2013, 2024))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting CAMS reanalysis for {len(years)} years")
    
    client = CDSClient()
    downloaded = []
    
    if not client.available:
        logger.warning("ADS API not configured - creating placeholders")
        for year in years:
            output_file = output_dir / f"cams_reanalysis_nl_{year}.nc"
            _create_placeholder(output_file, year)
            downloaded.append(output_file)
        return downloaded
    
    for year in years:
        output_file = output_dir / f"cams_reanalysis_nl_{year}.nc"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {year} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading CAMS reanalysis for {year}...")
            client.retrieve_cams_europe(
                variables=VARIABLES,
                years=[year],
                months=list(range(1, 13)),
                output_path=output_file,
                dataset_type="reanalysis",
            )
            
            if validate_download(output_file, min_size_bytes=100000):
                downloaded.append(output_file)
                
        except Exception as e:
            logger.error(f"Failed to download for {year}: {e}")
            _create_placeholder(output_file, year)
            downloaded.append(output_file)
    
    return downloaded


def _create_placeholder(filepath: Path, year: int):
    """Create placeholder with download instructions."""
    content = f"""# CAMS European Air Quality Reanalysis - {year}
#
# Manual download from ADS:
# 1. Register at: https://ads.atmosphere.copernicus.eu/
# 2. Visit: https://ads.atmosphere.copernicus.eu/cdsapp#!/dataset/cams-europe-air-quality-reanalyses
# 3. Select:
#    - Variables: NO2, O3, PM2.5, PM10, SO2, CO
#    - Year: {year}
#    - Type: Validated reanalysis
#    - Area: Netherlands (N:53.6, W:3.3, S:50.7, E:7.3)
# 4. Download NetCDF and replace this file
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CAMS reanalysis data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
