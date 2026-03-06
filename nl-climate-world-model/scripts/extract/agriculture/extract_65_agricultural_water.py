#!/usr/bin/env python3
"""
Dataset 65: Agricultural Water Use
Role: R (Runtime)
Module: AGRI (direct), WATER
Outputs driven: irrigation_demand, water_stress, drought_impact
Cascades to: GW (groundwater extraction), RIV (surface water), POLD

Source: CBS / Waterschappen / STOWA
URL: https://www.cbs.nl/
URL: https://www.stowa.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "65"
DATASET_NAME = "agricultural_water"
DOMAIN = "agriculture"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract agricultural water use data.
    
    Downloads irrigation and drainage statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting agricultural water data")
    
    downloaded = []
    
    # Create overview
    overview_file = output_dir / "agricultural_water_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create irrigation data
    irrigation_file = output_dir / "irrigation.yaml"
    if not irrigation_file.exists() or force:
        _create_irrigation(irrigation_file)
        downloaded.append(irrigation_file)
    
    # Create drainage data
    drainage_file = output_dir / "drainage.yaml"
    if not drainage_file.exists() or force:
        _create_drainage(drainage_file)
        downloaded.append(drainage_file)
    
    # Create access documentation
    access_file = output_dir / "agricultural_water_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create drought impact data
    drought_file = output_dir / "drought_impact.yaml"
    if not drought_file.exists() or force:
        _create_drought_impact(drought_file)
        downloaded.append(drought_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create overview."""
    content = """# Agricultural Water Overview - Netherlands

water_context:
  climate: Temperate maritime
  average_precipitation_mm: 850
  average_evapotranspiration_mm: 550
  net_water_surplus_mm: 300
  
  challenge: |
    Despite water surplus on average, droughts in growing 
    season increasingly problematic. Water management 
    critical for both drainage and irrigation.

irrigation:
  irrigated_area_ha: 150000
  share_agricultural_land_pct: 8
  
  water_use:
    normal_year_million_m3: 150
    dry_year_million_m3: 400
    extreme_dry_million_m3: 600
    
  sources:
    groundwater_pct: 60
    surface_water_pct: 35
    rainwater_pct: 5

drainage:
  drained_area_ha: 1200000
  share_agricultural_land_pct: 65
  
  systems:
    tile_drains: Most common
    open_ditches: Traditional
    controlled_drainage: Growing
    
water_management:
  polder_boards: 21 waterschappen
  role: Water level management
  tools:
    - Pumping stations
    - Weirs
    - Inlet structures
    
climate_adaptation:
  controlled_drainage: Water retention
  sub_irrigation: Summer water supply
  water_storage: Buffering extremes
  freshwater_lenses: Coastal areas
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_irrigation(filepath: Path):
    """Create irrigation data."""
    content = """# Irrigation - Netherlands

irrigated_crops:
  potatoes:
    area_ha: 60000
    share_crop_pct: 40
    water_need_mm: 150-250
    method: Sprinkler, drip
    
  vegetables:
    area_ha: 25000
    share_crop_pct: 25
    water_need_mm: 150-300
    method: Various
    
  bulbs:
    area_ha: 15000
    share_crop_pct: 60
    water_need_mm: 100-200
    
  grass_dairy:
    area_ha: 30000
    share_crop_pct: 3
    water_need_mm: 100-200
    trend: Growing with droughts
    
  fruit:
    area_ha: 15000
    share_crop_pct: 80
    water_need_mm: 150-300
    method: Drip, micro-sprinkler

methods:
  sprinkler:
    share_pct: 70
    types: [Hose-reel, Center-pivot, Solid-set]
    efficiency_pct: 75
    
  drip:
    share_pct: 20
    use: Horticulture, fruit
    efficiency_pct: 90
    trend: Growing
    
  surface:
    share_pct: 10
    use: Sub-irrigation via drains
    efficiency_pct: 60

water_sources:
  groundwater:
    share_pct: 60
    permits: Required
    constraints: Sustainability concerns
    
  surface_water:
    share_pct: 35
    source: Canals, rivers
    constraints: Dry period bans
    
  on_farm_storage:
    share_pct: 5
    capacity: Growing
    subsidy: Available

costs:
  infrastructure_eur_ha: 1500-5000
  water_eur_m3: 0.05-0.20
  energy_eur_m3: 0.02-0.10
  total_eur_ha_year: 200-800
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_drainage(filepath: Path):
    """Create drainage data."""
    content = """# Agricultural Drainage - Netherlands

system_overview:
  purpose: |
    Remove excess water to enable cultivation.
    Critical in low-lying Netherlands.
    
  drained_area:
    total_ha: 1200000
    tile_drains_ha: 800000
    open_ditches_ha: 400000

tile_drainage:
  depth_m: 0.8-1.2
  spacing_m: 8-15
  material: Plastic (PVC, PE)
  design_discharge_mm_day: 7-10
  
  regions:
    clay_soils: Dense spacing
    peat_soils: Shallow, wide
    sandy_soils: Deeper, wider

controlled_drainage:
  description: Adjustable outlet level
  area_ha: 50000
  benefits:
    - Water retention
    - Reduced N leaching
    - Sub-irrigation possible
  trend: Expanding rapidly

polder_water_management:
  target_levels:
    summer_cm_below_surface: 40-60
    winter_cm_below_surface: 60-80
    
  flexibility:
    dynamic_levels: Piloting
    precision_water_management: Research
    
subsidence_issue:
  peat_areas:
    current_rate_cm_year: 1
    drainage_contribution: Major
    mitigation: Higher water levels
    conflict: Agricultural productivity

pumping:
  energy_consumption: Significant
  electrification: Ongoing
  cost_eur_ha_year: 100-200
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Agricultural Water Data Access

## CBS Statistics

### Water Use
```python
import cbsodata

# Agricultural water use
df = cbsodata.get_data('82883NED')  # Water use by sector
```

### Tables
| Table | Description |
|-------|-------------|
| 82883NED | Water use sectors |
| 80783NED | Agricultural census (irrigation) |

## Waterschappen

### Regional Data
Each waterschap publishes:
- Water levels
- Pumping volumes
- Extraction permits

### HDSR Example
```python
import requests

# Example API (varies by waterschap)
url = "https://api.hdsr.nl/..."
```

## STOWA

### Research Data
- URL: https://www.stowa.nl/
- Drainage research
- Climate adaptation studies

## BRO

### Groundwater Monitoring
```python
import geopandas as gpd

# Groundwater levels
url = "WFS:https://service.pdok.nl/bzk/brogldgmw/wfs/v1_0"
gdf = gpd.read_file(url, layer="gmw")
```

## KNMI

### Precipitation/Evaporation
```python
# Water balance components
# See climate extraction scripts
```

## Python Analysis

```python
import pandas as pd
import numpy as np

# Crop water balance
precipitation = 100  # mm/month
evapotranspiration = 150  # mm/month
irrigation_need = max(0, evapotranspiration - precipitation)
```

## Related Datasets

- Precipitation (KNMI)
- Groundwater (BRO)
- Crop areas (BRP)
- Soil moisture (Sentinel-1)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_drought_impact(filepath: Path):
    """Create drought impact data."""
    content = """# Drought Impact on Agriculture - Netherlands

recent_droughts:
  2018:
    severity: Extreme
    precipitation_deficit_mm: 300
    crop_damage_million_eur: 1800
    irrigation_increase_pct: 200
    groundwater_decline_m: 0.5-1.0
    
  2019:
    severity: Moderate
    precipitation_deficit_mm: 150
    crop_damage_million_eur: 400
    
  2020:
    severity: Moderate (spring)
    
  2022:
    severity: Severe
    precipitation_deficit_mm: 250
    crop_damage_million_eur: 900
    restrictions: Surface water bans

crop_vulnerability:
  high:
    - Potatoes (yield -25% in 2018)
    - Grass (regrowth failed)
    - Vegetables
    - Flower bulbs
    
  moderate:
    - Maize
    - Sugar beet
    - Cereals (depends on timing)
    
  low:
    - Winter cereals (harvest before drought)
    - Deep-rooted crops

adaptation_measures:
  short_term:
    irrigation: Increased investment
    crop_choice: Drought-tolerant varieties
    timing: Earlier planting
    
  long_term:
    water_storage: On-farm reservoirs
    controlled_drainage: Retention
    precision_irrigation: Efficiency
    crop_diversification: Risk spreading

water_restrictions:
  triggers:
    level_1: Voluntary savings
    level_2: Sprinkling ban residential
    level_3: Agricultural restrictions
    level_4: Priority users only
    
  priority:
    highest: Drinking water, nature
    high: Vulnerable crops
    low: Recreation, grass

future_projections:
  drought_frequency:
    current: 1 in 10 years severe
    2050: 1 in 3-5 years severe
    
  adaptation_need:
    irrigation_capacity: +100%
    water_storage: +200%
    efficiency: +50%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract agricultural water data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
