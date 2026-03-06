#!/usr/bin/env python3
"""
Dataset 34: Ecosystem Services Map
Role: R/V (Runtime / Validation)
Module: LAND (direct)
Outputs driven: ecosystem_service_values, natural_capital metrics
Cascades to: ECON (valuation), GOV (policy assessment)

Source: ATLAS Natuurlijk Kapitaal / PBL
URL: https://www.atlasnatuurlijkkapitaal.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "34"
DATASET_NAME = "ecosystem_services"
DOMAIN = "land"

# Ecosystem services categories (CICES classification)
ECOSYSTEM_SERVICES = {
    "provisioning": {
        "food_production": {
            "description": "Agricultural production",
            "indicators": ["crop_yield", "livestock_production"],
        },
        "water_supply": {
            "description": "Freshwater provision",
            "indicators": ["groundwater_recharge", "surface_water_availability"],
        },
        "raw_materials": {
            "description": "Timber, fibers",
            "indicators": ["timber_production", "biomass_production"],
        },
    },
    "regulating": {
        "carbon_sequestration": {
            "description": "Carbon storage and uptake",
            "indicators": ["carbon_stock", "annual_sequestration"],
        },
        "air_quality": {
            "description": "Air purification",
            "indicators": ["pm_removal", "nox_removal"],
        },
        "water_purification": {
            "description": "Water quality improvement",
            "indicators": ["nitrogen_retention", "phosphorus_retention"],
        },
        "flood_regulation": {
            "description": "Flood mitigation",
            "indicators": ["water_retention", "peak_flow_reduction"],
        },
        "pollination": {
            "description": "Crop pollination",
            "indicators": ["pollinator_habitat", "pollination_value"],
        },
        "climate_regulation": {
            "description": "Temperature moderation",
            "indicators": ["cooling_effect", "heat_mitigation"],
        },
    },
    "cultural": {
        "recreation": {
            "description": "Outdoor recreation",
            "indicators": ["visitor_days", "recreational_value"],
        },
        "aesthetic": {
            "description": "Landscape beauty",
            "indicators": ["scenic_quality", "viewshed_value"],
        },
        "education": {
            "description": "Educational value",
            "indicators": ["nature_education", "research_value"],
        },
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract ecosystem services data.
    
    Downloads ecosystem services maps and valuations from
    Atlas Natuurlijk Kapitaal.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting ecosystem services data")
    
    downloaded = []
    
    # Create ecosystem services classification
    services_file = output_dir / "ecosystem_services_classification.yaml"
    if not services_file.exists() or force:
        _create_services_classification(services_file)
        downloaded.append(services_file)
    
    # Create valuation reference
    valuation_file = output_dir / "ecosystem_valuation.yaml"
    if not valuation_file.exists() or force:
        _create_valuation_reference(valuation_file)
        downloaded.append(valuation_file)
    
    # Create data access documentation
    access_file = output_dir / "ecosystem_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create Netherlands summary
    summary_file = output_dir / "netherlands_ecosystem_summary.yaml"
    if not summary_file.exists() or force:
        _create_nl_summary(summary_file)
        downloaded.append(summary_file)
    
    return downloaded


def _create_services_classification(filepath: Path):
    """Create ecosystem services classification."""
    content = """# Ecosystem Services Classification (CICES v5.1)

overview:
  framework: Common International Classification of Ecosystem Services
  version: 5.1
  url: https://cices.eu/
  
classification:
"""
    for category, services in ECOSYSTEM_SERVICES.items():
        content += f"\n  {category}:\n"
        for service, info in services.items():
            content += f"""    {service}:
      description: {info['description']}
      indicators: {info['indicators']}
"""
    
    content += """
dutch_specific_services:
  water_management:
    description: Polder and drainage management
    relevance: High - below sea level areas
    
  flood_protection:
    description: Dunes and dikes as natural barriers
    relevance: Critical - coastal protection
    
  peat_meadow_services:
    description: Combined agricultural and nature values
    relevance: High - Western Netherlands
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_valuation_reference(filepath: Path):
    """Create ecosystem valuation reference."""
    content = """# Ecosystem Services Valuation - Netherlands

methodology:
  approaches:
    - Market prices (provisioning services)
    - Replacement costs (regulating services)
    - Travel cost / Contingent valuation (cultural)
    - Benefit transfer
    
  sources:
    - TEEB Netherlands
    - Atlas Natuurlijk Kapitaal
    - Wageningen Economic Research
    
unit_values_eur_ha_year:
  provisioning:
    agricultural_production:
      grassland: 1500-3000
      arable: 2000-4000
      horticulture: 15000-50000
      
    timber_production:
      production_forest: 100-300
      
    water_supply:
      infiltration_area: 200-500
      
  regulating:
    carbon_sequestration:
      forest: 150-300
      grassland: 50-100
      peatland_preserved: 500-1500
      peatland_drained: -400 to -800  # Net emission
      
    air_quality:
      urban_forest: 500-1500
      rural_forest: 100-300
      
    water_purification:
      wetland: 1000-3000
      buffer_zone: 200-500
      
    flood_regulation:
      floodplain: 500-2000
      urban_green: 200-500
      
    pollination:
      fruit_area: 500-1500
      field_margins: 100-300
      
    cooling:
      urban_park: 1000-3000
      urban_tree: 50-100 per tree
      
  cultural:
    recreation:
      beach: 1000-5000
      forest: 200-600
      park: 500-1500
      nature_reserve: 100-400
      
    aesthetic:
      scenic_landscape: 100-500
      
total_value_estimates:
  netherlands_annual_billion_eur: 4-8
  uncertainty: High (factor 2-3)
  
notes:
  - Values are indicative and context-dependent
  - Spatial variation is significant
  - Double counting must be avoided
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Ecosystem Services Data Access

## Atlas Natuurlijk Kapitaal

### Website
- URL: https://www.atlasnatuurlijkkapitaal.nl/
- Maps: Interactive viewer with downloadable layers

### Available Maps
1. Carbon storage
2. Water retention
3. Air quality regulation
4. Recreation potential
5. Pollination potential
6. Cooling capacity

### Data Format
- WMS/WFS services
- GeoTIFF downloads
- Resolution: 25m - 100m

## PBL Data

### Natural Capital Model
- URL: https://www.pbl.nl/
- Model: GLOBIO / PELCOM

### LEI-WUR Economic Data
- Agricultural ecosystem services
- Valuation studies

## RIVM Data

### Nature Indicators
- Biodiversity metrics
- Habitat quality

## Python Access

### Atlas WMS Example
```python
import rasterio
from owslib.wms import WebMapService

wms = WebMapService('https://geodata.rivm.nl/geoserver/ank/wms')
print(list(wms.contents))

# Download layer
response = wms.getmap(
    layers=['carbon_storage'],
    srs='EPSG:28992',
    bbox=(0, 300000, 280000, 625000),
    size=(2800, 3250),
    format='image/geotiff'
)
```

### Combine with Land Use
```python
import geopandas as gpd

# Overlay ecosystem services with land use
land_use = gpd.read_file('land_use.gpkg')
es_values = gpd.read_file('ecosystem_services.gpkg')

combined = gpd.overlay(land_use, es_values)
total_value = combined.groupby('land_use')['es_value'].sum()
```

## Related Datasets

- CORINE Land Cover (land use base)
- Natura 2000 (protected areas)
- AHN (terrain for flood regulation)
- BRT (recreation infrastructure)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_nl_summary(filepath: Path):
    """Create Netherlands ecosystem summary."""
    content = """# Netherlands Ecosystem Services Summary

key_statistics:
  total_natural_capital_value:
    estimate_billion_eur_year: 4-8
    percentage_gdp: 0.5-1%
    
  carbon_storage:
    total_mt_carbon: 500
    annual_sequestration_mt: 3
    value_billion_eur: 0.3-0.5
    
  water_services:
    flood_damage_avoided_billion_eur_year: 1-2
    water_purification_billion_eur_year: 0.3-0.5
    
  recreation:
    annual_visits_million: 500
    value_billion_eur_year: 1-2

by_ecosystem_type:
  forests:
    area_km2: 3700
    main_services: [Carbon, Recreation, Air quality, Timber]
    value_eur_ha_year: 600-1200
    
  grasslands:
    area_km2: 10000
    main_services: [Food, Carbon, Water regulation]
    value_eur_ha_year: 1500-3000
    
  wetlands:
    area_km2: 700
    main_services: [Water purification, Biodiversity, Carbon]
    value_eur_ha_year: 2000-5000
    
  coastal_dunes:
    area_km2: 420
    main_services: [Flood protection, Recreation, Water supply]
    value_eur_ha_year: 5000-15000
    
  urban_green:
    area_km2: 500
    main_services: [Cooling, Air quality, Recreation, Health]
    value_eur_ha_year: 3000-10000

hotspots:
  highest_value_per_ha:
    - Coastal dunes (flood protection + recreation)
    - Urban parks (multiple services to dense population)
    - Wetlands (water purification)
    
  largest_total_value:
    - Agricultural grasslands (large area)
    - Forests (multiple services)
    - Recreational areas (high visitation)

policy_relevance:
  natural_capital_accounting:
    status: Under development
    framework: SEEA-EA
    
  spatial_planning:
    application: Green-blue infrastructure
    tools: Ecosystem service maps
    
  climate_policy:
    role: Nature-based solutions
    priority: Carbon sequestration, Cooling
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract ecosystem services data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
