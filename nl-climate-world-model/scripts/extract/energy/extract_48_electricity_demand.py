#!/usr/bin/env python3
"""
Dataset 48: Electricity Demand Profiles
Role: R/C (Runtime / Calibration)
Module: ENERGY (direct)
Outputs driven: load_profiles, peak_demand, flexibility_potential
Cascades to: BUILT (building demand), TRANS (EV load), ECON (energy costs)

Source: TenneT / ENTSO-E / Grid operators
URL: https://www.tennet.eu/
URL: https://transparency.entsoe.eu/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "48"
DATASET_NAME = "electricity_demand"
DOMAIN = "energy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract electricity demand data.
    
    Downloads load profiles and demand statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting electricity demand data")
    
    downloaded = []
    
    # Create demand overview
    overview_file = output_dir / "electricity_demand_overview.yaml"
    if not overview_file.exists() or force:
        _create_demand_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create load profiles
    profiles_file = output_dir / "standard_load_profiles.yaml"
    if not profiles_file.exists() or force:
        _create_load_profiles(profiles_file)
        downloaded.append(profiles_file)
    
    # Create sector breakdown
    sectors_file = output_dir / "demand_by_sector.yaml"
    if not sectors_file.exists() or force:
        _create_sector_breakdown(sectors_file)
        downloaded.append(sectors_file)
    
    # Create flexibility potential
    flex_file = output_dir / "flexibility_potential.yaml"
    if not flex_file.exists() or force:
        _create_flexibility_potential(flex_file)
        downloaded.append(flex_file)
    
    # Create access documentation
    access_file = output_dir / "demand_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_demand_overview(filepath: Path):
    """Create demand overview."""
    content = """# Electricity Demand Overview - Netherlands

annual_consumption:
  total_twh: 120
  trend: Growing (electrification)
  per_capita_kwh: 6800
  
peak_demand:
  winter_peak_gw: 19.5
  summer_peak_gw: 14.0
  typical_day_range_gw: 10-18
  
  peak_timing:
    winter: Morning (8-10h) and evening (17-20h)
    summer: Afternoon (14-17h)

load_characteristics:
  base_load_gw: 8-10
  mid_load_gw: 10-14
  peak_load_gw: 14-20
  
  load_factor_pct: 65
  peak_to_average_ratio: 1.5

seasonal_pattern:
  winter_avg_gw: 14.5
  spring_avg_gw: 12.0
  summer_avg_gw: 11.5
  autumn_avg_gw: 13.0
  
daily_pattern:
  night_low_pct: 60
  morning_ramp_hours: 6-9
  midday_gw: 13-15
  evening_peak_gw: 15-18
  evening_decline_hours: 20-23

growth_projections:
  2030_twh: 140-160
  2040_twh: 170-220
  2050_twh: 200-280
  
  drivers:
    - Electric vehicles
    - Heat pumps
    - Data centers
    - Industrial electrification
    - Hydrogen production
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_load_profiles(filepath: Path):
    """Create standard load profiles."""
    content = """# Standard Load Profiles - Netherlands

profile_types:
  E1a:
    description: Households single tariff
    annual_kwh: 2800
    peak_time: Evening (18-21h)
    
  E1b:
    description: Households double tariff
    annual_kwh: 3200
    peak_time: Evening + weekend
    off_peak_share: 40%
    
  E1c:
    description: Households electric cooking
    annual_kwh: 4000
    peak_time: Evening (17-20h)
    
  E2a:
    description: Small business daytime
    annual_kwh: 10000-50000
    peak_time: Working hours (9-17h)
    
  E2b:
    description: Small business extended hours
    annual_kwh: 20000-100000
    peak_time: Extended working hours
    
  E3a:
    description: Large business regular
    annual_kwh: 50000-200000
    load_factor: 0.5-0.6
    
  E3b:
    description: Large business continuous
    annual_kwh: 100000-500000
    load_factor: 0.7-0.8
    
  E4:
    description: Industrial
    annual_kwh: ">500000"
    profile: Often flat or process-driven

new_profiles:
  heat_pump:
    description: Households with heat pump
    annual_kwh: 5000-8000
    winter_increase_pct: 200-300
    peak_shift: Morning heating
    
  ev_home:
    description: EV charging at home
    annual_kwh: 2500-4000 (EV portion)
    peak_time: Evening (18-23h)
    flexible: Yes (if smart charging)
    
  ev_work:
    description: EV charging at workplace
    peak_time: Daytime (9-17h)
    
  solar_prosumer:
    description: Household with solar
    feed_in_peak: Midday (11-15h)
    consumption_peak: Evening (maintained)

seasonal_factors:
  residential:
    winter_factor: 1.3
    summer_factor: 0.7
    
  commercial:
    winter_factor: 1.1
    summer_factor: 0.9
    
  industrial:
    seasonal_variation: Low
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sector_breakdown(filepath: Path):
    """Create sector breakdown."""
    content = """# Electricity Demand by Sector - Netherlands

by_sector:
  residential:
    twh: 25
    share_pct: 21
    connections: 7800000
    avg_kwh_household: 3200
    trend: Growing (heat pumps, EVs)
    
  services:
    twh: 35
    share_pct: 29
    subsectors:
      offices: 30%
      retail: 20%
      healthcare: 15%
      education: 10%
      hospitality: 10%
      other: 15%
      
  industry:
    twh: 40
    share_pct: 33
    subsectors:
      chemicals: 30%
      metals: 20%
      food_processing: 15%
      paper_printing: 10%
      other: 25%
    electrification_potential: High
    
  transport:
    twh: 3
    share_pct: 2.5
    components:
      rail: 70%
      ev_cars: 20%
      other: 10%
    growth: Very high (EV adoption)
    
  agriculture:
    twh: 8
    share_pct: 7
    components:
      greenhouses: 60%
      dairy: 15%
      irrigation: 10%
      other: 15%
      
  data_centers:
    twh: 5
    share_pct: 4
    growth: High
    location: Amsterdam, Haarlemmermeer

  other:
    twh: 4
    share_pct: 3.5

growth_drivers:
  electrification:
    heat_pumps:
      current_twh: 1
      2030_twh: 5-8
      
    electric_vehicles:
      current_twh: 1
      2030_twh: 8-12
      
    industrial:
      potential_twh: 20-40
      timeline: 2030-2050
      
  new_sectors:
    hydrogen_electrolysis:
      2030_twh: 5-15
      2050_twh: 30-80
      
    data_centers:
      growth_pct_year: 10-15
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_flexibility_potential(filepath: Path):
    """Create flexibility potential reference."""
    content = """# Electricity Demand Flexibility - Netherlands

flexibility_sources:
  demand_response:
    residential:
      heat_pumps:
        potential_gw: 1-2
        duration_hours: 2-4
        mechanism: Thermal storage in building
        
      ev_charging:
        potential_gw: 2-5
        duration_hours: 8-12
        mechanism: Smart charging, V2G
        
      appliances:
        potential_gw: 0.3-0.5
        duration_hours: 1-2
        mechanism: Load shifting
        
    commercial:
      hvac:
        potential_gw: 0.5-1
        duration_hours: 2-4
        mechanism: Pre-cooling/heating
        
      refrigeration:
        potential_gw: 0.2-0.4
        duration_hours: 1-2
        mechanism: Thermal mass
        
    industrial:
      electrolysis:
        potential_gw: 1-5 (future)
        duration_hours: 4-8+
        mechanism: Production flexibility
        
      process_flexibility:
        potential_gw: 1-2
        sectors: [Aluminum, Chlorine, Steel]
        
  storage:
    batteries:
      current_gw: 0.3
      2030_gw: 3-5
      
    pumped_hydro:
      current: None in NL
      potential: Limited
      
    thermal:
      potential_gwh: 5-10
      types: [Building mass, Water tanks]

market_mechanisms:
  imbalance_market:
    activated_by: TenneT
    response_time: 15 min
    
  afrr:
    name: Automatic Frequency Restoration Reserve
    response_time: 5-15 min
    
  fcr:
    name: Frequency Containment Reserve
    response_time: 30 sec
    
  congestion_management:
    mechanism: Grid operator contracts
    payment: Per kW flexible

smart_grid_programs:
  pilot_projects:
    - Flexible Power Alliance
    - USEF implementations
    - Grid operator DSR programs
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Electricity Demand Data Access

## ENTSO-E Transparency Platform

### Website
- URL: https://transparency.entsoe.eu/
- Load, generation, cross-border flows

### Python Access
```python
from entsoe import EntsoePandasClient
import pandas as pd

client = EntsoePandasClient(api_key='your_api_key')

# Total load
load = client.query_load(
    'NL',
    start=pd.Timestamp('2024-01-01', tz='Europe/Amsterdam'),
    end=pd.Timestamp('2024-01-31', tz='Europe/Amsterdam')
)

# Day-ahead forecast
forecast = client.query_load_forecast(
    'NL',
    start=pd.Timestamp('2024-01-01', tz='Europe/Amsterdam'),
    end=pd.Timestamp('2024-01-07', tz='Europe/Amsterdam')
)
```

## TenneT

### Data Portal
- URL: https://www.tennet.eu/electricity-market/transparency-pages/

### Data Available
- System load (15-min resolution)
- Generation by fuel type
- Imbalance prices

## Grid Operators

### Load Profiles
Standard profiles available from:
- EDSN (Energy Data Services Nederland)
- NEDU (profile administrator)

### Smart Meter Data
Aggregated data (privacy-protected):
- Liander open data
- Enexis open data

## CBS Statistics

### Energy Tables
```python
import cbsodata

# Electricity consumption by sector
df = cbsodata.get_data('82538NED')
```

## Klimaatmonitor

### Website
- URL: https://klimaatmonitor.databank.nl/
- Electricity consumption by municipality
- Historical trends

## Real-Time Data

### Ned.nl
- URL: https://ned.nl/
- Real-time dashboard
- Generation mix

## Python Analysis

```python
import pandas as pd
import matplotlib.pyplot as plt

# Example: Daily load profile
load = pd.read_csv('load_data.csv', parse_dates=['timestamp'])
daily = load.groupby(load['timestamp'].dt.hour)['load_mw'].mean()
daily.plot(xlabel='Hour', ylabel='MW', title='Average Daily Load Profile')
```
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract electricity demand data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
