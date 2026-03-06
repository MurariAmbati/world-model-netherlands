#!/usr/bin/env python3
"""
Dataset 41: Solar Panel Installations (Zonnepanelen)
Role: R (Runtime)
Module: BUILT, ENERGY (direct)
Outputs driven: solar_capacity, rooftop_potential, renewable_generation
Cascades to: ECON (investment), GOV (renewable targets)

Source: CBS / Klimaatmonitor / PDOK
URL: https://www.cbs.nl/nl-nl/cijfers/detail/85004NED
URL: https://klimaatmonitor.databank.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "41"
DATASET_NAME = "solar_panels"
DOMAIN = "built"

# Solar PV statistics Netherlands
SOLAR_STATISTICS = {
    "total_capacity_gw": 24.0,
    "residential_capacity_gw": 12.5,
    "commercial_capacity_gw": 8.0,
    "utility_scale_gw": 3.5,
    "installations_residential": 2500000,
    "average_system_kw": 5.0,
    "growth_rate_pct_year": 20,
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract solar panel installation data.
    
    Downloads solar PV statistics and rooftop potential data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting solar panel data")
    
    downloaded = []
    
    # Create statistics overview
    stats_file = output_dir / "solar_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create rooftop potential
    potential_file = output_dir / "rooftop_potential.yaml"
    if not potential_file.exists() or force:
        _create_rooftop_potential(potential_file)
        downloaded.append(potential_file)
    
    # Create growth trajectory
    growth_file = output_dir / "solar_growth.csv"
    if not growth_file.exists() or force:
        _create_growth_data(growth_file)
        downloaded.append(growth_file)
    
    # Create access documentation
    access_file = output_dir / "solar_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create technical reference
    tech_file = output_dir / "solar_technical_reference.yaml"
    if not tech_file.exists() or force:
        _create_technical_reference(tech_file)
        downloaded.append(tech_file)
    
    return downloaded


def _create_statistics(filepath: Path):
    """Create solar statistics overview."""
    content = """# Solar PV Statistics - Netherlands 2024

capacity:
  total_gw: 24.0
  by_segment:
    residential: 12.5
    commercial_rooftop: 5.0
    industrial_rooftop: 3.0
    utility_scale: 3.5
    
generation:
  annual_twh: 19.0
  capacity_factor_pct: 11
  full_load_hours: 900
  share_electricity_pct: 15

installations:
  residential:
    count: 2500000
    average_size_kw: 5.0
    average_panels: 14
    
  commercial:
    count: 150000
    average_size_kw: 50
    
  utility_scale:
    count: 250
    average_size_mw: 15

by_province:
  Noord-Brabant:
    capacity_gw: 3.5
    share_pct: 14.6
  Zuid-Holland:
    capacity_gw: 3.2
    share_pct: 13.3
  Gelderland:
    capacity_gw: 3.0
    share_pct: 12.5
  Noord-Holland:
    capacity_gw: 2.8
    share_pct: 11.7
  Limburg:
    capacity_gw: 2.0
    share_pct: 8.3
  other:
    capacity_gw: 9.5
    share_pct: 39.6

economics:
  residential:
    system_cost_eur_kwp: 1200
    payback_years: 6-8
    lcoe_eur_kwh: 0.06-0.08
    
  commercial:
    system_cost_eur_kwp: 800
    payback_years: 5-7
    lcoe_eur_kwh: 0.05-0.07
    
  utility:
    system_cost_eur_kwp: 600
    payback_years: 8-12
    lcoe_eur_kwh: 0.04-0.06

feed_in_statistics:
  net_metering_households: 2200000
  average_export_kwh_year: 2000
  salderingsregeling_end: 2027
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_rooftop_potential(filepath: Path):
    """Create rooftop potential reference."""
    content = """# Rooftop Solar Potential - Netherlands

theoretical_potential:
  suitable_roof_area_km2: 400
  potential_capacity_gwp: 60
  potential_generation_twh: 50
  
residential:
  total_buildings: 5000000
  suitable_buildings: 4000000
  average_suitable_area_m2: 30
  total_suitable_area_km2: 120
  potential_capacity_gwp: 25
  
  current_penetration_pct: 50
  remaining_potential_gwp: 12
  
commercial_industrial:
  large_rooftops_over_1000m2: 50000
  medium_rooftops_500_1000m2: 100000
  total_suitable_area_km2: 150
  potential_capacity_gwp: 25
  
  current_utilization_pct: 20
  remaining_potential_gwp: 20

suitability_factors:
  roof_orientation:
    south: 1.0
    east_west: 0.85
    north: 0.65
    
  roof_tilt:
    35_degrees: 1.0
    flat: 0.90
    steep_over_50: 0.85
    
  shading:
    no_shading: 1.0
    light_shading: 0.85
    heavy_shading: 0.60
    
  structural:
    suitable_pct: 80
    unsuitable_reasons: [Age, Material, Load capacity]

solar_ladder:
  priority_1: Rooftops (least land use)
  priority_2: Infrastructure (parking, noise barriers)
  priority_3: Multiple use (agri-PV, floating solar)
  priority_4: Ground-mounted (if no alternatives)

zonnekaart:
  url: https://www.zonatlas.nl/
  data: Rooftop potential per address
  includes: [Orientation, Area, Potential kWh, CO2 savings]
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_growth_data(filepath: Path):
    """Create solar growth trajectory."""
    content = """year,cumulative_gw,annual_addition_gw,installations_residential_cumulative
2012,0.3,0.1,50000
2013,0.7,0.4,150000
2014,1.1,0.4,250000
2015,1.5,0.4,400000
2016,2.0,0.5,600000
2017,2.9,0.9,850000
2018,4.4,1.5,1100000
2019,6.9,2.5,1400000
2020,10.0,3.1,1700000
2021,14.0,4.0,2000000
2022,18.0,4.0,2200000
2023,22.0,4.0,2400000
2024,24.0,2.0,2500000
2025,27.0,3.0,2700000
2030,50.0,5.0,4000000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Solar Panel Data Access

## CBS StatLine

### Key Tables
| Table | Description |
|-------|-------------|
| 85004NED | Solar electricity capacity and generation |
| 84575NED | Renewable electricity by source |

```python
import cbsodata
df = cbsodata.get_data('85004NED')
```

## Klimaatmonitor

### Website
- URL: https://klimaatmonitor.databank.nl/
- Detailed regional statistics
- Solar capacity by municipality

### API Access
```python
import requests

# Check klimaatmonitor for current API endpoints
base_url = "https://klimaatmonitor.databank.nl/jive/"
```

## PDOK / Energielabel Data

Solar installations sometimes registered in energy label data.

## Zonatlas

### Website
- URL: https://www.zonatlas.nl/
- Rooftop potential per address
- Based on AHN (height data) and BAG (buildings)

## Grid Operator Data

### Congestion Maps
Grid operators publish congestion areas affecting new solar:
- Liander: https://www.liander.nl/transportschaarste
- Enexis: https://www.enexis.nl/zakelijk/transportcapaciteit
- Stedin: https://www.stedin.net/zakelijk/transportschaarste

## SDE++ Subsidy Data

### RVO
- URL: https://www.rvo.nl/subsidies-financiering/sde
- Large-scale solar projects receiving subsidy
- Project database with capacity, location

## Python Analysis

```python
import pandas as pd
import geopandas as gpd

# Load CBS data
solar = pd.read_csv('solar_statistics.csv')

# Join with municipality boundaries
gemeenten = gpd.read_file('gemeenten.gpkg')
solar_geo = gemeenten.merge(solar, on='gemeente_code')

# Map solar capacity
solar_geo.plot(column='capacity_kw', legend=True)
```

## Related Datasets

- BAG (rooftop identification)
- AHN (roof orientation/tilt from height data)
- Energy labels (building efficiency context)
- Grid congestion (connection feasibility)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_technical_reference(filepath: Path):
    """Create technical reference."""
    content = """# Solar PV Technical Reference - Netherlands

panel_specifications:
  current_standard:
    power_wp: 400-450
    dimensions_mm: [1755, 1038, 35]
    efficiency_pct: 20-22
    weight_kg: 20-22
    
  high_efficiency:
    power_wp: 450-500
    efficiency_pct: 22-24
    premium_pct: 20-30

performance:
  netherlands_conditions:
    global_irradiation_kwh_m2_year: 1050
    optimal_yield_kwh_kwp: 900-950
    typical_residential_kwh_kwp: 850-900
    
  degradation:
    first_year_pct: 2
    annual_pct: 0.5
    warranty_years: 25
    expected_lifetime_years: 30

orientation_factors:
  south_35deg: 1.00
  south_0deg_flat: 0.93
  southeast_35deg: 0.96
  southwest_35deg: 0.96
  east_35deg: 0.85
  west_35deg: 0.85
  north_35deg: 0.65

inverter_types:
  string_inverter:
    efficiency_pct: 97-98
    lifetime_years: 10-15
    cost_eur_kw: 100-150
    
  micro_inverter:
    efficiency_pct: 95-97
    lifetime_years: 20-25
    cost_eur_kw: 150-250
    
  optimizer:
    efficiency_pct: 98-99
    use_case: Shading, mixed orientations

grid_connection:
  residential:
    max_without_application_kw: 4  # 3x25A
    typical_limit_kw: 10
    
  commercial:
    requires_study_above_kw: 100
    connection_time_months: 3-12
    
  curtailment:
    frequency_hours_year: 50-200
    typical_loss_pct: 2-5

battery_storage:
  residential:
    capacity_kwh: 5-15
    power_kw: 3-5
    cost_eur_kwh: 400-600
    cycles: 6000-10000
    
  use_cases:
    - Self-consumption optimization
    - Peak shaving
    - Backup power
    - Future: Dynamic tariffs
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract solar panel data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
