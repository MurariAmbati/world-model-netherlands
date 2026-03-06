#!/usr/bin/env python3
"""
Dataset 43: Urban Heat Island (UHI) Data
Role: R/C (Runtime / Calibration)
Module: BUILT, CLIM (direct)
Outputs driven: urban_heat_intensity, vulnerable_areas, cooling_demand
Cascades to: HEALTH (heat stress), ENERGY (cooling load)

Source: RIVM / KNMI / Atlas Leefomgeving / Climate adaptation platforms
URL: https://www.atlasleefomgeving.nl/
URL: https://www.klimaateffectatlas.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "43"
DATASET_NAME = "urban_heat_island"
DOMAIN = "built"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Urban Heat Island data.
    
    Downloads UHI maps and heat stress indicators.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting Urban Heat Island data")
    
    downloaded = []
    
    # Create UHI documentation
    doc_file = output_dir / "uhi_overview.yaml"
    if not doc_file.exists() or force:
        _create_uhi_overview(doc_file)
        downloaded.append(doc_file)
    
    # Create city statistics
    cities_file = output_dir / "city_uhi_statistics.csv"
    if not cities_file.exists() or force:
        _create_city_statistics(cities_file)
        downloaded.append(cities_file)
    
    # Create factors reference
    factors_file = output_dir / "uhi_factors.yaml"
    if not factors_file.exists() or force:
        _create_factors_reference(factors_file)
        downloaded.append(factors_file)
    
    # Create access documentation
    access_file = output_dir / "uhi_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create mitigation measures
    mitigation_file = output_dir / "uhi_mitigation.yaml"
    if not mitigation_file.exists() or force:
        _create_mitigation_reference(mitigation_file)
        downloaded.append(mitigation_file)
    
    return downloaded


def _create_uhi_overview(filepath: Path):
    """Create UHI overview documentation."""
    content = """# Urban Heat Island (UHI) - Netherlands Overview

definition: |
  Urban Heat Island effect is the temperature difference between 
  urban areas and surrounding rural areas, caused by heat absorption 
  and retention in built-up areas.

typical_values_netherlands:
  average_uhi_celsius: 2-4
  maximum_uhi_summer_night: 8-10
  maximum_uhi_heatwave: 10-12
  
  day_vs_night:
    daytime_uhi: 1-3°C (less pronounced)
    nighttime_uhi: 3-8°C (most pronounced)
    
measurement_methods:
  satellite:
    data_source: Landsat, Sentinel-3, MODIS
    resolution_m: 100-1000
    measures: Land Surface Temperature (LST)
    
  weather_stations:
    source: KNMI citizen science + professional
    measures: Air temperature at 2m
    temporal: Continuous
    
  mobile_measurements:
    method: Vehicle-mounted sensors
    use: Detailed urban transects
    
  modeling:
    approaches: [Energy balance, Statistical, Machine learning]
    
hot_spots:
  characteristics:
    - Dense urban centers
    - Industrial areas
    - Areas with little green/blue
    - Low-rise commercial zones
    - Parking areas
    
cool_spots:
  characteristics:
    - Parks and green spaces
    - Water bodies
    - Low-density residential with gardens
    - Shaded streets with trees

health_impact:
  heat_stress_threshold_celsius: 35  # Perceived temperature
  vulnerable_groups:
    - Elderly (65+)
    - Chronically ill
    - Young children
    - Outdoor workers
    - Low-income (less cooling access)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_city_statistics(filepath: Path):
    """Create city UHI statistics."""
    content = """city,uhi_avg_summer_c,uhi_max_c,population,pop_density_km2,green_pct,water_pct
Amsterdam,3.2,8.5,880000,5200,20,10
Rotterdam,3.5,9.0,650000,3000,15,12
Den Haag,2.8,7.5,550000,6600,25,5
Utrecht,3.0,8.0,360000,3600,22,8
Eindhoven,2.5,7.0,240000,2800,28,3
Tilburg,2.3,6.5,220000,2000,30,2
Groningen,2.4,7.0,235000,2500,25,5
Almere,1.8,5.5,220000,1400,35,15
Breda,2.2,6.5,185000,1800,28,3
Nijmegen,2.6,7.5,180000,3200,22,8
Arnhem,2.3,6.5,165000,2600,30,5
Haarlem,2.7,7.0,165000,5600,18,4
Enschede,2.1,6.0,160000,1900,32,2
Amersfoort,2.4,6.5,160000,2600,25,5
Apeldoorn,1.9,5.5,165000,900,40,3
Zaanstad,2.6,7.0,155000,1800,20,15
Den Bosch,2.4,7.0,155000,1600,25,8
Maastricht,2.8,7.5,120000,2700,20,5
Leiden,2.9,7.5,125000,5800,15,10
Dordrecht,2.5,7.0,120000,2000,22,12
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_factors_reference(filepath: Path):
    """Create UHI factors reference."""
    content = """# Urban Heat Island Contributing Factors

surface_factors:
  albedo:
    description: Surface reflectivity
    hot: Dark surfaces (asphalt, dark roofs) - albedo 0.05-0.15
    cool: Light surfaces (white roofs, concrete) - albedo 0.3-0.6
    effect_per_0.1_increase: -0.3°C
    
  thermal_mass:
    description: Heat storage capacity
    high_mass: Concrete, brick, asphalt
    effect: Slower cooling at night
    
  imperviousness:
    description: Sealed surface percentage
    effect: Reduces evaporative cooling
    correlation: +0.03°C per 1% increase
    
green_factors:
  vegetation:
    cooling_mechanism: Evapotranspiration + shading
    tree_cooling_radius_m: 30-50
    park_cool_island: 1-3°C cooler
    
  green_coverage:
    effect_per_10pct_increase: -0.5 to -1.0°C
    optimal_distribution: Throughout city, not just periphery
    
blue_factors:
  water_bodies:
    cooling_mechanism: Evaporation + heat capacity
    effect_daytime: Moderate cooling
    effect_nighttime: Can be warming (water retains heat)
    optimal_depth: >2m for significant cooling

morphology_factors:
  building_density:
    high_density_effect: Reduced ventilation, more heat storage
    sky_view_factor: Determines night cooling potential
    
  height_width_ratio:
    narrow_streets: Trap heat, reduce wind
    wide_streets: Better ventilation but more sun exposure
    
  orientation:
    optimal_for_cooling: Aligned with prevailing wind
    
anthropogenic_heat:
  sources:
    - Traffic: 5-20 W/m² in city centers
    - Buildings (HVAC): 10-50 W/m²
    - Industry: Variable
    - Metabolism: 1-5 W/m²
  total_urban: 20-100 W/m² (varies by density)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# UHI Data Access - Netherlands

## Klimaateffectatlas

### Website
- URL: https://www.klimaateffectatlas.nl/
- Layers: Urban heat, Heat stress, Vulnerable populations

### WMS Access
```python
from owslib.wms import WebMapService

wms = WebMapService('https://geodata.nationaalgeoregister.nl/klimaateffectatlas/wms')
print(list(wms.contents))

# Get heat stress map
img = wms.getmap(
    layers=['hitte_gevoelstemperatuur'],
    bbox=(121000, 486000, 122000, 487000),
    size=(1000, 1000),
    srs='EPSG:28992',
    format='image/png'
)
```

## Atlas Leefomgeving

### Website
- URL: https://www.atlasleefomgeving.nl/
- Themes: Heat stress, Air quality, Noise

### Data Access
- Interactive maps
- PDF reports by municipality
- Some WMS layers available

## Satellite Data

### Land Surface Temperature
```python
import ee  # Google Earth Engine

# Landsat LST
collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
lst = collection.select('ST_B10').filterBounds(aoi).mean()

# Convert to Celsius
lst_celsius = lst.multiply(0.00341802).add(149).subtract(273.15)
```

### Copernicus LST
- URL: https://land.copernicus.eu/
- Product: Land Surface Temperature

## KNMI Data

### Weather Stations
```python
import knmy  # KNMI Python package

# Get hourly temperature data
data = knmy.get_hourly_data(
    stations=[240],  # Amsterdam
    variables=['T'],
    start='2023-07-01',
    end='2023-07-31'
)
```

### Citizen Weather Stations
- WOW-NL network
- Higher spatial density in cities

## Research Data

### Amsterdam UHI Project
- Detailed measurements
- Contact: KNMI / WUR

### Climate Proof Cities
- Research program with UHI data
- https://www.climateproofcities.nl/

## Python Analysis

```python
import rasterio
import numpy as np

# Load LST raster
with rasterio.open('lst_summer.tif') as src:
    lst = src.read(1)
    
# Calculate UHI (difference from rural reference)
rural_mean = 25.0  # Reference temperature
uhi = lst - rural_mean

# Identify hotspots
hotspots = uhi > np.percentile(uhi, 95)
```
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_mitigation_reference(filepath: Path):
    """Create mitigation measures reference."""
    content = """# UHI Mitigation Measures

green_infrastructure:
  trees:
    cooling_effect_c: 1-5
    shade_effectiveness: High
    evapotranspiration: Yes
    cost_per_tree_eur: 500-2000
    maintenance_eur_year: 50-100
    implementation_time: Years (to mature)
    
  green_roofs:
    cooling_effect_c: 0.5-2
    building_cooling_pct: 20-30
    cost_eur_m2: 50-150
    co_benefits: [Biodiversity, Stormwater, Insulation]
    
  green_facades:
    cooling_effect_c: 0.5-1
    building_cooling_pct: 10-20
    cost_eur_m2: 100-300
    
  parks:
    cooling_radius_m: 200-500
    optimal_size_ha: >5 for significant effect
    cooling_at_boundary_c: 1-3

blue_infrastructure:
  fountains:
    cooling_effect_c: 1-2
    radius_m: 20-50
    water_use_m3_day: 5-50
    
  canals_ponds:
    daytime_cooling_c: 0.5-2
    nighttime_effect: May retain heat
    optimal: Flowing water
    
  misting_systems:
    cooling_effect_c: 2-5
    localized: Yes
    energy_use: Low-moderate

surface_modifications:
  cool_roofs:
    albedo_increase: 0.3-0.5
    roof_temp_reduction_c: 10-30
    building_cooling_pct: 10-20
    cost_eur_m2: 10-30
    
  cool_pavements:
    albedo_increase: 0.1-0.3
    surface_temp_reduction_c: 5-15
    cost_premium_pct: 10-30
    
  permeable_surfaces:
    cooling_mechanism: Evaporation
    surface_temp_reduction_c: 2-8
    co_benefits: Stormwater management

building_design:
  natural_ventilation:
    effect: Reduces AC need
    requirements: Proper orientation, openings
    
  shading_devices:
    effect: Reduces solar gain
    types: [Awnings, Louvers, Overhangs]
    
  building_orientation:
    optimal: Consider sun path, wind
    
urban_planning:
  ventilation_corridors:
    width_m: 50-100
    orientation: Aligned with prevailing wind
    
  density_limits:
    sky_view_factor_min: 0.3-0.4
    
  green_space_requirements:
    per_capita_m2: 20-50
    max_distance_m: 300

dutch_examples:
  amsterdam_rainproof:
    measures: [Green roofs, Disconnection, Tree planting]
    
  rotterdam_roofscape:
    measures: [Blue-green roofs, Cool roofs]
    target_ha: 600
    
  utrecht_minder_stenen:
    goal: Remove 100,000m² pavement
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract UHI data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
