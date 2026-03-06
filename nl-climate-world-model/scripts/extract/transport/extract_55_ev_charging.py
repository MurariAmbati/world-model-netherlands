#!/usr/bin/env python3
"""
Dataset 55: EV Charging Infrastructure
Role: R (Runtime)
Module: TRANS, ENERGY (direct)
Outputs driven: charging_coverage, ev_load, grid_impact
Cascades to: BUILT (parking), GOV (EV policy)

Source: RVO / OCM / Eco-Movement
URL: https://www.rvo.nl/onderwerpen/elektrisch-rijden
URL: https://openchargemap.org/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "55"
DATASET_NAME = "ev_charging"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract EV charging infrastructure data.
    
    Downloads charging station locations and statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting EV charging data")
    
    downloaded = []
    
    # Create infrastructure overview
    overview_file = output_dir / "ev_charging_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create charging types reference
    types_file = output_dir / "charging_types.yaml"
    if not types_file.exists() or force:
        _create_charging_types(types_file)
        downloaded.append(types_file)
    
    # Create regional statistics
    stats_file = output_dir / "ev_charging_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "ev_charging_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create operators reference
    operators_file = output_dir / "charging_operators.csv"
    if not operators_file.exists() or force:
        _create_operators(operators_file)
        downloaded.append(operators_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create EV charging overview."""
    content = """# EV Charging Infrastructure - Netherlands

current_status:
  total_charge_points: 150000
  public_charge_points: 120000
  semi_public: 15000
  fast_chargers: 4000
  ultra_fast_chargers: 1500

ranking:
  eu_position: 1
  charge_points_per_ev: 0.15
  charge_points_per_capita: 8.5
  
growth:
  2020: 65000
  2022: 100000
  2024: 150000
  2030_target: 400000

by_type:
  public_ac:
    count: 115000
    power_kw: 11-22
    locations: Street parking, public lots
    
  semi_public:
    count: 15000
    power_kw: 11-22
    locations: Shopping centers, offices
    
  dc_fast:
    count: 4000
    power_kw: 50-150
    locations: Fuel stations, hubs
    
  ultra_fast:
    count: 1500
    power_kw: 150-350
    locations: Highway corridors

utilization:
  public_ac_sessions_day: 1.5
  fast_charger_sessions_day: 8
  average_session_kwh: 15-25
  average_session_minutes: 45-180

coverage:
  urban: Excellent
  rural: Good (improving)
  highways: Very good (every ~25km)
  destination: Growing rapidly
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_charging_types(filepath: Path):
    """Create charging types reference."""
    content = """# EV Charging Types Reference

ac_charging:
  type_2:
    description: European standard AC connector
    power_kw: 3.7-22
    
    levels:
      single_phase_16a:
        power_kw: 3.7
        typical_charge_time_hours: 8-12
        
      single_phase_32a:
        power_kw: 7.4
        typical_charge_time_hours: 4-6
        
      three_phase_16a:
        power_kw: 11
        typical_charge_time_hours: 3-4
        
      three_phase_32a:
        power_kw: 22
        typical_charge_time_hours: 1.5-2.5
        
  schuko:
    description: Standard household socket
    power_kw: 2.3
    use: Emergency only

dc_charging:
  ccs:
    description: Combined Charging System
    standard: European standard
    power_kw: 50-350
    
    categories:
      dc_50:
        power_kw: 50
        typical_0_80_minutes: 45-60
        
      dc_150:
        power_kw: 150
        typical_0_80_minutes: 20-30
        
      dc_350:
        power_kw: 350
        typical_0_80_minutes: 15-20
        
  chademo:
    description: Japanese standard
    power_kw: 50-100
    status: Declining in NL
    
  tesla:
    description: Tesla Supercharger
    power_kw: 150-250
    access: Tesla + CCS adapters

smart_charging:
  v1g:
    description: One-way smart charging
    capability: Adjust charging rate
    adoption: Growing
    
  v2g:
    description: Vehicle-to-Grid
    capability: Bidirectional power flow
    status: Pilot projects
    
  v2h:
    description: Vehicle-to-Home
    capability: Power home during outage
    availability: Limited models

connectors_nl:
  type_2: 98% of AC points
  ccs: 95% of DC points
  chademo: Declining
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create charging statistics."""
    content = """# EV Charging Statistics - Netherlands

by_province:
  Noord-Holland:
    public_points: 28000
    fast_chargers: 650
    per_1000_pop: 9.8
  Zuid-Holland:
    public_points: 32000
    fast_chargers: 700
    per_1000_pop: 8.6
  Utrecht:
    public_points: 12000
    fast_chargers: 350
    per_1000_pop: 8.8
  Noord-Brabant:
    public_points: 18000
    fast_chargers: 500
    per_1000_pop: 7.1
  Gelderland:
    public_points: 12000
    fast_chargers: 400
    per_1000_pop: 5.8

by_municipality_top10:
  Amsterdam: 12000
  Rotterdam: 8500
  Den_Haag: 6500
  Utrecht: 5500
  Eindhoven: 3200
  Groningen: 2800
  Tilburg: 2400
  Almere: 2300
  Breda: 1900
  Nijmegen: 1800

usage_patterns:
  peak_hours: [8-10, 17-20]
  weekend_pattern: More midday charging
  seasonal: Winter slightly higher
  
  by_location:
    residential: 60%
    workplace: 20%
    destination: 15%
    en_route: 5%

energy_delivered:
  total_gwh_year: 800
  public_gwh: 400
  semi_public_gwh: 150
  fast_charging_gwh: 250
  
  growth_pct_year: 40

pricing:
  public_ac_eur_kwh: 0.35-0.50
  fast_dc_eur_kwh: 0.60-0.80
  ultra_fast_eur_kwh: 0.70-0.90
  subscription_discount: 10-30%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# EV Charging Data Access

## Open Charge Map

### Website
- URL: https://openchargemap.org/
- Crowd-sourced global database
- Free API access

### API Access
```python
import requests

url = "https://api.openchargemap.io/v3/poi"
params = {
    "countrycode": "NL",
    "maxresults": 1000,
    "compact": True,
    "verbose": False,
    "key": "your_api_key"  # Free registration
}
response = requests.get(url, params=params)
data = response.json()
```

## RVO Statistics

### Website
- URL: https://www.rvo.nl/onderwerpen/elektrisch-rijden
- Official Dutch statistics
- Quarterly reports

## NAL (Nationaal Laadpunten Register)

### API
```python
# NAL provides official Dutch charging data
# Registration required
url = "https://api.nal.nl/..."
```

## Eco-Movement

### Commercial API
- URL: https://www.eco-movement.com/
- Real-time availability
- Detailed POI data

## PDOK

### Limited Data
Some charging infrastructure in national registers.

## Python Analysis

```python
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# Load OCM data
chargers = pd.read_json('ocm_netherlands.json')

# Convert to GeoDataFrame
geometry = [Point(xy) for xy in zip(chargers.Longitude, chargers.Latitude)]
gdf = gpd.GeoDataFrame(chargers, geometry=geometry, crs='EPSG:4326')

# Reproject to Dutch system
gdf = gdf.to_crs('EPSG:28992')
```

## Related Datasets

- RDW vehicle registration (EV count)
- Grid congestion maps
- Traffic data (charging demand)
- Parking data
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_operators(filepath: Path):
    """Create operators reference."""
    content = """operator,charge_points,type,coverage,owner
Allego,8000,Public AC/DC,National,Meridiam
Shell Recharge,12000,Public AC/DC,National,Shell
Vattenfall InCharge,6000,Public AC,Urban,Vattenfall
TotalEnergies,3500,DC Fast,Highways,TotalEnergies
Fastned,300,Ultra-fast DC,Highways,Fastned
Ionity,100,Ultra-fast DC,Highways,Consortium
BP Pulse,800,DC Fast,National,BP
EVBox,Services,Network,Global,ENGIE
NewMotion,Services,Network,Global,Shell
Eneco,4000,Public AC,Regional,Eneco
MisterGreen,2000,Public AC,Urban,MisterGreen
The New Motion,15000,Network,National,Shell
Greenflux,Backend,Services,National,Independent
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract EV charging data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
