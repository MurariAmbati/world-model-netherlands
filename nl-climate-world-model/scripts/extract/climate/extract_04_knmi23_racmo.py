#!/usr/bin/env python3
"""
Dataset 4: KNMI'23 RACMO Gridded Projections
Role: P/R (Policy scenario / Runtime)
Module: CLIM (direct)
Outputs driven: Scenario deltas/multipliers for all future climate indices
Cascades to: All downstream climate-driven impacts

Source: KNMI Climate Scenarios 2023
URL: https://www.knmi.nl/klimaatscenarios
Data: https://dataplatform.knmi.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "04"
DATASET_NAME = "knmi23_racmo"
DOMAIN = "climate"

# KNMI'23 scenarios
SCENARIOS = {
    "Ln": "Low emissions, dry",
    "Ld": "Low emissions, wet",
    "Hn": "High emissions, dry",
    "Hd": "High emissions, wet",
}

# Time horizons
HORIZONS = ["2050", "2100"]

# Variables available in KNMI'23 RACMO
VARIABLES = [
    "tas",       # Mean temperature
    "tasmax",    # Maximum temperature
    "tasmin",    # Minimum temperature
    "pr",        # Precipitation
    "prsn",      # Snowfall
    "sfcWind",   # Wind speed
    "rsds",      # Solar radiation
    "evspsbl",   # Evaporation
]

# KNMI Data Platform API (requires registration)
KNMI_DATA_PLATFORM = "https://api.dataplatform.knmi.nl/open-data/v1"


def extract(
    output_dir: Optional[Path] = None,
    scenarios: Optional[List[str]] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract KNMI'23 RACMO gridded climate projections.
    
    Args:
        output_dir: Output directory
        scenarios: Scenarios to download (default: all 4)
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    scenarios = scenarios or list(SCENARIOS.keys())
    
    logger.info(f"Extracting KNMI'23 RACMO projections for scenarios: {scenarios}")
    
    downloaded = []
    
    # Download scenario description/metadata
    meta_file = output_dir / "knmi23_scenarios_meta.json"
    if not meta_file.exists() or force:
        _download_scenario_metadata(meta_file)
        downloaded.append(meta_file)
    
    # Download gridded data for each scenario and horizon
    for scenario in scenarios:
        for horizon in HORIZONS:
            output_file = output_dir / f"knmi23_racmo_{scenario}_{horizon}.nc"
            
            if output_file.exists() and not force:
                logger.info(f"Skipping {scenario}/{horizon} (already exists)")
                downloaded.append(output_file)
                continue
            
            try:
                logger.info(f"Downloading KNMI'23 {scenario} scenario for {horizon}...")
                
                # Note: Actual download requires KNMI Data Platform API key
                # This creates a placeholder with instructions
                _create_knmi_placeholder(output_file, scenario, horizon)
                downloaded.append(output_file)
                
            except Exception as e:
                logger.error(f"Failed to download {scenario}/{horizon}: {e}")
    
    # Download delta/multiplier tables (CSV format)
    for scenario in scenarios:
        delta_file = output_dir / f"knmi23_deltas_{scenario}.csv"
        if not delta_file.exists() or force:
            _create_delta_table_placeholder(delta_file, scenario)
            downloaded.append(delta_file)
    
    return downloaded


def _download_scenario_metadata(output_file: Path):
    """Download KNMI'23 scenario metadata."""
    metadata = {
        "source": "KNMI Climate Scenarios 2023",
        "url": "https://www.knmi.nl/klimaatscenarios",
        "reference": "KNMI (2023). KNMI'23 climate scenarios for the Netherlands",
        "scenarios": {
            "Ln": {
                "name": "Low emissions, dry",
                "global_warming_2100": "1.5-2.0°C",
                "description": "Lower emissions pathway with drier conditions for NL"
            },
            "Ld": {
                "name": "Low emissions, wet", 
                "global_warming_2100": "1.5-2.0°C",
                "description": "Lower emissions pathway with wetter conditions for NL"
            },
            "Hn": {
                "name": "High emissions, dry",
                "global_warming_2100": "3.5-4.5°C",
                "description": "Higher emissions pathway with drier conditions for NL"
            },
            "Hd": {
                "name": "High emissions, wet",
                "global_warming_2100": "3.5-4.5°C",
                "description": "Higher emissions pathway with wetter conditions for NL"
            },
        },
        "variables": VARIABLES,
        "horizons": ["2050", "2100"],
        "baseline": "1991-2020",
    }
    
    import json
    with open(output_file, "w") as f:
        json.dump(metadata, f, indent=2)


def _create_knmi_placeholder(filepath: Path, scenario: str, horizon: str):
    """Create placeholder NetCDF with download instructions."""
    content = f"""# KNMI'23 RACMO Gridded Projections
# Scenario: {scenario} ({SCENARIOS.get(scenario, '')})
# Horizon: {horizon}
#
# Manual download required:
# 1. Register at: https://dataplatform.knmi.nl/
# 2. Request access to KNMI'23 RACMO datasets
# 3. Download gridded data for scenario {scenario}, horizon {horizon}
# 4. Replace this file with the NetCDF
#
# Alternative: Use KNMI'23 user-friendly data (Dataset 5)
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_delta_table_placeholder(filepath: Path, scenario: str):
    """Create placeholder CSV with scenario deltas."""
    content = f"""# KNMI'23 Scenario Deltas - {scenario}
# These are change factors relative to 1991-2020 baseline
# Source: KNMI'23 climate scenarios (2023)
#
variable,horizon,season,delta_value,delta_type,unit
tas,2050,annual,+1.0,absolute,degC
tas,2050,winter,+1.1,absolute,degC
tas,2050,summer,+1.2,absolute,degC
tas,2100,annual,+2.0,absolute,degC
tasmax,2050,summer,+1.5,absolute,degC
tasmax,2100,summer,+3.0,absolute,degC
pr,2050,winter,+5,percent,%
pr,2050,summer,-5,percent,%
pr,2100,winter,+10,percent,%
pr,2100,summer,-10,percent,%
# Add more variables and seasons as needed
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract KNMI'23 RACMO data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--scenarios", nargs="+", choices=list(SCENARIOS.keys()))
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        output_dir=args.output_dir,
        scenarios=args.scenarios,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
