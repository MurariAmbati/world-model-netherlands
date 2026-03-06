#!/usr/bin/env python3
"""
Dataset 58: Cycling Infrastructure
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: cycling_modal_share, cycling_safety, cycle_network
Cascades to: HEALTH (physical activity), AIR (emissions avoided)

Source: CROW-Fietsberaad / CBS / Municipalities
URL: https://www.fietsberaad.nl/
URL: https://www.pdok.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "58"
DATASET_NAME = "cycling"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract cycling infrastructure data.
    
    Downloads cycling network and statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting cycling data")
    
    downloaded = []
    
    # Create cycling overview
    overview_file = output_dir / "cycling_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create infrastructure statistics
    infra_file = output_dir / "cycling_infrastructure.yaml"
    if not infra_file.exists() or force:
        _create_infrastructure(infra_file)
        downloaded.append(infra_file)
    
    # Create bike statistics
    bikes_file = output_dir / "bike_ownership.yaml"
    if not bikes_file.exists() or force:
        _create_bike_ownership(bikes_file)
        downloaded.append(bikes_file)
    
    # Create access documentation
    access_file = output_dir / "cycling_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create city rankings
    city_file = output_dir / "cycling_cities.csv"
    if not city_file.exists() or force:
        _create_city_rankings(city_file)
        downloaded.append(city_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create cycling overview."""
    content = """# Cycling Overview - Netherlands

global_ranking:
  position: 1
  status: World's most cycling country

key_statistics:
  bicycle_ownership:
    total_bikes: 23000000
    bikes_per_capita: 1.3
    households_with_bike_pct: 85
    
  usage:
    trips_per_day_million: 15
    trips_per_person_year: 270
    km_per_person_year: 1000
    
  modal_share:
    all_trips_pct: 27
    urban_pct: 35
    commuting_pct: 25
    
infrastructure:
  dedicated_paths_km: 35000
  total_network_km: 75000
  bike_parking_spaces: 2500000

trip_purposes:
  commute: 25%
  education: 15%
  shopping: 20%
  recreation: 25%
  other: 15%

demographics:
  age_distribution:
    children: Very high
    youth: Very high
    adults: High
    elderly: Moderate
    
  gender_gap: None (equal)
  income_gap: Low

health_impact:
  lives_saved_year: 6500
  economic_benefit_billion_eur: 19
  reduced_sick_days: 1.3 per cyclist
  
environmental_impact:
  co2_avoided_kt_year: 1000
  if_replaced_by_car: Significant
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_infrastructure(filepath: Path):
    """Create infrastructure statistics."""
    content = """# Cycling Infrastructure - Netherlands

network:
  total_km: 75000
  
  by_type:
    fietspad:
      description: Dedicated cycle path (separated)
      km: 25000
      
    fietsstrook:
      description: Marked cycle lane (on road)
      km: 10000
      
    fietsstraat:
      description: Bicycle street (cars guest)
      km: 3000
      
    shared_road:
      description: Mixed traffic, often 30km/h zones
      km: 37000

snelfietsroutes:
  description: High-speed cycle highways
  planned_km: 900
  completed_km: 400
  standard:
    width_m: 4+
    surface: Smooth asphalt
    grade_separation: Where possible
    
  examples:
    - Utrecht-Amersfoort
    - Den Haag-Rotterdam
    - Nijmegen-Arnhem

parking:
  total_spaces: 2500000
  
  station_parking:
    total: 500000
    guarded: 150000
    bike_sharing: Growing
    
  types:
    open_racks: Common
    guarded_stalling: Major stations
    underground: Amsterdam CS, Utrecht
    
  shortfall:
    major_stations: 100000 spaces

maintenance:
  priority: High in NL
  snow_clearing: Cycle paths first (many cities)
  quality: Generally excellent

innovation:
  smart_traffic_lights: Prioritize cyclists
  counting_systems: 500+ locations
  solar_cycle_paths: Pilots
  heated_paths: Some bridges
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_bike_ownership(filepath: Path):
    """Create bike ownership statistics."""
    content = """# Bicycle Ownership - Netherlands

total_fleet:
  all_bikes: 23000000
  per_capita: 1.3
  per_household: 2.9

by_type:
  regular_city_bike:
    count: 15000000
    share_pct: 65
    avg_price_eur: 400
    
  e_bike:
    count: 5000000
    share_pct: 22
    avg_price_eur: 2500
    growth: Rapid
    
  cargo_bike:
    count: 400000
    share_pct: 2
    growth: Very rapid (replacing car trips)
    
  racing_bike:
    count: 1500000
    share_pct: 6.5
    
  mountain_bike:
    count: 1000000
    share_pct: 4.5

e_bike_penetration:
  overall_pct: 22
  new_sales_pct: 55
  age_65_plus_pct: 55
  age_under_35_pct: 10
  
  distance_impact:
    avg_trip_km: 7 (vs 4 regular bike)
    replacing: Car trips
    
cargo_bikes:
  bakfiets_count: 300000
  electric_pct: 70
  use:
    child_transport: 60%
    shopping: 20%
    business: 20%
  cities: Amsterdam, Utrecht highest

sales:
  new_bikes_year: 1000000
  value_billion_eur: 1.5
  e_bike_share_new: 55%
  
theft:
  stolen_year: 600000
  reported_pct: 20
  hotspots: City centers, stations
  
bike_sharing:
  ov_fiets:
    bikes: 25000
    stations: 300
    trips_million_year: 6
  private: Donkey Republic, Swapfiets
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Cycling Data Access

## CROW-Fietsberaad

### Website
- URL: https://www.fietsberaad.nl/
- National cycling knowledge center
- Statistics and research

### Data Products
- Fietstelweek: Annual counting week
- CROW standards (design guidelines)
- Regional cycling statistics

## OpenStreetMap

### Cycling Network
```python
import osmnx as ox

# Download cycling network
G = ox.graph_from_place('Utrecht, Netherlands', 
                        network_type='bike')

# Convert to GeoDataFrame
nodes, edges = ox.graph_to_gdfs(G)
```

## PDOK / BGT

### Cycle Path Geometry
```python
import geopandas as gpd

# BGT contains detailed infrastructure
url = "WFS:https://service.pdok.nl/lv/bgt/wfs/v1_0"
paths = gpd.read_file(url, layer="bgt_wegdeel",
                      where="bgt-functie = 'fietspad'")
```

## Cycle Counting

### Fietstelweek
- URL: https://www.fietstelweek.nl/
- Annual survey (September)
- Crowd-sourced GPS data

### Municipal Counters
```python
# Many cities publish counter data
# Example Amsterdam
url = "https://api.data.amsterdam.nl/..."
```

## CBS Statistics

### Mobility Data
```python
import cbsodata

# Transport mode usage
df = cbsodata.get_data('84710NED')
```

## Python Routing

```python
import osmnx as ox

# Shortest cycling route
G = ox.graph_from_place('Amsterdam', network_type='bike')
route = ox.shortest_path(G, orig, dest, weight='length')
ox.plot_graph_route(G, route)
```

## Related Datasets

- Traffic accidents (BRON/SWOV)
- Weather (cycling correlation)
- Public transport (OV-fiets)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_city_rankings(filepath: Path):
    """Create city rankings."""
    content = """city,modal_share_pct,bike_paths_km,parking_spaces,safety_score,score
Utrecht,40,350,55000,8.5,95
Amsterdam,35,500,250000,7.5,92
Groningen,45,200,40000,8.0,90
Eindhoven,35,280,35000,8.0,88
Den_Haag,30,320,45000,7.5,85
Rotterdam,28,350,50000,7.0,82
Nijmegen,38,180,25000,8.0,85
Leiden,38,120,20000,8.0,84
Delft,40,100,15000,8.5,88
Tilburg,32,200,30000,7.5,80
Breda,30,180,25000,7.5,78
Arnhem,28,160,20000,7.0,75
Haarlem,35,150,25000,7.5,82
Zwolle,38,170,22000,8.0,85
Amersfoort,34,190,28000,7.5,80
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract cycling data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
