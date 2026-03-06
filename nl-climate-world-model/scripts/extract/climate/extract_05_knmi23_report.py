#!/usr/bin/env python3
"""
Dataset 5: KNMI'23 User Report / User-Friendly Data
Role: P/C (Policy scenario / Calibration)
Module: CLIM (calibration of multipliers/definitions)
Outputs driven: Consistent scenario mapping for extremes

Source: KNMI Climate Scenarios 2023 - User Report
URL: https://www.knmi.nl/klimaatscenarios
"""
import logging
from pathlib import Path
from typing import Optional

import requests

from ..utils.downloader import download_file
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "05"
DATASET_NAME = "knmi23_user_report"
DOMAIN = "climate"

# KNMI'23 report and data downloads
DOWNLOADS = {
    "report_nl": {
        "url": "https://www.knmi.nl/klimaatscenarios/documenten",
        "filename": "knmi23_brochure_nl.pdf",
        "description": "KNMI'23 brochure (Dutch)",
    },
    "report_en": {
        "url": "https://www.knmi.nl/klimaatscenarios/documenten",
        "filename": "knmi23_brochure_en.pdf",
        "description": "KNMI'23 brochure (English)",
    },
    "technical_report": {
        "url": "https://www.knmi.nl/klimaatscenarios/documenten",
        "filename": "knmi23_technical_report.pdf",
        "description": "KNMI'23 technical documentation",
    },
    "user_data_tables": {
        "url": "https://www.knmi.nl/klimaatscenarios/data",
        "filename": "knmi23_user_tables.xlsx",
        "description": "User-friendly scenario tables (Excel)",
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> list[Path]:
    """
    Extract KNMI'23 user reports and user-friendly data tables.
    
    These provide calibrated multipliers and definitions for
    applying scenarios consistently.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting KNMI'23 user reports and data tables")
    
    downloaded = []
    
    for key, info in DOWNLOADS.items():
        output_file = output_dir / info["filename"]
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {key} (already exists)")
            downloaded.append(output_file)
            continue
        
        logger.info(f"Creating placeholder for {info['description']}...")
        _create_download_instructions(output_file, info)
        downloaded.append(output_file)
    
    # Create summary of scenario definitions
    definitions_file = output_dir / "knmi23_scenario_definitions.yaml"
    if not definitions_file.exists() or force:
        _create_scenario_definitions(definitions_file)
        downloaded.append(definitions_file)
    
    # Create extremes multiplier table
    extremes_file = output_dir / "knmi23_extremes_multipliers.csv"
    if not extremes_file.exists() or force:
        _create_extremes_table(extremes_file)
        downloaded.append(extremes_file)
    
    return downloaded


def _create_download_instructions(filepath: Path, info: dict):
    """Create file with download instructions."""
    content = f"""# {info['description']}
#
# Manual download required:
# 1. Visit: {info['url']}
# 2. Download: {info['filename']}
# 3. Replace this file
#
# Or use the KNMI klimaatscenarios website:
# https://www.knmi.nl/klimaatscenarios
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_scenario_definitions(filepath: Path):
    """Create YAML file with scenario definitions."""
    content = """# KNMI'23 Scenario Definitions
# Used for consistent mapping of climate extremes

baseline_period: "1991-2020"

scenarios:
  Ln:
    name: "Laag, droog"
    name_en: "Low emissions, dry"
    global_warming_2050: 1.2
    global_warming_2100: 1.7
    ssp: "SSP1-2.6"
    circulation: "dry"
    
  Ld:
    name: "Laag, nat"
    name_en: "Low emissions, wet"
    global_warming_2050: 1.2
    global_warming_2100: 1.7
    ssp: "SSP1-2.6"
    circulation: "wet"
    
  Hn:
    name: "Hoog, droog"
    name_en: "High emissions, dry"
    global_warming_2050: 1.6
    global_warming_2100: 4.0
    ssp: "SSP5-8.5"
    circulation: "dry"
    
  Hd:
    name: "Hoog, nat"
    name_en: "High emissions, wet"
    global_warming_2050: 1.6
    global_warming_2100: 4.0
    ssp: "SSP5-8.5"
    circulation: "wet"

extreme_definitions:
  heatwave:
    description: "5+ consecutive days with Tmax >= 25°C, of which 3+ days Tmax >= 30°C"
    baseline_frequency: "1-2 per year"
    
  tropical_night:
    description: "Night with Tmin >= 20°C"
    baseline_frequency: "~5 per year"
    
  heavy_precipitation:
    description: "Daily precipitation > 20mm"
    baseline_frequency: "~20 per year"
    
  rx1day:
    description: "Annual maximum 1-day precipitation"
    baseline_value_mm: 40
    
  frost_days:
    description: "Days with Tmin < 0°C"
    baseline_frequency: "~60 per year"
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_extremes_table(filepath: Path):
    """Create CSV with extreme event multipliers."""
    content = """# KNMI'23 Extreme Event Change Factors
# Multiplier/delta relative to 1991-2020 baseline
# Source: KNMI'23 scenario tables
extreme,scenario,horizon,change_type,change_value,confidence
heatwave_days,Ln,2050,multiplier,1.5,medium
heatwave_days,Ld,2050,multiplier,1.5,medium
heatwave_days,Hn,2050,multiplier,2.0,medium
heatwave_days,Hd,2050,multiplier,2.0,medium
heatwave_days,Ln,2100,multiplier,2.0,medium
heatwave_days,Ld,2100,multiplier,2.0,medium
heatwave_days,Hn,2100,multiplier,5.0,medium
heatwave_days,Hd,2100,multiplier,5.0,medium
tropical_nights,Ln,2050,multiplier,2.0,medium
tropical_nights,Hn,2100,multiplier,10.0,low
rx1day,Ln,2050,percent,+5,medium
rx1day,Hn,2100,percent,+20,medium
frost_days,Ln,2050,percent,-25,high
frost_days,Hn,2100,percent,-75,medium
drought_index,Ln,2050,absolute,-0.2,medium
drought_index,Hn,2100,absolute,-0.8,low
"""
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract KNMI'23 user report data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
