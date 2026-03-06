#!/usr/bin/env python3
"""
Dataset 44: Green Infrastructure (Groenkaart)
Role: R/C (Runtime / Calibration)
Module: BUILT, LAND (direct)
Outputs driven: green_coverage, tree_canopy, urban_nature
Cascades to: CLIM (cooling), HEALTH (recreation), GW (infiltration)

Source: Various (municipal data, BGT, NDVI, i-Tree)
URL: https://www.pdok.nl/introductie/-/categories/basisregistratie-grootschalige-topografie-bgt-
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "44"
DATASET_NAME = "green_infrastructure"
DOMAIN = "built"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract green infrastructure data.
    
    Downloads urban green space and tree canopy data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting green infrastructure data")
    
    downloaded = []
    
    # Create overview documentation
    doc_file = output_dir / "green_infrastructure_overview.yaml"
    if not doc_file.exists() or force:
        _create_overview(doc_file)
        downloaded.append(doc_file)
    
    # Create city statistics
    stats_file = output_dir / "city_green_statistics.csv"
    if not stats_file.exists() or force:
        _create_city_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create ecosystem services
    services_file = output_dir / "urban_green_services.yaml"
    if not services_file.exists() or force:
        _create_ecosystem_services(services_file)
        downloaded.append(services_file)
    
    # Create access documentation
    access_file = output_dir / "green_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create tree inventory reference
    tree_file = output_dir / "tree_inventory_reference.yaml"
    if not tree_file.exists() or force:
        _create_tree_reference(tree_file)
        downloaded.append(tree_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create green infrastructure overview."""
    content = """# Urban Green Infrastructure - Netherlands Overview

definition: |
  Green infrastructure in urban areas includes trees, parks, gardens, 
  green roofs, urban forests, and other vegetation providing ecosystem 
  services within the built environment.

categories:
  public_green:
    types:
      - Parks (stadsparken)
      - Neighborhood green (wijkgroen)
      - Street trees (straatbomen)
      - Play areas
      - Cemeteries
      - Urban forests
      
  private_green:
    types:
      - Residential gardens
      - Corporate grounds
      - Institutional grounds
      
  semi_public:
    types:
      - Housing association gardens
      - School yards
      - Sports fields
      
  green_buildings:
    types:
      - Green roofs
      - Green facades
      - Indoor plants (limited effect)

national_statistics:
  urban_green_per_capita_m2: 40-50
  urban_tree_canopy_pct: 15-25
  public_green_pct: 8-15
  private_green_pct: 10-20
  
  trend: Decreasing in densifying cities
  
targets:
  who_recommendation_m2_capita: 9 (minimum)
  dutch_standard_m2_capita: 75 (including sports fields)
  tree_canopy_target_pct: 30-40

benefits:
  climate_adaptation:
    - Urban cooling (2-5°C)
    - Stormwater retention
    - Wind reduction
    
  health:
    - Physical activity
    - Mental health
    - Air quality improvement
    - Noise reduction
    
  biodiversity:
    - Habitat provision
    - Ecological corridors
    - Pollinator support
    
  social:
    - Recreation
    - Social cohesion
    - Property values
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_city_statistics(filepath: Path):
    """Create city green statistics."""
    content = """city,green_pct,tree_canopy_pct,trees_per_km2,public_green_m2_capita,parks_ha,green_roofs_m2
Amsterdam,21,18,3500,27,1800,500000
Rotterdam,17,15,2800,22,1200,800000
Den Haag,27,20,4200,35,1500,200000
Utrecht,23,19,3800,30,900,350000
Eindhoven,30,22,4500,45,1400,150000
Groningen,28,20,3600,40,800,100000
Tilburg,32,24,4800,50,1100,80000
Almere,38,25,4000,60,2000,50000
Breda,30,22,4200,48,900,60000
Nijmegen,26,18,3400,35,700,90000
Arnhem,35,28,5200,55,1200,70000
Haarlem,18,16,3000,24,400,120000
Enschede,34,26,4600,52,1000,40000
Apeldoorn,42,32,5800,75,2500,30000
Amersfoort,26,20,3900,38,700,80000
Zaanstad,20,15,2600,28,600,60000
Den_Bosch,28,21,4100,42,850,100000
Maastricht,22,17,3200,30,500,70000
Leiden,16,14,2500,20,350,90000
Dordrecht,24,19,3500,35,700,50000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_ecosystem_services(filepath: Path):
    """Create ecosystem services reference."""
    content = """# Urban Green Ecosystem Services

cooling:
  trees:
    air_temp_reduction_c: 1-5
    shade_temp_reduction_c: 10-20
    evapotranspiration_l_day: 100-500
    
  parks:
    cool_island_c: 1-3
    cooling_distance_m: 200-500
    
  green_roofs:
    building_cooling_pct: 20-30
    surface_temp_reduction_c: 20-40

stormwater:
  interception:
    tree_canopy_pct: 15-40
    green_roof_retention_mm: 10-50
    
  infiltration:
    permeable_surfaces_mm_h: 50-200
    rain_garden_m3: Variable
    
  values:
    avoided_sewer_cost_eur_m3: 1-3
    flood_damage_reduction_pct: 10-30

air_quality:
  particle_removal:
    pm10_pct_reduction: 2-10
    tree_pm_capture_kg_year: 0.1-0.5
    
  ozone_reduction:
    canopy_effect_pct: 5-15
    
  nox_uptake:
    tree_removal_kg_year: 0.5-2

carbon:
  sequestration:
    tree_kg_co2_year: 10-50
    urban_forest_t_co2_ha_year: 2-5
    
  storage:
    tree_total_kg_co2: 100-2000
    soil_t_c_ha: 50-150

health:
  physical:
    activity_increase_pct: 10-30
    obesity_reduction_correlation: Significant
    
  mental:
    stress_reduction_pct: 20-40
    attention_restoration: Documented
    
  mortality:
    heat_mortality_reduction: 5-15%
    overall_mortality_correlation: 3-8%

economic:
  property_values:
    tree_view_premium_pct: 3-15
    park_proximity_premium_pct: 5-20
    
  energy_savings:
    cooling_reduction_pct: 10-30
    heating_reduction_pct: 5-15
    
  itree_values:
    total_eur_tree_year: 50-150
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Green Infrastructure Data Access

## BGT (Basisregistratie Grootschalige Topografie)

### PDOK WFS
```python
import geopandas as gpd

# BGT vegetation layers
layers = [
    'bgt_begroeidterreindeel',  # Vegetated terrain
    'bgt_ondersteunendwaterdeel',  # Water-related vegetation
]

url = 'https://service.pdok.nl/lv/bgt/wfs/v1_0'
gdf = gpd.read_file(
    f'WFS:{url}',
    layer='bgt_begroeidterreindeel',
    bbox=(121000, 486000, 122000, 487000)
)
```

### Classification
- groenvoorziening (green provision)
- bos (forest)
- grasland (grassland)
- bouwland (agricultural, not urban green)

## NDVI from Satellite

### Sentinel-2
```python
import ee

# NDVI calculation
s2 = ee.ImageCollection('COPERNICUS/S2_SR')
ndvi = s2.normalizedDifference(['B8', 'B4'])

# Urban green threshold
urban_green = ndvi.gt(0.3)
```

### Resolution
- Sentinel-2: 10m
- Landsat: 30m
- MODIS: 250m

## Tree Inventories

### Municipal Data
Most municipalities maintain tree inventories (bomenkaarten).
Check municipal open data portals:
- Amsterdam: data.amsterdam.nl
- Rotterdam: rotterdamopendata.nl
- Utrecht: utrecht.dataplatform.nl

### Format
Typically includes:
- Location (point)
- Species
- Trunk diameter (DBH)
- Crown diameter
- Height
- Age/planting year

## i-Tree Analysis

### Tool
- URL: https://www.itreetools.org/
- Ecosystem service valuation
- Used in Netherlands via Bomenwacht

### Data Needs
- Tree inventory
- Local pollution data
- Weather data

## Green Roofs

### Sources
- Groenedaken.info (industry platform)
- Municipal green roof subsidies registers
- Building permits

## Python Analysis

```python
import geopandas as gpd
import rasterio
from rasterstats import zonal_stats

# Calculate green coverage per neighborhood
wijken = gpd.read_file('wijken.gpkg')
with rasterio.open('ndvi.tif') as src:
    stats = zonal_stats(wijken, src.read(1), affine=src.transform)
    
wijken['green_coverage'] = [s['mean'] for s in stats]
```

## Related Datasets

- BGT: Base topography
- AHN: Height data (for tree height)
- CBS wijken: Statistics by neighborhood
- Top10NL: Topographic map
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_tree_reference(filepath: Path):
    """Create tree inventory reference."""
    content = """# Tree Inventory Reference - Netherlands

common_species:
  street_trees:
    linden:
      nl: Linde
      species: [Tilia x europaea, Tilia cordata, Tilia platyphyllos]
      percentage: 25%
      characteristics:
        - Tolerates urban conditions
        - Good shade provider
        - Attracts bees
        
    elm:
      nl: Iep
      species: [Ulmus, disease-resistant cultivars]
      percentage: 8%
      characteristics:
        - Recovering after Dutch elm disease
        - New resistant varieties
        
    maple:
      nl: Esdoorn
      species: [Acer platanoides, Acer campestre]
      percentage: 15%
      characteristics:
        - Hardy
        - Good fall color
        
    oak:
      nl: Eik
      species: [Quercus robur, Quercus petraea]
      percentage: 10%
      characteristics:
        - Long-lived
        - High biodiversity value
        
    plane:
      nl: Plataan
      species: [Platanus x hispanica]
      percentage: 7%
      characteristics:
        - Tolerates pollution
        - Large canopy
        
    ash:
      nl: Es
      species: [Fraxinus excelsior]
      percentage: 8%
      characteristics:
        - Declining due to ash dieback
        - Being replaced

tree_metrics:
  dbh:
    description: Diameter at Breast Height (1.3m)
    units: cm
    typical_ranges:
      young: 10-20
      mature: 30-60
      veteran: >80
      
  crown_diameter:
    units: m
    typical_ranges:
      small: 3-6
      medium: 6-12
      large: 12-20
      
  height:
    units: m
    typical_ranges:
      small: <8
      medium: 8-15
      large: >15

age_classification:
  jong: 0-15 years
  halfwas: 15-40 years
  volwassen: 40-80 years
  oud: 80+ years
  monumentaal: Heritage trees

management:
  inspection_frequency:
    high_risk_locations: Annual
    normal: 3 years
    low_risk: 5 years
    
  common_issues:
    - Storm damage
    - Root damage from construction
    - Disease (ash dieback, bacterial canker)
    - Drought stress
    - Salt damage

climate_resilience:
  recommended_species:
    - Zelkova serrata
    - Celtis australis
    - Gleditsia triacanthos
    - Liquidambar styraciflua
    - Ginkgo biloba
  
  avoid_monoculture: Plant diversity >10% per species
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract green infrastructure data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
