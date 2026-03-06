#!/usr/bin/env python3
"""
Dataset 10: CAMS European AQ Forecast
Role: R (Runtime - near-real-time driver)
Module: AIR (direct)
Outputs driven: Daily exceedance warnings, operational output
Cascades to: HEALTH, GOV

Source: Copernicus Atmosphere Monitoring Service
URL: https://ads.atmosphere.copernicus.eu/cdsapp#!/dataset/cams-europe-air-quality-forecasts
"""
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional

from ..utils.cds_client import CDSClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "10"
DATASET_NAME = "cams_forecast"
DOMAIN = "air_quality"

VARIABLES = [
    "nitrogen_dioxide",
    "ozone",
    "particulate_matter_2.5um",
    "particulate_matter_10um",
]

# Forecast lead times (hours)
LEADTIMES = [0, 24, 48, 72, 96]


def extract(
    n_days: int = 7,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract recent CAMS air quality forecast data.
    
    Downloads forecast data for recent days (rolling window).
    
    Args:
        n_days: Number of days to download (default: 7)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    today = datetime.now().date()
    dates = [today - timedelta(days=i) for i in range(n_days)]
    
    logger.info(f"Extracting CAMS forecasts for {n_days} recent days")
    
    client = CDSClient()
    downloaded = []
    
    if not client.available:
        logger.warning("ADS API not configured - creating placeholders")
        for date in dates:
            output_file = output_dir / f"cams_forecast_nl_{date.isoformat()}.nc"
            _create_placeholder(output_file, date)
            downloaded.append(output_file)
        return downloaded
    
    for date in dates:
        output_file = output_dir / f"cams_forecast_nl_{date.isoformat()}.nc"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {date} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading CAMS forecast for {date}...")
            
            request = {
                "variable": VARIABLES,
                "model": "ensemble",
                "date": date.isoformat(),
                "type": "forecast",
                "time": "00:00",
                "leadtime_hour": LEADTIMES,
                "level": "0",
                "area": [53.6, 3.3, 50.7, 7.3],  # NL bbox
                "format": "netcdf",
            }
            
            client.client.retrieve(
                "cams-europe-air-quality-forecasts",
                request,
                str(output_file),
            )
            
            if validate_download(output_file, min_size_bytes=10000):
                downloaded.append(output_file)
                
        except Exception as e:
            logger.error(f"Failed to download forecast for {date}: {e}")
            _create_placeholder(output_file, date)
            downloaded.append(output_file)
    
    return downloaded


def _create_placeholder(filepath: Path, date):
    """Create placeholder with download instructions."""
    content = f"""# CAMS European Air Quality Forecast - {date}
#
# Manual download from ADS:
# 1. Visit: https://ads.atmosphere.copernicus.eu/cdsapp#!/dataset/cams-europe-air-quality-forecasts
# 2. Select:
#    - Variables: NO2, O3, PM2.5, PM10
#    - Date: {date}
#    - Model: Ensemble
#    - Lead times: 0, 24, 48, 72, 96 hours
#    - Area: Netherlands
# 3. Download and replace this file
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CAMS forecast data")
    parser.add_argument("--n-days", type=int, default=7)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(n_days=args.n_days, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
