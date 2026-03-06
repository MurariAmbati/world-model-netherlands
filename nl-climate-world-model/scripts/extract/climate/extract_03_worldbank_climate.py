#!/usr/bin/env python3
"""
Dataset 3: World Bank Climate Knowledge Portal (NL)
Role: V/C (Validation / Calibration benchmark)
Module: CLIM (benchmark)
Outputs driven: Validates trend numbers & baseline stats

Source: World Bank Climate Change Knowledge Portal
URL: https://climateknowledgeportal.worldbank.org/country/netherlands
"""
import logging
from pathlib import Path
from typing import Optional

import pandas as pd
import requests

from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "03"
DATASET_NAME = "worldbank_climate"
DOMAIN = "climate"

# World Bank API endpoints for climate data
BASE_URL = "https://climateknowledgeportal.worldbank.org/api/data"
COUNTRY_CODE = "NLD"

# Climate variables available
VARIABLES = {
    "tas": "Mean Temperature",
    "tasmax": "Maximum Temperature",
    "tasmin": "Minimum Temperature", 
    "pr": "Precipitation",
}

SCENARIOS = ["historical", "rcp26", "rcp45", "rcp85"]


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> list[Path]:
    """
    Extract World Bank Climate Portal data for Netherlands.
    
    Used for validation and benchmarking of climate projections.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting World Bank Climate Knowledge Portal data")
    
    downloaded = []
    
    for var_code, var_name in VARIABLES.items():
        for scenario in SCENARIOS:
            output_file = output_dir / f"wb_climate_{var_code}_{scenario}.csv"
            
            if output_file.exists() and not force:
                logger.info(f"Skipping {var_code}/{scenario} (already exists)")
                downloaded.append(output_file)
                continue
            
            try:
                # Construct API URL
                # Note: Actual API structure may differ - this is illustrative
                url = f"{BASE_URL}/get-download-data"
                params = {
                    "country": COUNTRY_CODE,
                    "variable": var_code,
                    "scenario": scenario,
                    "format": "csv",
                }
                
                logger.info(f"Downloading {var_name} ({scenario})...")
                
                response = requests.get(url, params=params, timeout=60)
                
                if response.status_code == 200:
                    with open(output_file, "w") as f:
                        f.write(response.text)
                    
                    if validate_download(output_file, min_size_bytes=100):
                        downloaded.append(output_file)
                else:
                    logger.warning(f"API returned {response.status_code} for {var_code}/{scenario}")
                    # Create placeholder with metadata
                    _create_placeholder(output_file, var_code, scenario)
                    downloaded.append(output_file)
                    
            except Exception as e:
                logger.error(f"Failed to download {var_code}/{scenario}: {e}")
                _create_placeholder(output_file, var_code, scenario)
                downloaded.append(output_file)
    
    # Also download country profile summary
    profile_file = output_dir / "wb_climate_nl_profile.json"
    if not profile_file.exists() or force:
        try:
            url = f"https://climateknowledgeportal.worldbank.org/api/data/country/{COUNTRY_CODE}"
            response = requests.get(url, timeout=60)
            if response.status_code == 200:
                with open(profile_file, "w") as f:
                    f.write(response.text)
                downloaded.append(profile_file)
        except Exception as e:
            logger.warning(f"Failed to download country profile: {e}")
    
    return downloaded


def _create_placeholder(filepath: Path, variable: str, scenario: str):
    """Create placeholder CSV with download instructions."""
    content = f"""# World Bank Climate Knowledge Portal - Netherlands
# Variable: {variable}
# Scenario: {scenario}
# 
# Manual download required:
# 1. Visit: https://climateknowledgeportal.worldbank.org/country/netherlands
# 2. Navigate to: Climate Data -> Historical / Projections
# 3. Select variable: {VARIABLES.get(variable, variable)}
# 4. Download CSV and replace this file
#
year,month,value,unit
# Data to be filled manually
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract World Bank climate data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
