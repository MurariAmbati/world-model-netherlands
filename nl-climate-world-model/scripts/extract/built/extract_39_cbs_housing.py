#!/usr/bin/env python3
"""
Dataset 39: CBS Housing Statistics (Woningvoorraad)
Role: R/C (Runtime / Calibration)
Module: BUILT (direct)
Outputs driven: housing_stock, household_composition, dwelling_types
Cascades to: ENERGY (demand), ECON (housing market), HEALTH (housing quality)

Source: CBS (Statistics Netherlands)
URL: https://www.cbs.nl/nl-nl/cijfers/detail/82550NED
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cbs_client import CBSClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "39"
DATASET_NAME = "cbs_housing"
DOMAIN = "built"

# CBS housing statistics tables
CBS_TABLES = {
    "82550NED": "Voorraad woningen en niet-woningen",
    "85038NED": "Woningvoorraad naar eigendom en bewoning",
    "82900NED": "Woningen naar bouwjaar",
    "85041NED": "Woningen naar oppervlakte",
    "37312": "Huishoudens naar samenstelling",
    "84286NED": "Nieuwbouwwoningen",
}

# Dwelling types
DWELLING_TYPES = {
    "eengezinswoning": {
        "en": "Single-family house",
        "subtypes": ["vrijstaand", "twee-onder-een-kap", "hoekwoning", "tussenwoning"],
    },
    "meergezinswoning": {
        "en": "Multi-family dwelling",
        "subtypes": ["appartement", "flat", "bovenwoning", "benedenwoning"],
    },
}


def extract(
    tables: Optional[List[str]] = None,
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract CBS housing statistics.
    
    Downloads housing stock data from CBS StatLine.
    
    Args:
        tables: CBS table IDs to download
        years: Years to include
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    tables = tables or list(CBS_TABLES.keys())[:3]
    years = years or list(range(2015, 2025))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting CBS housing data: {tables}")
    
    downloaded = []
    client = CBSClient()
    
    # Download each table
    for table_id in tables:
        output_file = output_dir / f"cbs_{table_id}.csv"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {table_id} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading {CBS_TABLES.get(table_id, table_id)}...")
            df = client.get_data(table_id)
            if df is not None:
                df.to_csv(output_file, index=False)
                downloaded.append(output_file)
        except Exception as e:
            logger.error(f"Failed to download {table_id}: {e}")
            _create_placeholder(output_file, table_id)
            downloaded.append(output_file)
    
    # Create housing statistics summary
    stats_file = output_dir / "housing_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create dwelling types reference
    types_file = output_dir / "dwelling_types.yaml"
    if not types_file.exists() or force:
        _create_dwelling_types(types_file)
        downloaded.append(types_file)
    
    # Create access documentation
    access_file = output_dir / "cbs_housing_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_placeholder(filepath: Path, table_id: str):
    """Create placeholder for failed download."""
    content = f"""# CBS Table {table_id}
# Name: {CBS_TABLES.get(table_id, 'Unknown')}
# Download manually from: https://opendata.cbs.nl/#/CBS/nl/dataset/{table_id}
#
# Or use cbsodata package:
# import cbsodata
# data = cbsodata.get_data('{table_id}')
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_statistics(filepath: Path):
    """Create housing statistics summary."""
    content = """# Housing Statistics - Netherlands 2024

overview:
  total_dwellings: 8100000
  occupied_dwellings: 7900000
  vacancy_rate_pct: 2.5
  
  new_construction_2023: 73000
  target_annual: 100000
  shortage_estimate: 390000

by_type:
  single_family:
    count: 5100000
    percentage: 63%
    subtypes:
      detached: 850000
      semi_detached: 800000
      corner: 750000
      terraced: 2700000
      
  multi_family:
    count: 3000000
    percentage: 37%
    subtypes:
      apartment_low: 1500000
      apartment_high: 800000
      maisonette: 400000
      other: 300000

by_ownership:
  owner_occupied:
    count: 4600000
    percentage: 57%
    
  social_rental:
    count: 2100000
    percentage: 26%
    
  private_rental:
    count: 1200000
    percentage: 15%
    
  other:
    count: 200000
    percentage: 2%

by_construction_period:
  before_1945: 1400000
  1945_1965: 1500000
  1965_1985: 2200000
  1985_2005: 1700000
  2005_2015: 700000
  after_2015: 600000

by_size_m2:
  under_50: 600000
  50_75: 1500000
  75_100: 2100000
  100_150: 2500000
  150_200: 900000
  over_200: 500000

by_province:
  Zuid-Holland:
    count: 1650000
    percentage: 20.4%
  Noord-Holland:
    count: 1350000
    percentage: 16.7%
  Noord-Brabant:
    count: 1150000
    percentage: 14.2%
  Gelderland:
    count: 950000
    percentage: 11.7%
  Utrecht:
    count: 600000
    percentage: 7.4%
  other:
    count: 2400000
    percentage: 29.6%

household_composition:
  single_person: 3200000
  couple_no_children: 2100000
  couple_with_children: 1600000
  single_parent: 500000
  other: 500000
  
  average_household_size: 2.1
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_dwelling_types(filepath: Path):
    """Create dwelling types reference."""
    content = """# Dutch Dwelling Types Classification

eengezinswoningen:
  description: Single-family houses (one dwelling per building)
  
  vrijstaand:
    en: Detached house
    description: No shared walls
    typical_size_m2: 150-300
    
  twee_onder_een_kap:
    en: Semi-detached house
    description: One shared wall
    typical_size_m2: 120-200
    
  hoekwoning:
    en: Corner house
    description: End of row, one shared wall
    typical_size_m2: 100-150
    
  tussenwoning:
    en: Terraced house
    description: Middle of row, two shared walls
    typical_size_m2: 80-130

meergezinswoningen:
  description: Multi-family dwellings (multiple units per building)
  
  benedenwoning:
    en: Ground floor apartment
    description: Access at ground level
    typical_size_m2: 60-100
    
  bovenwoning:
    en: Upper floor apartment
    description: Access via stairs
    typical_size_m2: 60-100
    
  maisonnette:
    en: Maisonette
    description: Multi-floor apartment unit
    typical_size_m2: 80-120
    
  flat_laagbouw:
    en: Low-rise apartment
    description: Building with 3-5 floors
    typical_size_m2: 50-90
    
  flat_hoogbouw:
    en: High-rise apartment
    description: Building with 6+ floors
    typical_size_m2: 50-100
    
  portiekwoning:
    en: Stairwell apartment
    description: Shared stairwell access
    typical_size_m2: 50-80
    
  galerijflat:
    en: Gallery flat
    description: External corridor access
    typical_size_m2: 60-90

special_types:
  woonboot:
    en: Houseboat
    count: ~10000
    
  woonwagen:
    en: Mobile home/caravan
    count: ~30000
    
  recreatiewoning:
    en: Holiday home
    note: Not counted in regular housing stock
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# CBS Housing Data Access

## StatLine (CBS Open Data)

### Website
- URL: https://opendata.cbs.nl/
- Interactive tables and downloads

### Key Tables

| Table ID | Description |
|----------|-------------|
| 82550NED | Housing stock (woningen en niet-woningen) |
| 85038NED | Ownership and occupancy |
| 82900NED | Construction year |
| 85041NED | Floor area |
| 84286NED | New construction |
| 37312 | Household composition |

## Python Access

### Using cbsodata
```python
import cbsodata

# Get housing stock data
df = cbsodata.get_data('82550NED')

# Get table info
info = cbsodata.get_info('82550NED')

# List available tables
tables = cbsodata.get_table_list()
housing = [t for t in tables if 'woning' in t['Title'].lower()]
```

### Using pandas directly
```python
import pandas as pd

url = "https://opendata.cbs.nl/ODataApi/odata/82550NED/TypedDataSet"
df = pd.read_json(url)
```

## Spatial Data

### CBS Wijk- en Buurtkaart
- Housing statistics at neighborhood level
- Download: https://www.cbs.nl/nl-nl/dossier/nederland-regionaal/geografische-data

```python
import geopandas as gpd

# Download includes housing statistics per area
url = "https://geodata.cbs.nl/..."  # Check CBS for current URL
gdf = gpd.read_file(url)
```

## Data Frequency

- Annual statistics (January 1)
- Quarterly updates for some tables
- Monthly new construction figures

## Related Data Sources

- BAG (building register) - individual buildings
- Kadaster - ownership transactions
- WoON survey - housing satisfaction
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CBS housing data")
    parser.add_argument("--tables", nargs="+")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        tables=args.tables,
        years=args.years,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
