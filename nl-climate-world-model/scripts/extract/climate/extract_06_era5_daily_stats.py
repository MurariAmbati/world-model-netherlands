#!/usr/bin/env python3
"""
Dataset 6: ERA5 Daily Statistics / Climatology Product
Role: R/C (Runtime / Calibration)
Module: CLIM
Outputs driven: Faster baseline index build (hot days, wet days)

Source: Copernicus Climate Data Store - ERA5 daily statistics
URL: https://cds.climate.copernicus.eu/cdsapp#!/dataset/derived-era5-single-levels-daily-statistics
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cds_client import CDSClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "06"
DATASET_NAME = "era5_daily_stats"
DOMAIN = "climate"

# Pre-computed daily statistics for faster processing
STATISTICS = [
    "daily_mean",
    "daily_maximum",
    "daily_minimum",
]

VARIABLES = [
    "2m_temperature",
    "total_precipitation",
    "10m_wind_speed",
    "surface_solar_radiation_downwards",
]


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract ERA5 pre-computed daily statistics.
    
    This product provides daily min/max/mean values pre-computed,
    speeding up climate index calculations.
    
    Args:
        years: Years to download (default: 1990-2024)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(1990, 2025))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting ERA5 daily statistics for {len(years)} years")
    
    client = CDSClient()
    downloaded = []
    
    if not client.available:
        logger.warning("CDS API not configured - creating placeholders")
        for year in years:
            output_file = output_dir / f"era5_daily_stats_nl_{year}.nc"
            _create_placeholder(output_file, year)
            downloaded.append(output_file)
        return downloaded
    
    for year in years:
        output_file = output_dir / f"era5_daily_stats_nl_{year}.nc"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {year} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading ERA5 daily stats for {year}...")
            
            # Use derived dataset
            request = {
                "product_type": "reanalysis",
                "variable": VARIABLES,
                "year": str(year),
                "month": [f"{m:02d}" for m in range(1, 13)],
                "day": [f"{d:02d}" for d in range(1, 32)],
                "daily_statistic": STATISTICS,
                "time_zone": "utc+01:00",  # Netherlands timezone
                "area": [53.6, 3.3, 50.7, 7.3],  # NL bounding box
                "format": "netcdf",
            }
            
            client.client.retrieve(
                "derived-era5-single-levels-daily-statistics",
                request,
                str(output_file),
            )
            
            if validate_download(output_file, min_size_bytes=100000):
                downloaded.append(output_file)
                
        except Exception as e:
            logger.error(f"Failed to download for {year}: {e}")
            _create_placeholder(output_file, year)
            downloaded.append(output_file)
    
    return downloaded


def _create_placeholder(filepath: Path, year: int):
    """Create placeholder with instructions."""
    content = f"""# ERA5 Daily Statistics - {year}
#
# Manual download from CDS:
# 1. Visit: https://cds.climate.copernicus.eu/cdsapp#!/dataset/derived-era5-single-levels-daily-statistics
# 2. Select variables: 2m temperature, total precipitation, etc.
# 3. Select daily statistics: mean, maximum, minimum
# 4. Select area: Netherlands (N:53.6, W:3.3, S:50.7, E:7.3)
# 5. Download NetCDF and replace this file
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract ERA5 daily statistics")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
