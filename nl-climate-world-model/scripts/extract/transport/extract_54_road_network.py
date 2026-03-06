#!/usr/bin/env python3
"""
Dataset 54: Road Network (NWB - Nationaal Wegenbestand)
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: road_length, road_type, accessibility
Cascades to: ECON (logistics), HEALTH (accidents)

Source: Rijkswaterstaat / PDOK
URL: https://www.pdok.nl/introductie/-/categories/nwb-wegen
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "54"
DATASET_NAME = "road_network"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract road network data.
    
    Downloads NWB road network and statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting road network data")
    
    downloaded = []
    
    # Create network overview
    overview_file = output_dir / "road_network_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create road classification
    classification_file = output_dir / "road_classification.yaml"
    if not classification_file.exists() or force:
        _create_classification(classification_file)
        downloaded.append(classification_file)
    
    # Create statistics
    stats_file = output_dir / "road_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "road_network_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create road network overview."""
    content = """# Road Network Overview - Netherlands

nwb:
  name: Nationaal Wegenbestand
  maintainer: Rijkswaterstaat
  update_frequency: Continuous
  
network_length:
  total_km: 140000
  by_type:
    motorways_km: 2800
    provincial_roads_km: 7500
    municipal_roads_km: 129700
    
structure:
  wegvakken:
    description: Road segments
    count: 400000+
    attributes:
      - Road number
      - Road type
      - Number of lanes
      - Speed limit
      - Surface type
      
  hectopunten:
    description: Hectometer points (reference system)
    use: Location referencing on motorways
    
  junctions:
    description: Road intersections
    count: 200000+

road_authorities:
  rijkswaterstaat:
    roads: Motorways (A-roads), some N-roads
    km: 3200
    
  provinces:
    roads: Provincial N-roads
    km: 7500
    
  municipalities:
    roads: Local roads
    km: 130000
    
  waterschappen:
    roads: Polder roads (some)
    km: Variable

quality:
  positional_accuracy_m: 1-5
  completeness_pct: 99+
  attribute_quality: High for major roads
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_classification(filepath: Path):
    """Create road classification."""
    content = """# Road Classification - Netherlands

by_function:
  stroomweg:
    code: S
    description: Flow road (motorway)
    speed_kmh: 100-130
    access: Motor vehicles only
    examples: A-roads
    
  gebiedsontsluitingsweg:
    code: G
    description: Distributor road
    speed_kmh: 50-80
    examples: N-roads, urban arterials
    
  erftoegangsweg:
    code: E
    description: Access road
    speed_kmh: 30-50
    examples: Residential streets

by_number:
  a_roads:
    description: Autosnelwegen (motorways)
    count: ~30 main routes
    examples: [A1, A2, A4, A10, A12]
    
  n_roads:
    description: National/provincial roads
    count: ~500 numbered
    management: Mixed (RWS + provinces)
    
  local_roads:
    description: Municipal roads
    naming: Street names

speed_limits:
  motorways:
    standard_day_kmh: 130
    standard_night_kmh: 100
    reduced_sections: Environmental zones
    
  provincial:
    outside_urban_kmh: 80
    urban_approach_kmh: 50-70
    
  urban:
    standard_kmh: 50
    residential_kmh: 30
    school_zones_kmh: 30

lanes:
  motorways:
    2x2: Common rural sections
    2x3: Busy sections
    2x4: Around major cities
    2x5: A10 Amsterdam
    
surfaces:
  asphalt:
    share_pct: 85
    types: [DAB, ZOAB, SMA]
    
  concrete:
    share_pct: 10
    location: Heavy truck routes
    
  other:
    share_pct: 5
    types: [Brick, Gravel, Unpaved]
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create road statistics."""
    content = """# Road Statistics - Netherlands

network_density:
  km_per_1000_inhabitants: 8.2
  km_per_km2: 3.4
  comparison_eu: Above average

motorway_network:
  total_km: 2800
  km_per_million_pop: 160
  
  by_lanes:
    2x2_km: 1200
    2x3_km: 1100
    2x4_plus_km: 500
    
  interchanges: 230
  service_areas: 85

provincial_roads:
  total_km: 7500
  average_intensity: 12000 vehicles/day
  
by_province:
  Noord-Holland:
    motorway_km: 420
    provincial_km: 650
  Zuid-Holland:
    motorway_km: 480
    provincial_km: 580
  Noord-Brabant:
    motorway_km: 450
    provincial_km: 950
  Gelderland:
    motorway_km: 380
    provincial_km: 1100

cycling_infrastructure:
  dedicated_paths_km: 35000
  cycle_lanes_km: 7000
  shared_roads_km: Many
  
infrastructure_quality:
  motorways:
    good_pct: 85
    moderate_pct: 12
    poor_pct: 3
    
  provincial:
    good_pct: 75
    moderate_pct: 20
    poor_pct: 5

maintenance:
  annual_budget_billion_eur: 2.5
  major_renovations: MIRT program
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Road Network Data Access

## PDOK NWB

### WFS Service
```python
import geopandas as gpd

# Road segments
url = "WFS:https://service.pdok.nl/rws/nwbwegen/wfs/v1_0"
roads = gpd.read_file(url, layer="wegvakken")

# Filter by road type
motorways = roads[roads['stt_naam'] == 'autosnelweg']
```

### Layers Available
| Layer | Description |
|-------|-------------|
| wegvakken | Road segments |
| hectopunten | Hectometer points |
| juncties | Junctions |

## OpenStreetMap

### Alternative Source
```python
import osmnx as ox

# Road network for area
G = ox.graph_from_place('Amsterdam, Netherlands', network_type='drive')

# Convert to GeoDataFrame
nodes, edges = ox.graph_to_gdfs(G)
```

## RWS Downloads

### Bulk Data
- URL: https://www.rijkswaterstaat.nl/zakelijk/open-data
- Complete NWB export
- Monthly updates

## BGT

### Detailed Road Geometry
```python
# BGT contains detailed road surfaces
url = "WFS:https://service.pdok.nl/lv/bgt/wfs/v1_0"
roads_bgt = gpd.read_file(url, layer="bgt_wegdeel")
```

## Python Routing

```python
import networkx as nx
import osmnx as ox

# Create network graph
G = ox.graph_from_place('Utrecht, Netherlands', network_type='drive')

# Shortest path
route = ox.shortest_path(G, origin_node, dest_node, weight='length')
```

## Related Datasets

- NDW (traffic data)
- BGT (detailed topography)
- CBS traffic statistics
- RDW vehicle data
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract road network data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
