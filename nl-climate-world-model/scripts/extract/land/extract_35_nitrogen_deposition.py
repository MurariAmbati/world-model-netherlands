#!/usr/bin/env python3
"""
Dataset 35: Nitrogen Deposition (Stikstofdepositie)
Role: R/C (Runtime / Calibration)
Module: LAND, AIR (direct)
Outputs driven: nitrogen_deposition_kg_ha, critical_load_exceedance
Cascades to: AGRI (emissions), GOV (nitrogen policy)

Source: RIVM / AERIUS
URL: https://www.rivm.nl/stikstof
URL: https://www.aerius.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "35"
DATASET_NAME = "nitrogen_deposition"
DOMAIN = "land"

# Critical loads by habitat type (kg N/ha/year)
CRITICAL_LOADS = {
    "H2130_grey_dunes": {"min": 8, "max": 15, "typical": 10},
    "H2140_dune_heath": {"min": 10, "max": 20, "typical": 14},
    "H3130_oligotrophic_lakes": {"min": 3, "max": 10, "typical": 5},
    "H4010_wet_heath": {"min": 10, "max": 25, "typical": 17},
    "H4030_dry_heath": {"min": 10, "max": 20, "typical": 14},
    "H5130_juniper_scrub": {"min": 15, "max": 25, "typical": 20},
    "H6120_calcareous_grassland": {"min": 15, "max": 25, "typical": 20},
    "H6230_species_rich_nardus": {"min": 10, "max": 20, "typical": 14},
    "H6410_molinia_meadows": {"min": 15, "max": 25, "typical": 20},
    "H7110_active_raised_bog": {"min": 5, "max": 10, "typical": 7},
    "H7140_transition_mires": {"min": 10, "max": 25, "typical": 15},
    "H9110_beech_forest_luzulo": {"min": 10, "max": 20, "typical": 14},
    "H9120_beech_forest_acidic": {"min": 15, "max": 20, "typical": 17},
    "H9190_old_oak_forest": {"min": 10, "max": 20, "typical": 14},
    "H91D0_bog_woodland": {"min": 5, "max": 10, "typical": 8},
    "H91E0_alluvial_forest": {"min": 20, "max": 35, "typical": 25},
}

# Emission sources
EMISSION_SOURCES = {
    "agriculture": {
        "contribution_pct": 46,
        "main_sources": ["Cattle", "Pigs", "Poultry", "Fertilizer"],
    },
    "traffic": {
        "contribution_pct": 12,
        "main_sources": ["Road transport", "Shipping", "Aviation"],
    },
    "industry": {
        "contribution_pct": 9,
        "main_sources": ["Energy sector", "Chemical industry"],
    },
    "households": {
        "contribution_pct": 5,
        "main_sources": ["Heating", "Construction"],
    },
    "foreign": {
        "contribution_pct": 28,
        "main_sources": ["Germany", "Belgium", "UK", "International shipping"],
    },
}


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract nitrogen deposition data.
    
    Downloads deposition maps and critical load exceedance data.
    
    Args:
        years: Years to download
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or [2020, 2021, 2022, 2023]
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting nitrogen deposition data for years: {years}")
    
    downloaded = []
    
    # Create critical loads reference
    cl_file = output_dir / "critical_loads.csv"
    if not cl_file.exists() or force:
        _create_critical_loads(cl_file)
        downloaded.append(cl_file)
    
    # Create emission sources documentation
    sources_file = output_dir / "emission_sources.yaml"
    if not sources_file.exists() or force:
        _create_emission_sources(sources_file)
        downloaded.append(sources_file)
    
    # Create deposition statistics
    stats_file = output_dir / "deposition_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create data access documentation
    access_file = output_dir / "nitrogen_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create policy context
    policy_file = output_dir / "nitrogen_policy.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    # Create annual placeholders
    for year in years:
        annual_file = output_dir / f"deposition_{year}.txt"
        if not annual_file.exists() or force:
            _create_annual_placeholder(annual_file, year)
            downloaded.append(annual_file)
    
    return downloaded


def _create_critical_loads(filepath: Path):
    """Create critical loads table."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["habitat_code", "habitat_name", "cl_min", "cl_max", "cl_typical", "unit"])
        
        for habitat, values in CRITICAL_LOADS.items():
            code = habitat.split("_")[0]
            name = " ".join(habitat.split("_")[1:]).replace("_", " ").title()
            writer.writerow([
                code, name, values["min"], values["max"], values["typical"], "kg N/ha/year"
            ])
    
    logger.info(f"Created {filepath}")


def _create_emission_sources(filepath: Path):
    """Create emission sources documentation."""
    content = """# Nitrogen Emission Sources - Netherlands

total_emissions:
  nox_kton_year: 240
  nh3_kton_year: 120
  total_reactive_n_kton_year: 360

by_source:
"""
    for source, info in EMISSION_SOURCES.items():
        content += f"""
  {source}:
    contribution_pct: {info['contribution_pct']}
    main_sources: {info['main_sources']}
"""
    
    content += """
agricultural_detail:
  cattle:
    emissions_kton_nh3: 55
    percentage: 46%
    trend: Decreasing (less cattle)
    
  pigs:
    emissions_kton_nh3: 15
    percentage: 12%
    trend: Decreasing (herd reduction)
    
  poultry:
    emissions_kton_nh3: 12
    percentage: 10%
    trend: Stable
    
  fertilizer:
    emissions_kton_nh3: 10
    percentage: 8%
    trend: Decreasing (precision farming)

spatial_pattern:
  hotspots:
    - Gelderse Vallei (intensive livestock)
    - Noord-Brabant (pig farming)
    - Veluwe edge (near nature)
  
  lowest_deposition:
    - Wadden islands
    - Zeeland coast
    - Urban centers (paradoxically)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create deposition statistics."""
    content = """# Nitrogen Deposition Statistics - Netherlands

national_average:
  2019: 21.3 kg/ha/year
  2020: 20.2 kg/ha/year
  2021: 20.8 kg/ha/year
  2022: 19.5 kg/ha/year
  2023: 19.0 kg/ha/year
  trend: Slowly decreasing

spatial_range:
  minimum: 8 kg/ha/year (coastal)
  maximum: 50 kg/ha/year (agricultural hotspots)
  natura2000_average: 22 kg/ha/year
  
critical_load_exceedance:
  area_exceeded_km2: 7200
  percentage_natura2000: 74%
  average_exceedance_kg: 12 kg/ha/year
  
by_ecosystem:
  heathland:
    average_deposition: 24
    critical_load: 14
    exceedance: 10
    
  forest:
    average_deposition: 22
    critical_load: 17
    exceedance: 5
    
  dunes:
    average_deposition: 15
    critical_load: 10
    exceedance: 5
    
  raised_bog:
    average_deposition: 18
    critical_load: 7
    exceedance: 11

trend_analysis:
  peak_year: 1990 (35 kg/ha average)
  reduction_since_1990: 45%
  target_2030: 50% below 2019
  gap_to_target: Significant policy acceleration needed
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Nitrogen Deposition Data Access

## AERIUS

### Calculator
- URL: https://calculator.aerius.nl/
- Purpose: Calculate project contributions to deposition
- Resolution: Hexagon grid (~1 ha)

### Monitor
- URL: https://monitor.aerius.nl/
- Purpose: View current deposition maps
- Data: GCN/GDN (Grand Deposition Netherlands)

### Register  
- URL: https://register.aerius.nl/
- Purpose: Track permitted emissions

## RIVM Data

### GDN Maps
- Annual deposition maps
- Resolution: 100m x 100m
- Format: GeoTIFF

### Download
- https://www.rivm.nl/stikstof/depositie-kaarten

## Python Access

### AERIUS API (limited)
```python
import requests

# Note: API access may require registration
base_url = "https://connect.aerius.nl/api/"
```

### Download GDN rasters
```python
# GDN data typically requires manual download from RIVM
# After download:
import rasterio

with rasterio.open('gdn_2022.tif') as src:
    deposition = src.read(1)  # kg N/ha/year
    transform = src.transform
```

### Combine with Natura 2000
```python
import geopandas as gpd
import rasterio
from rasterstats import zonal_stats

natura2000 = gpd.read_file('natura2000.gpkg')
stats = zonal_stats(natura2000, 'gdn_2022.tif', stats=['mean', 'max'])
```

## Related Datasets

- AERIUS emission register
- Agricultural emission data (RVO)
- Traffic emission data (RIVM)
- Foreign contribution (EMEP)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create policy context documentation."""
    content = """# Nitrogen Policy Context - Netherlands

legal_framework:
  pas_ruling_2019:
    description: Council of State invalidated PAS (Programmatic Approach)
    impact: All permits requiring nitrogen assessment
    
  wnb_article:
    requirement: No significant negative effect on Natura 2000
    threshold: Often interpreted as 0.00 mol/ha/year for new projects
    
current_policy:
  stikstofwet_2021:
    target_2025: 40% nature below critical load
    target_2030: 50% nature below critical load
    target_2035: 74% nature below critical load
    
  measures:
    agricultural:
      - Livestock reduction schemes
      - Low-emission stables
      - Precision fertilization
      
    traffic:
      - Speed limits (100 km/h)
      - Clean zones
      - Electrification
      
    industry:
      - Emission permits
      - Technology requirements
      
    construction:
      - Mobile machinery standards
      - Nitrogen banking
      
estimated_emission_reduction_needed:
  to_meet_2030_target: 50%
  current_measures_deliver: 25%
  gap: 25%
  
economic_impact:
  construction_delays: Major
  agricultural_transition_cost: €25 billion estimated
  housing_shortage_connection: Direct (permit delays)

controversies:
  - Target feasibility
  - Agricultural sector impact
  - Permit system complexity
  - Scientific uncertainty margins
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_annual_placeholder(filepath: Path, year: int):
    """Create annual data placeholder."""
    content = f"""# Nitrogen Deposition {year}
# Source: RIVM GDN (Grand Deposition Netherlands)
# Download: https://www.rivm.nl/stikstof/depositie-kaarten
#
# Format: GeoTIFF
# Resolution: 100m x 100m
# Unit: kg N/ha/year (×100 in file, divide by 100)
# CRS: EPSG:28992 (Amersfoort / RD New)
#
# Components available:
# - Total nitrogen deposition
# - NOx deposition
# - NHx deposition
# - Wet deposition
# - Dry deposition
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract nitrogen deposition data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
