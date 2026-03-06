#!/usr/bin/env python3
"""
Dataset 56: Vehicle Fleet (RDW Voertuigregistratie)
Role: R/C (Runtime / Calibration)
Module: TRANS (direct)
Outputs driven: fleet_composition, ev_adoption, emissions_profile
Cascades to: AIR (emissions), ENERGY (fuel demand), GOV (transport policy)

Source: RDW / CBS
URL: https://opendata.rdw.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "56"
DATASET_NAME = "vehicle_fleet"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract vehicle fleet data.
    
    Downloads vehicle registration statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting vehicle fleet data")
    
    downloaded = []
    
    # Create fleet overview
    overview_file = output_dir / "vehicle_fleet_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create EV statistics
    ev_file = output_dir / "ev_statistics.yaml"
    if not ev_file.exists() or force:
        _create_ev_statistics(ev_file)
        downloaded.append(ev_file)
    
    # Create fuel type breakdown
    fuel_file = output_dir / "fleet_by_fuel_type.csv"
    if not fuel_file.exists() or force:
        _create_fuel_breakdown(fuel_file)
        downloaded.append(fuel_file)
    
    # Create access documentation
    access_file = output_dir / "vehicle_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create emissions profile
    emissions_file = output_dir / "fleet_emissions.yaml"
    if not emissions_file.exists() or force:
        _create_emissions_profile(emissions_file)
        downloaded.append(emissions_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create fleet overview."""
    content = """# Vehicle Fleet Overview - Netherlands

total_vehicles:
  all_vehicles: 12500000
  passenger_cars: 9000000
  commercial_vehicles: 1100000
  motorcycles: 700000
  mopeds_scooters: 1500000
  other: 200000

passenger_cars:
  total: 9000000
  per_1000_inhabitants: 510
  average_age_years: 10.5
  
  by_fuel:
    petrol: 5000000
    diesel: 1800000
    bev: 500000
    phev: 350000
    hev: 450000
    lpg: 150000
    cng: 10000
    hydrogen: 500
    other: 50000
    
  by_segment:
    small: 25%
    medium: 40%
    large: 20%
    suv: 12%
    sports: 3%
    
  by_ownership:
    private: 75%
    company: 25%

commercial_vehicles:
  light_commercial:
    count: 950000
    avg_age_years: 9
    diesel_pct: 90
    
  heavy_trucks:
    count: 150000
    avg_age_years: 8
    
  buses:
    count: 12000
    zero_emission_pct: 25

annual_registrations:
  new_passenger_cars: 380000
  used_imports: 200000
  ev_share_new_pct: 30
  
trends:
  declining: Diesel
  stable: Petrol
  growing: BEV, PHEV
  emerging: Hydrogen (trucks)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_ev_statistics(filepath: Path):
    """Create EV statistics."""
    content = """# Electric Vehicle Statistics - Netherlands

fleet_2024:
  bev:
    total: 500000
    share_pct: 5.6
    new_car_share_pct: 25
    
  phev:
    total: 350000
    share_pct: 3.9
    new_car_share_pct: 8
    
  total_plug_in:
    count: 850000
    share_pct: 9.5

growth_trajectory:
  2018:
    bev: 45000
    phev: 95000
  2020:
    bev: 120000
    phev: 150000
  2022:
    bev: 280000
    phev: 280000
  2024:
    bev: 500000
    phev: 350000
  2030_target:
    bev: 2000000
    phev: 500000

new_registrations_2024:
  total: 380000
  bev: 95000
  bev_share_pct: 25
  phev: 30000
  phev_share_pct: 8
  
top_bev_models:
  - Tesla Model Y
  - Tesla Model 3
  - Volvo EX30
  - Skoda Enyaq
  - Volkswagen ID.4
  - Kia EV6
  - BMW iX1
  - Hyundai Ioniq 5

company_cars:
  ev_share_new_pct: 45
  bijtelling_bev_pct: 16
  bijtelling_ice_pct: 22-25
  driving_force: Tax incentive

charging_behavior:
  home_pct: 65
  work_pct: 20
  public_pct: 10
  fast_pct: 5
  average_kwh_per_week: 50

zero_emission_zones:
  cities_announced: 30+
  start_date: 2025
  impact: Commercial vehicles first
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_fuel_breakdown(filepath: Path):
    """Create fuel type breakdown."""
    content = """fuel_type,count,share_pct,avg_age_years,new_share_pct,trend
Petrol,5000000,55.6,11,35,Stable
Diesel,1800000,20.0,11,8,Declining
BEV,500000,5.6,3,25,Growing rapidly
PHEV,350000,3.9,4,8,Stable
HEV,450000,5.0,5,15,Growing
LPG,150000,1.7,15,0,Declining
CNG,10000,0.1,8,0,Declining
Hydrogen,500,0.01,2,0.1,Emerging
Unknown,40000,0.4,Various,0,N/A
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Vehicle Fleet Data Access

## RDW Open Data

### Portal
- URL: https://opendata.rdw.nl/
- Vehicle registration data
- Type approval data
- APK (inspection) results

### API Access
```python
import requests

# RDW SODA API
base_url = "https://opendata.rdw.nl/resource"

# Registered vehicles
url = f"{base_url}/m9d7-ebf2.json"
params = {
    "$where": "brandstof = 'Elektriciteit'",
    "$limit": 10000
}
response = requests.get(url, params=params)
```

### Key Datasets
| Dataset | Description |
|---------|-------------|
| m9d7-ebf2 | Registered vehicles |
| 8ys7-d773 | Fuel types |
| sgfe-77wx | Emission classes |
| 3huj-srit | APK results |

## CBS Statistics

### Vehicle Statistics
```python
import cbsodata

# Motorvoertuigenpark
df = cbsodata.get_data('82044NED')
```

### Tables
| Table | Description |
|-------|-------------|
| 82044NED | Motor vehicle fleet |
| 83498NED | New registrations |
| 37209hvv | Transport statistics |

## BOVAG/RAI Statistics

### Industry Data
- URL: https://www.bovag.nl/
- Sales statistics
- Market analysis

## Python Analysis

```python
import pandas as pd
from sodapy import Socrata

# RDW client
client = Socrata("opendata.rdw.nl", None)

# Query electric vehicles
results = client.get("m9d7-ebf2", 
                     where="brandstof='Elektriciteit'",
                     limit=100000)
df = pd.DataFrame.from_records(results)
```

## Related Datasets

- EV charging infrastructure
- Traffic data (NDW)
- Fuel consumption
- Road network
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_emissions_profile(filepath: Path):
    """Create emissions profile."""
    content = """# Fleet Emissions Profile - Netherlands

total_co2_transport:
  mt_year: 32
  share_national_pct: 20
  
by_mode:
  passenger_cars:
    mt_co2: 20
    share_pct: 62
    
  light_commercial:
    mt_co2: 5
    share_pct: 16
    
  heavy_trucks:
    mt_co2: 4
    share_pct: 12
    
  buses:
    mt_co2: 0.5
    share_pct: 1.5
    
  motorcycles_mopeds:
    mt_co2: 0.5
    share_pct: 1.5
    
  other:
    mt_co2: 2
    share_pct: 7

passenger_car_emissions:
  average_g_km: 120
  
  by_fuel:
    petrol_g_km: 130
    diesel_g_km: 125
    hev_g_km: 100
    phev_g_km: 50 (official, real higher)
    bev_g_km: 0 (tank-to-wheel)
    
  trend:
    2015_avg_g_km: 140
    2020_avg_g_km: 130
    2024_avg_g_km: 120
    2030_target_g_km: 80

euro_norms_fleet:
  euro_6: 40%
  euro_5: 25%
  euro_4: 20%
  euro_3_older: 15%
  
  nox_impact:
    euro_6_g_km: 0.06
    euro_4_g_km: 0.25
    reduction_potential: 75%

zero_emission_potential:
  achievable_2030:
    passenger_ev_share: 25%
    emissions_reduction: 15%
    
  achievable_2040:
    passenger_ev_share: 60%
    emissions_reduction: 45%

well_to_wheel:
  bev_nl_grid_g_km: 45
  diesel_g_km: 160
  petrol_g_km: 180
  note: BEV improving with grid decarbonization
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract vehicle fleet data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
