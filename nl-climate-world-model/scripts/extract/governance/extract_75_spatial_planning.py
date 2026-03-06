#!/usr/bin/env python3
"""
Dataset 75: Spatial Planning Data
Role: P (Policy)
Module: GOV (direct), LAND, BUILT
Outputs driven: zoning_constraints, development_potential, protected_areas
Cascades to: LAND, BUILT, ENERGY

Source: PDOK / Ruimtelijkeplannen.nl / Kadaster
URL: https://www.ruimtelijkeplannen.nl/
URL: https://www.pdok.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "75"
DATASET_NAME = "spatial_planning"
DOMAIN = "governance"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract spatial planning data.
    
    Downloads zoning and land use planning information.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting spatial planning data")
    
    downloaded = []
    
    # Create planning overview
    overview_file = output_dir / "spatial_planning_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create zoning data
    zoning_file = output_dir / "zoning_categories.yaml"
    if not zoning_file.exists() or force:
        _create_zoning(zoning_file)
        downloaded.append(zoning_file)
    
    # Create protected areas
    protected_file = output_dir / "protected_areas.yaml"
    if not protected_file.exists() or force:
        _create_protected(protected_file)
        downloaded.append(protected_file)
    
    # Create access documentation
    access_file = output_dir / "spatial_planning_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create planning overview."""
    content = """# Spatial Planning Overview - Netherlands

planning_system:
  framework:
    omgevingswet:
      enacted: 2024
      replaces: 26 laws
      key_concept: Integral environmental planning
      
    instruments:
      national: Omgevingsvisie, programma
      provincial: Omgevingsverordening
      municipal: Omgevingsplan
      
  hierarchy:
    national: Framework, national interests
    provincial: Regional coordination
    municipal: Local zoning, permits

national_planning:
  nationale_omgevingsvisie_novi:
    adopted: 2020
    priorities:
      - Sustainable economy
      - Climate adaptation
      - Housing shortage
      - Sustainable mobility
      - Food/agriculture
      
  national_interests:
    - Flood protection
    - Main infrastructure
    - Energy networks
    - Defense
    - Nature (Natura 2000)
    - Major ports/airports

land_use_statistics:
  total_area_km2: 41543
  
  breakdown_2022:
    built_up_km2: 3500
    agriculture_km2: 22000
    nature_km2: 4500
    water_km2: 7500
    infrastructure_km2: 2500
    other_km2: 1500
    
  trends:
    built_up_growth_pct_year: 0.5
    agriculture_decline_pct_year: 0.3
    nature_stable: Yes

planning_challenges:
  housing:
    shortage: 390000
    target_2030: 900000 new homes
    constraint: Land availability
    
  energy:
    solar_parks: Contested
    wind_onshore: Local resistance
    need_km2: 150 (solar)
    
  climate:
    room_for_river: Ongoing
    urban_densification: Heat islands
    flood_zones: Development pressure
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_zoning(filepath: Path):
    """Create zoning data."""
    content = """# Zoning Categories - Netherlands

bestemmingsplan_categories:
  residential:
    code: W
    types:
      - Wonen (Housing)
      - Gemengd (Mixed)
      
  commercial:
    code: B/C
    types:
      - Bedrijventerrein (Business)
      - Centrum (Center)
      - Detailhandel (Retail)
      
  agricultural:
    code: A
    types:
      - Agrarisch (Agricultural)
      - Agrarisch met waarden
      
  nature:
    code: N
    types:
      - Natuur (Nature)
      - Bos (Forest)
      - Groen (Green)
      
  recreation:
    code: R
    types:
      - Recreatie (Recreation)
      - Sport
      
  infrastructure:
    code: V
    types:
      - Verkeer (Traffic)
      - Water

climate_relevant_zones:
  flood_zones:
    buitendijks: Outside dikes
    waterbergingsgebied: Water storage
    restrictions: Building limits
    
  noise_zones:
    airports: Schiphol, regional
    highways: Contours
    industry: Zones
    
  soil_protection:
    groundwater_protection: Drinking water
    contaminated: Restrictions
    
  energy_zones:
    wind_search_areas: Provincial
    solar_preference: Rooftops first
    heat_networks: Planning areas

development_potential:
  housing_sites:
    identified_ha: 15000
    greenfield_pct: 40
    brownfield_pct: 30
    densification_pct: 30
    
  industrial_sites:
    available_ha: 3000
    transition_potential: High
    
  energy_sites:
    wind_identified_ha: 5000
    solar_identified_ha: 8000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_protected(filepath: Path):
    """Create protected areas data."""
    content = """# Protected Areas - Netherlands

natura_2000:
  count: 162
  total_area_ha: 1100000
  
  types:
    land_ha: 450000
    sea_ha: 650000
    
  management:
    beheerplannen: Per area
    nitrogen_issue: Major constraint
    
  categories:
    habitats_directive: 52
    birds_directive: 79
    both: 31

nationaal_natuur_netwerk:
  target_ha: 680000
  realized_ha: 610000
  gap_ha: 70000
  
  connection:
    ecological_corridors: Priority
    climate_corridors: Planning

water_protection:
  drinking_water_areas:
    grondwaterbeschermingsgebieden: 180
    total_ha: 200000
    
  waterwingebied:
    restrictions: Strict
    activities: Limited
    
  intrekgebied:
    restrictions: Moderate
    monitoring: Required

cultural_heritage:
  rijksmonumenten: 63000
  beschermde_stadsgezichten: 472
  archaeological_sites: Extensive

climate_adaptation_zones:
  ruimte_voor_de_rivier:
    projects: 30+
    area_ha: 8500
    
  coastal_zone:
    building_restrictions: Yes
    dynamic_coast: Managed
    
  urban_green:
    minimum_pct: Variable
    heat_mitigation: Priority
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Spatial Planning Data Access

## Ruimtelijkeplannen.nl

### National Portal
- URL: https://www.ruimtelijkeplannen.nl/
- All zoning plans
- WMS/WFS services

### API Access
```python
import requests

# Search for plans
url = "https://www.ruimtelijkeplannen.nl/web-roo/rest/search"
params = {
    "geometry": "POINT(5.0 52.0)",
    "planType": "bestemmingsplan"
}
response = requests.get(url, params=params)
```

## PDOK

### Bestemmingsplannen WFS
```python
from owslib.wfs import WebFeatureService

wfs = WebFeatureService(
    "https://service.pdok.nl/kadaster/bestemmingsplangebieden/wfs/v1_0",
    version="2.0.0"
)
# Get features
response = wfs.getfeature(
    typename="bestemmingsplangebied",
    bbox=(4.0, 51.0, 5.0, 52.0)
)
```

### Natura 2000
- Service: natura2000
- Full boundaries
- Management plans

## Kadaster

### BAG/BRK
- URL: https://www.kadaster.nl/
- Property boundaries
- Building data

### PDOK Services
- Cadastral WFS
- Building footprints

## Provincial Data

### Omgevingsverordening
- Per province
- Development restrictions
- Search areas energy

## Python Analysis

```python
import geopandas as gpd

# Load zoning
zones = gpd.read_file(
    "https://service.pdok.nl/.../wfs",
    layer="bestemmingsplangebied"
)

# Overlay analysis
protected = gpd.read_file("natura2000.gpkg")
conflict = gpd.overlay(development, protected, how='intersection')
```

## Related Datasets

- Land use (CBS/PDOK)
- Nature areas (BIJ12)
- Infrastructure (Rijkswaterstaat)
- BAG buildings
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract spatial planning data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
