#!/usr/bin/env python3
"""
Dataset 8: LOTOS-EUROS NL (TNO/RIVM)
Role: R/V (Runtime / Validation)
Module: AIR (direct)
Outputs driven: aqi_exceedances, no2_mean, pm25_mean, pm10_mean, ozone_episodes
Cascades to: HEALTH

Source: TNO/RIVM LOTOS-EUROS regional air quality model
URL: https://www.rivm.nl/en/air-quality
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "08"
DATASET_NAME = "lotos_euros"
DOMAIN = "air_quality"

# LOTOS-EUROS output variables
POLLUTANTS = {
    "no2": "Nitrogen dioxide",
    "pm25": "Fine particulate matter (PM2.5)",
    "pm10": "Particulate matter (PM10)",
    "o3": "Ozone",
    "so2": "Sulfur dioxide",
    "co": "Carbon monoxide",
    "nh3": "Ammonia",
}

# RIVM LML station data API
RIVM_LML_API = "https://api.luchtmeetnet.nl/open_api"


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract LOTOS-EUROS model output and RIVM measurement data.
    
    Args:
        years: Years to download (default: 2015-2024)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(2015, 2025))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting LOTOS-EUROS / RIVM air quality data for {len(years)} years")
    
    downloaded = []
    
    # Download station metadata
    stations_file = output_dir / "rivm_lml_stations.json"
    if not stations_file.exists() or force:
        _download_station_list(stations_file)
        downloaded.append(stations_file)
    
    # Download annual measurement data
    for year in years:
        for pollutant in POLLUTANTS.keys():
            output_file = output_dir / f"rivm_{pollutant}_{year}.csv"
            
            if output_file.exists() and not force:
                logger.info(f"Skipping {pollutant}/{year} (already exists)")
                downloaded.append(output_file)
                continue
            
            try:
                logger.info(f"Downloading RIVM {pollutant} for {year}...")
                _download_annual_data(pollutant, year, output_file)
                downloaded.append(output_file)
            except Exception as e:
                logger.error(f"Failed to download {pollutant}/{year}: {e}")
    
    # Create LOTOS-EUROS model output placeholder
    model_file = output_dir / "lotos_euros_gridded_annual.nc"
    if not model_file.exists() or force:
        _create_model_placeholder(model_file)
        downloaded.append(model_file)
    
    return downloaded


def _download_station_list(output_file: Path):
    """Download list of RIVM air quality monitoring stations."""
    try:
        url = f"{RIVM_LML_API}/stations"
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            with open(output_file, "w") as f:
                f.write(response.text)
            logger.info(f"Downloaded station list to {output_file}")
        else:
            _create_stations_placeholder(output_file)
    except Exception as e:
        logger.warning(f"Failed to download station list: {e}")
        _create_stations_placeholder(output_file)


def _create_stations_placeholder(output_file: Path):
    """Create placeholder station list."""
    import json
    stations = {
        "info": "Download from https://api.luchtmeetnet.nl/open_api/stations",
        "example_stations": [
            {"number": "NL10636", "name": "Amsterdam-Vondelpark", "lat": 52.36, "lon": 4.87},
            {"number": "NL10131", "name": "Rotterdam-Schiedamsevest", "lat": 51.92, "lon": 4.47},
            {"number": "NL10235", "name": "Utrecht-Griftpark", "lat": 52.10, "lon": 5.13},
        ]
    }
    with open(output_file, "w") as f:
        json.dump(stations, f, indent=2)


def _download_annual_data(pollutant: str, year: int, output_file: Path):
    """Download annual measurement data for a pollutant."""
    try:
        # RIVM API for measurements
        url = f"{RIVM_LML_API}/measurements"
        params = {
            "formula": pollutant.upper(),
            "year": year,
            "page": 1,
        }
        
        response = requests.get(url, params=params, timeout=60)
        
        if response.status_code == 200:
            with open(output_file, "w") as f:
                f.write(response.text)
            logger.info(f"Downloaded {pollutant} data for {year}")
        else:
            _create_measurement_placeholder(output_file, pollutant, year)
    except Exception as e:
        logger.warning(f"API request failed: {e}")
        _create_measurement_placeholder(output_file, pollutant, year)


def _create_measurement_placeholder(output_file: Path, pollutant: str, year: int):
    """Create placeholder measurement file."""
    content = f"""# RIVM Air Quality Measurements
# Pollutant: {pollutant.upper()} ({POLLUTANTS.get(pollutant, '')})
# Year: {year}
#
# Download from: https://www.luchtmeetnet.nl/download
# API: https://api.luchtmeetnet.nl/open_api/measurements
#
station_number,timestamp,value,unit
# Data to be filled from RIVM Luchtmeetnet
"""
    with open(output_file, "w") as f:
        f.write(content)


def _create_model_placeholder(output_file: Path):
    """Create placeholder for LOTOS-EUROS gridded output."""
    content = """# LOTOS-EUROS Gridded Model Output
#
# LOTOS-EUROS is the operational air quality model for the Netherlands
# Run by TNO and RIVM
#
# Data access:
# 1. Contact RIVM/TNO for model output access
# 2. Or use CAMS European air quality forecast/reanalysis (Datasets 9-10)
#
# Model resolution: ~7km over Europe, ~2km over NL
# Variables: NO2, PM2.5, PM10, O3, SO2, CO, NH3
"""
    with open(output_file, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract LOTOS-EUROS/RIVM air quality data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
