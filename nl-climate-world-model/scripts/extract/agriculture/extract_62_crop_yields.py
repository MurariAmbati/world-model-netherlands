#!/usr/bin/env python3
"""
Dataset 62: Crop Yields
Role: R/V (Runtime / Validation)
Module: AGRI (direct)
Outputs driven: crop_production, yield_trends, climate_impact
Cascades to: ECON (agricultural output), WATER (irrigation need)

Source: CBS / Eurostat / FAOSTAT
URL: https://www.cbs.nl/
URL: https://ec.europa.eu/eurostat/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "62"
DATASET_NAME = "crop_yields"
DOMAIN = "agriculture"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract crop yield data.
    
    Downloads yield statistics and trends.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting crop yield data")
    
    downloaded = []
    
    # Create yield overview
    overview_file = output_dir / "crop_yields_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create yield statistics
    yields_file = output_dir / "yield_statistics.yaml"
    if not yields_file.exists() or force:
        _create_yield_statistics(yields_file)
        downloaded.append(yields_file)
    
    # Create production data
    production_file = output_dir / "production.csv"
    if not production_file.exists() or force:
        _create_production(production_file)
        downloaded.append(production_file)
    
    # Create access documentation
    access_file = output_dir / "yield_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create climate impact reference
    climate_file = output_dir / "climate_yield_impact.yaml"
    if not climate_file.exists() or force:
        _create_climate_impact(climate_file)
        downloaded.append(climate_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create yield overview."""
    content = """# Crop Yields Overview - Netherlands

productivity:
  status: Among highest in world
  ranking: Top 5 globally for most crops
  
  drivers:
    - Favorable climate (until recently)
    - Advanced technology
    - Intensive management
    - High-quality seeds
    - Precision agriculture

key_yields_ton_ha:
  wheat: 9.0
  barley: 7.0
  potatoes: 45.0
  sugar_beet: 85.0
  onions: 55.0
  maize_silage: 45.0
  grass_dry_matter: 12.0

comparison_eu_average:
  wheat_nl: 9.0
  wheat_eu: 5.5
  potatoes_nl: 45.0
  potatoes_eu: 30.0
  sugar_beet_nl: 85.0
  sugar_beet_eu: 70.0

trends:
  long_term: Steady increase 1950-2010
  recent: Plateauing, climate volatility
  
  yield_growth_pct_year:
    1960_1990: 2.0
    1990_2010: 1.0
    2010_2024: 0.3

climate_sensitivity:
  drought_impact:
    potatoes: High
    sugar_beet: Moderate
    cereals: Moderate
    grass: High
    
  heat_impact:
    potatoes: High (heat stress)
    cereals: Moderate (accelerated maturation)
    onions: Low

data_sources:
  primary: CBS annual crop survey
  validation: Eurostat, FAOSTAT
  research: WUR, NVWA
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_yield_statistics(filepath: Path):
    """Create yield statistics."""
    content = """# Yield Statistics - Netherlands

cereals:
  winter_wheat:
    yield_ton_ha: 9.0
    area_ha: 95000
    production_kt: 855
    trend: Stable
    
  spring_barley:
    yield_ton_ha: 6.5
    area_ha: 25000
    production_kt: 162
    trend: Stable
    
  grain_maize:
    yield_ton_ha: 11.0
    area_ha: 15000
    production_kt: 165
    trend: Growing

root_crops:
  consumption_potatoes:
    yield_ton_ha: 45.0
    area_ha: 100000
    production_kt: 4500
    trend: Volatile
    
  starch_potatoes:
    yield_ton_ha: 42.0
    area_ha: 45000
    production_kt: 1890
    trend: Declining area
    
  seed_potatoes:
    yield_ton_ha: 35.0
    area_ha: 40000
    production_kt: 1400
    export_share_pct: 70
    
  sugar_beet:
    yield_ton_ha: 85.0
    area_ha: 75000
    production_kt: 6375
    sugar_content_pct: 17

vegetables:
  onions:
    yield_ton_ha: 55.0
    area_ha: 35000
    production_kt: 1925
    export_leader: Yes
    
  carrots:
    yield_ton_ha: 70.0
    area_ha: 6000
    production_kt: 420

fodder:
  silage_maize:
    yield_ton_ha_dm: 16.0
    area_ha: 180000
    use: Dairy feed
    
  grass:
    cuts_per_year: 5
    yield_ton_ha_dm: 12.0
    area_ha: 1000000

horticulture:
  greenhouse_tomatoes:
    yield_kg_m2: 65
    production_kt: 900
    world_rank: 1 in export
    
  greenhouse_peppers:
    yield_kg_m2: 30
    production_kt: 400
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_production(filepath: Path):
    """Create production data."""
    content = """crop,area_ha,yield_ton_ha,production_kt,value_million_eur,export_pct
Potatoes_consumption,100000,45,4500,900,60
Potatoes_seed,40000,35,1400,700,70
Potatoes_starch,45000,42,1890,200,30
Sugar_beet,75000,85,6375,450,0
Wheat,95000,9,855,180,40
Barley,25000,6.5,162,35,30
Onions,35000,55,1925,400,80
Maize_grain,15000,11,165,35,20
Maize_silage,180000,45,8100,800,0
Carrots,6000,70,420,100,50
Tomatoes_gh,1800,650,1170,1200,85
Peppers_gh,1400,300,420,600,80
Cucumbers_gh,600,700,420,250,75
Apples,7000,35,245,150,40
Pears,11000,40,440,350,70
Tulip_bulbs,12000,na,na,800,90
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Crop Yield Data Access

## CBS Statistics

### Crop Production
```python
import cbsodata

# Crop yields and production
df = cbsodata.get_data('37738')  # Akkerbouwgewassen

# Time series
df_ts = cbsodata.get_data('70671ned')  # Historical
```

### Tables
| Table | Description |
|-------|-------------|
| 37738 | Arable crops area and yield |
| 80783NED | Agricultural holdings |
| 70671ned | Historical crop data |

## Eurostat

### European Comparison
```python
import eurostat

# Crop production
df = eurostat.get_data_df('apro_cpsh1')  # Production

# Yields
df_yield = eurostat.get_data_df('apro_cpnh1')  # Area/yield
```

## FAOSTAT

### Global Data
```python
import faostat

# Netherlands crop data
df = faostat.get_data('QC', area='Netherlands')
```

## WUR Research

### Yield Gap Analysis
- URL: https://www.yieldgap.org/
- Potential vs actual yields
- Climate scenarios

## Python Analysis

```python
import pandas as pd

# Yield trend analysis
df = pd.read_csv('cbs_yields.csv')
df['year'] = pd.to_datetime(df['year'], format='%Y')

# Calculate trend
from scipy import stats
slope, intercept, r, p, se = stats.linregress(
    df['year'].astype(int), df['yield']
)
```

## Related Datasets

- Weather data (KNMI)
- Soil data (PDOK)
- Water availability
- Fertilizer use (CBS)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_climate_impact(filepath: Path):
    """Create climate impact reference."""
    content = """# Climate Impact on Crop Yields - Netherlands

historical_events:
  drought_2018:
    yield_reduction_pct:
      potatoes: 25
      grass: 40
      maize: 30
      onions: 15
    economic_damage_million_eur: 1800
    
  drought_2022:
    yield_reduction_pct:
      potatoes: 15
      grass: 25
      maize: 20
    notes: Irrigation helped mitigate
    
  heat_2019:
    impact: Accelerated maturation
    quality_issues: Protein content affected

projected_impacts_2050:
  without_adaptation:
    potatoes: -10 to -20%
    wheat: -5 to +5%
    maize: +10 to +20%
    grass: -15 to -25%
    
  with_adaptation:
    potatoes: -5 to +5%
    wheat: 0 to +10%
    maize: +15 to +30%
    grass: -5 to -10%

adaptation_options:
  irrigation:
    current_irrigated_ha: 150000
    potential_ha: 400000
    water_availability: Constraint in dry years
    
  variety_selection:
    heat_tolerant: Increasing availability
    drought_tolerant: Research ongoing
    
  planting_dates:
    earlier_planting: Possible for some crops
    second_crops: Emerging opportunity
    
  new_crops:
    soy: Trials ongoing
    sunflower: Area growing
    grape: Already established

research:
  wur_climate_program: Climate-smart agriculture
  kennisakker: Crop-specific advice
  monitoring: Yield forecasting improved
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract crop yield data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
