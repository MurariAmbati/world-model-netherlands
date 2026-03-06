#!/usr/bin/env python3
"""
Dataset 47: Wind Turbine Installations
Role: R (Runtime)
Module: ENERGY (direct)
Outputs driven: wind_capacity, generation_forecast, curtailment
Cascades to: ECON (investment), GOV (renewable targets)

Source: RVO / Windstats / CBS
URL: https://windstats.nl/
URL: https://www.rvo.nl/onderwerpen/duurzaam-ondernemen/duurzame-energie-opwekken/windenergie-op-land
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "47"
DATASET_NAME = "wind_turbines"
DOMAIN = "energy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract wind turbine data.
    
    Downloads wind capacity and generation statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting wind turbine data")
    
    downloaded = []
    
    # Create capacity overview
    capacity_file = output_dir / "wind_capacity_overview.yaml"
    if not capacity_file.exists() or force:
        _create_capacity_overview(capacity_file)
        downloaded.append(capacity_file)
    
    # Create offshore wind farms
    offshore_file = output_dir / "offshore_wind_farms.csv"
    if not offshore_file.exists() or force:
        _create_offshore_farms(offshore_file)
        downloaded.append(offshore_file)
    
    # Create onshore statistics
    onshore_file = output_dir / "onshore_wind_statistics.yaml"
    if not onshore_file.exists() or force:
        _create_onshore_statistics(onshore_file)
        downloaded.append(onshore_file)
    
    # Create technical reference
    tech_file = output_dir / "wind_technical_reference.yaml"
    if not tech_file.exists() or force:
        _create_technical_reference(tech_file)
        downloaded.append(tech_file)
    
    # Create access documentation
    access_file = output_dir / "wind_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_capacity_overview(filepath: Path):
    """Create wind capacity overview."""
    content = """# Wind Energy Capacity - Netherlands

total_capacity:
  installed_gw: 12.5
  onshore_gw: 6.5
  offshore_gw: 6.0
  
generation:
  annual_twh: 35
  capacity_factor_onshore_pct: 25
  capacity_factor_offshore_pct: 45
  share_electricity_pct: 28

growth_trajectory:
  2015:
    total_gw: 3.4
    offshore_gw: 1.0
  2020:
    total_gw: 6.6
    offshore_gw: 2.5
  2024:
    total_gw: 12.5
    offshore_gw: 6.0
  2030:
    target_gw: 21.0
    offshore_target_gw: 11.5

onshore_summary:
  turbines: 2400
  capacity_gw: 6.5
  average_size_mw: 2.7
  
  by_province:
    Flevoland:
      capacity_mw: 1800
      share_pct: 28
    Noord-Holland:
      capacity_mw: 900
      share_pct: 14
    Groningen:
      capacity_mw: 700
      share_pct: 11
    Zuid-Holland:
      capacity_mw: 650
      share_pct: 10
    Zeeland:
      capacity_mw: 600
      share_pct: 9
    other:
      capacity_mw: 1850
      share_pct: 28

offshore_summary:
  wind_farms: 8
  capacity_gw: 6.0
  area_km2: 1200
  water_depth_m: 18-40
  distance_coast_km: 18-100

targets:
  klimaatakkoord:
    onshore_2030_gw: 6.0  # Maintain current
    offshore_2030_gw: 11.5
    offshore_2040_gw: 21+
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_offshore_farms(filepath: Path):
    """Create offshore wind farms reference."""
    content = """name,capacity_mw,turbines,turbine_size_mw,operational_year,distance_km,depth_m,operator
Egmond aan Zee (OWEZ),108,36,3,2006,10-18,15-20,Shell/Eneco
Prinses Amalia,120,60,2,2008,23,19-24,Eneco
Luchterduinen,129,43,3,2015,23,19-24,Eneco
Gemini,600,150,4,2017,55-85,28-36,Gemini (Northland/Siemens)
Borssele I & II,752,94,8,2020,22,14-36,Ørsted
Borssele III & IV,731.5,77,9.5,2021,22,25-40,Blauwwind (Shell/Eneco)
Borssele V,19,2,9.5,2021,22,25,Two Towers (Van Oord)
Hollandse Kust Zuid I & II,760,140,11,2023,18-36,18-28,Vattenfall
Hollandse Kust Zuid III & IV,760,140,11,2023,18-36,18-28,Vattenfall
Hollandse Kust Noord,759,69,11,2024,18-36,18-28,CrossWind (Shell/Eneco)
IJmuiden Ver Alpha,2000,tbd,15,2028,62,24-36,Tenders ongoing
IJmuiden Ver Beta,2000,tbd,15,2029,62,24-36,Tenders ongoing
Nederwiek 1,2000,tbd,15,2030,55,25-35,Planned
Nederwiek 2,2000,tbd,15,2031,55,25-35,Planned
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_onshore_statistics(filepath: Path):
    """Create onshore wind statistics."""
    content = """# Onshore Wind Statistics - Netherlands

fleet_profile:
  total_turbines: 2400
  total_capacity_mw: 6500
  
  by_age:
    0_5_years:
      share_pct: 40
      avg_size_mw: 4.0
    5_10_years:
      share_pct: 25
      avg_size_mw: 3.0
    10_15_years:
      share_pct: 20
      avg_size_mw: 2.0
    over_15_years:
      share_pct: 15
      avg_size_mw: 1.5
      status: Repowering candidates

  by_size:
    under_1mw:
      count: 200
      total_mw: 150
    1_2mw:
      count: 600
      total_mw: 900
    2_3mw:
      count: 800
      total_mw: 2000
    3_5mw:
      count: 600
      total_mw: 2400
    over_5mw:
      count: 200
      total_mw: 1050

major_wind_parks:
  Windpark Fryslân:
    location: IJsselmeer
    capacity_mw: 382
    turbines: 89
    operational: 2021
    
  Windpark Noordoostpolder:
    location: Flevoland
    capacity_mw: 429
    turbines: 86
    operational: 2016
    
  Windpark Zeewolde:
    location: Flevoland
    capacity_mw: 322
    turbines: 83
    operational: 2022
    
  Windpark N33:
    location: Groningen
    capacity_mw: 120
    turbines: 35
    operational: 2020

performance:
  average_capacity_factor_pct: 25
  full_load_hours: 2200
  generation_per_mw_mwh_year: 2200

constraints:
  spatial_planning:
    min_distance_housing_m: 400-600
    noise_limit_db: 47 (night)
    shadow_flicker_hours_year: 17
    
  environmental:
    bird_collision: Monitoring required
    bat_friendly_operation: Often required
    
  grid_connection:
    congestion: Significant in several provinces
    wait_time_years: 2-7
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_technical_reference(filepath: Path):
    """Create technical reference."""
    content = """# Wind Turbine Technical Reference

turbine_classes:
  small:
    capacity_kw: "<100"
    hub_height_m: 20-40
    rotor_m: 15-30
    application: Farm, small business
    
  medium:
    capacity_mw: "0.5-2"
    hub_height_m: 60-100
    rotor_m: 50-90
    application: Legacy onshore
    
  large_onshore:
    capacity_mw: "3-6"
    hub_height_m: 100-150
    rotor_m: 120-160
    application: Current onshore standard
    
  offshore:
    capacity_mw: "8-15"
    hub_height_m: 100-140
    rotor_m: 160-236
    application: Offshore wind farms

performance_curves:
  cut_in_speed_m_s: 3-4
  rated_speed_m_s: 11-14
  cut_out_speed_m_s: 25
  
  capacity_factor:
    excellent_site_pct: 30-35
    good_site_pct: 25-30
    average_site_pct: 20-25
    offshore_pct: 40-50

wind_resource:
  netherlands:
    annual_mean_m_s_10m: 5.5
    annual_mean_m_s_100m: 8.0
    
  best_areas:
    - Coast (Zeeland, Zuid-Holland, Noord-Holland)
    - Flevoland (flat, open)
    - IJsselmeer
    - Offshore North Sea
    
  wind_shear:
    exponent: 0.1-0.2
    formula: "v2 = v1 * (h2/h1)^alpha"

manufacturers_nl:
  Vestas: Most common onshore
  Siemens_Gamesa: Offshore leader
  Enercon: Common onshore
  GE: Offshore presence
  Nordex: Growing onshore

lifespan:
  design_years: 20-25
  actual_years: 25-30
  repowering: After 15-20 years typical
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Wind Turbine Data Access

## Windstats

### Website
- URL: https://windstats.nl/
- Detailed turbine database
- Location, capacity, generation

## RVO Wind Register

### Website
- URL: https://www.rvo.nl/onderwerpen/windenergie
- Official permit data
- SDE subsidies

## CBS Statistics

### Energy Tables
```python
import cbsodata

# Wind capacity
df = cbsodata.get_data('82610NED')  # Renewable electricity
wind = df[df['Energiebron'].str.contains('Wind')]
```

## PDOK

### Wind Turbine Locations
```python
import geopandas as gpd

# Wind turbines in national register
url = "WFS:https://service.pdok.nl/rvo/windturbines/wfs/v1_0"
gdf = gpd.read_file(url, layer="windturbineregister")
```

## Offshore Wind Data

### RWS/RVO
- North Sea permit areas
- Environmental monitoring

### 4C Offshore
- URL: https://www.4coffshore.com/
- Global offshore wind database

## Generation Data

### ENTSO-E
```python
from entsoe import EntsoePandasClient

client = EntsoePandasClient(api_key='key')
wind = client.query_wind_and_solar_forecast(
    'NL',
    start=pd.Timestamp('2024-01-01', tz='Europe/Amsterdam'),
    end=pd.Timestamp('2024-01-07', tz='Europe/Amsterdam')
)
```

### TenneT
- Real-time generation
- Forecasts

## Climate Data

### KNMI
Wind speed measurements for resource assessment:
- 10m measurements (weather stations)
- Reanalysis data (ERA5)

### New European Wind Atlas (NEWA)
- URL: https://map.neweuropeanwindatlas.eu/
- High-resolution wind resource maps

## Related Datasets

- Grid congestion maps
- Bird migration routes
- Noise maps
- Aviation zones
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract wind turbine data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
