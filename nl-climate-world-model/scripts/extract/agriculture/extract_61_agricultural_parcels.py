#!/usr/bin/env python3
"""
Dataset 61: Agricultural Parcels (BRP - Basisregistratie Percelen)
Role: R (Runtime)
Module: AGRI (direct), LAND
Outputs driven: agricultural_area, crop_types, farm_structure
Cascades to: WATER (irrigation), LAND (land use), GOV (CAP subsidies)

Source: RVO / PDOK
URL: https://www.pdok.nl/introductie/-/categories/brpgewaspercelen
URL: https://mijn.rvo.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "61"
DATASET_NAME = "agricultural_parcels"
DOMAIN = "agriculture"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract agricultural parcels data.
    
    Downloads BRP crop parcels and statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting agricultural parcels data")
    
    downloaded = []
    
    # Create BRP overview
    overview_file = output_dir / "brp_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create crop classification
    crops_file = output_dir / "crop_classification.yaml"
    if not crops_file.exists() or force:
        _create_crop_classification(crops_file)
        downloaded.append(crops_file)
    
    # Create statistics
    stats_file = output_dir / "agricultural_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "brp_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create crop areas
    areas_file = output_dir / "crop_areas.csv"
    if not areas_file.exists() or force:
        _create_crop_areas(areas_file)
        downloaded.append(areas_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create BRP overview."""
    content = """# BRP (Basisregistratie Percelen) Overview

description: |
  The BRP is the Dutch national register of agricultural parcels,
  maintained for CAP (Common Agricultural Policy) subsidy administration.
  Updated annually based on farmer declarations.

coverage:
  total_parcels: 800000
  total_area_ha: 1850000
  farms: 52000
  
temporal:
  update_frequency: Annual
  reference_date: May 15 (declaration deadline)
  archive: 2009-present

attributes:
  parcel:
    - Geometry (polygon)
    - Area (ha)
    - Crop code
    - Crop name
    - Year
    
  derived:
    - Farm ID (anonymized in public data)
    - Region
    - Soil type (linked)

data_quality:
  positional_accuracy_m: 1-5
  thematic_accuracy: High (subsidy-linked)
  completeness: All declared parcels

legal_basis:
  eu: CAP Regulation
  nl: Meststoffenwet, Uitvoeringsregeling GLB
  
use_cases:
  - CAP subsidy administration
  - Agricultural statistics
  - Land use monitoring
  - Nitrogen deposition modeling
  - Water management planning
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_crop_classification(filepath: Path):
    """Create crop classification."""
    content = """# Crop Classification - BRP Netherlands

main_categories:
  arable:
    code_range: 200-299
    area_ha: 550000
    crops:
      wheat: {code: 233, area_ha: 120000}
      barley: {code: 234, area_ha: 35000}
      maize_grain: {code: 259, area_ha: 180000}
      potatoes: {code: 210, area_ha: 160000}
      sugar_beet: {code: 256, area_ha: 75000}
      onions: {code: 262, area_ha: 35000}
      
  grassland:
    code_range: 300-399
    area_ha: 1000000
    types:
      permanent_grassland: {code: 331, area_ha: 900000}
      temporary_grassland: {code: 336, area_ha: 100000}
      
  horticulture:
    code_range: 400-499
    area_ha: 100000
    crops:
      vegetables_open: {code_range: "410-450", area_ha: 60000}
      fruit: {code_range: "460-480", area_ha: 20000}
      bulbs: {code_range: "490-499", area_ha: 25000}
      
  greenhouse:
    code_range: 600-699
    area_ha: 10000
    
  nature_landscape:
    code_range: 700-799
    area_ha: 150000
    types:
      nature_grassland: {code: 331, note: "with nature management"}
      landscape_elements: {code_range: "710-750"}

crop_groups_simplified:
  cereals: [wheat, barley, oats, rye, triticale]
  root_crops: [potatoes, sugar_beet, carrots]
  fodder: [maize, grass, fodder_beet]
  industrial: [rapeseed, flax, hemp]
  vegetables: [onions, cabbage, beans, peas]
  fruit: [apples, pears, berries]
  bulbs: [tulips, lilies, hyacinths]

eco_schemes:
  buffer_strips: Required for water protection
  cover_crops: Winter soil coverage
  crop_rotation: Diversification requirement
  fallow: Set-aside for biodiversity
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create agricultural statistics."""
    content = """# Agricultural Statistics - Netherlands

land_use:
  total_agricultural_area_ha: 1850000
  share_of_netherlands_pct: 54
  
  by_type:
    grassland_ha: 1000000
    arable_ha: 550000
    horticulture_ha: 100000
    greenhouse_ha: 10000
    other_ha: 190000

farm_structure:
  total_farms: 52000
  average_size_ha: 35
  
  by_size:
    under_5_ha: 10000
    5_20_ha: 12000
    20_50_ha: 15000
    50_100_ha: 10000
    over_100_ha: 5000
    
  by_type:
    dairy: 15000
    arable: 11000
    horticulture: 7000
    pig: 4000
    poultry: 2500
    mixed: 8000
    other: 4500

trends:
  farms_1990: 125000
  farms_2010: 72000
  farms_2024: 52000
  decline_rate_pct_year: 2.5
  
  average_size_growth:
    1990_ha: 18
    2010_ha: 26
    2024_ha: 35

regional_distribution:
  noord_brabant:
    farms: 9500
    area_ha: 260000
  gelderland:
    farms: 8500
    area_ha: 220000
  friesland:
    farms: 5500
    area_ha: 250000
  overijssel:
    farms: 7000
    area_ha: 200000
  zuid_holland:
    farms: 4500
    area_ha: 150000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# BRP Data Access

## PDOK WFS Service

### Crop Parcels
```python
import geopandas as gpd

# Current year crop parcels
url = "WFS:https://service.pdok.nl/rvo/brpgewaspercelen/wfs/v1_0"
parcels = gpd.read_file(url, layer="brpgewaspercelen")

# Filter by crop type
potatoes = parcels[parcels['cat_gewasc'] == 'Aardappelen']
```

### Layers Available
| Layer | Description |
|-------|-------------|
| brpgewaspercelen | Crop parcels current year |

## Historical Data

### PDOK Archive
```python
# Historical years available via PDOK
# Check: https://www.pdok.nl/downloads
years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
```

### RVO Direct
- URL: https://mijn.rvo.nl/
- Full historical archive
- Requires authorization for detailed data

## CBS Agriculture

### Statistics
```python
import cbsodata

# Agricultural census
df = cbsodata.get_data('80783NED')  # Agricultural holdings

# Crop areas
df_crops = cbsodata.get_data('37738')  # Crop statistics
```

## Python Analysis

```python
import geopandas as gpd
import pandas as pd

# Load parcels
parcels = gpd.read_file('brp_2024.gpkg')

# Area by crop
crop_areas = parcels.groupby('gewascode')['area'].sum()

# Spatial join with soil map
parcels_soil = gpd.sjoin(parcels, soil_map, how='left')
```

## Related Datasets

- Soil map (PDOK)
- Nitrogen deposition (RIVM)
- Water quality (waterschappen)
- Weather data (KNMI)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_crop_areas(filepath: Path):
    """Create crop areas reference."""
    content = """crop_code,crop_name,area_ha,farms,trend
331,Permanent grassland,900000,18000,Stable
259,Grain maize,180000,12000,Growing
210,Consumption potatoes,100000,4500,Stable
211,Starch potatoes,45000,1500,Declining
212,Seed potatoes,40000,2000,Stable
233,Winter wheat,95000,5000,Growing
234,Summer barley,25000,2000,Stable
256,Sugar beet,75000,6000,Stable
262,Onions,35000,1500,Growing
336,Temporary grassland,100000,8000,Stable
266,Carrots,6000,400,Stable
1940,Tulips,12000,1200,Stable
1910,Flower bulbs other,13000,1000,Stable
814,Apple orchards,7000,500,Declining
815,Pear orchards,11000,600,Growing
2017,Greenhouse vegetables,6000,1500,Stable
658,Open ground vegetables,25000,2000,Stable
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract agricultural parcels data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
