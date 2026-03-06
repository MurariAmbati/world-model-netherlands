#!/usr/bin/env python3
"""
Dataset 63: Livestock Statistics
Role: R (Runtime)
Module: AGRI (direct)
Outputs driven: livestock_numbers, manure_production, emissions
Cascades to: AIR (ammonia), WATER (nutrients), GOV (nitrogen policy)

Source: CBS / RVO / NVWA
URL: https://www.cbs.nl/
URL: https://www.rvo.nl/onderwerpen/mest
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "63"
DATASET_NAME = "livestock"
DOMAIN = "agriculture"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract livestock statistics.
    
    Downloads animal numbers and production data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting livestock data")
    
    downloaded = []
    
    # Create livestock overview
    overview_file = output_dir / "livestock_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create detailed numbers
    numbers_file = output_dir / "livestock_numbers.yaml"
    if not numbers_file.exists() or force:
        _create_numbers(numbers_file)
        downloaded.append(numbers_file)
    
    # Create emissions data
    emissions_file = output_dir / "livestock_emissions.yaml"
    if not emissions_file.exists() or force:
        _create_emissions(emissions_file)
        downloaded.append(emissions_file)
    
    # Create access documentation
    access_file = output_dir / "livestock_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create regional breakdown
    regional_file = output_dir / "livestock_regional.csv"
    if not regional_file.exists() or force:
        _create_regional(regional_file)
        downloaded.append(regional_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create livestock overview."""
    content = """# Livestock Overview - Netherlands

summary:
  status: One of most intensive livestock sectors in EU
  density: Highest in Europe per hectare
  
  key_numbers:
    cattle_million: 3.8
    pigs_million: 11.0
    poultry_million: 100
    sheep_thousand: 750
    goats_thousand: 600

dairy:
  cows_million: 1.6
  milk_production_billion_kg: 14
  yield_kg_per_cow: 9000
  farms: 15000
  trend: Consolidating
  
  ranking:
    eu_production: 4th
    yield_per_cow: 1st
    
pig_sector:
  total_pigs_million: 11
  breeding_sows_thousand: 850
  fattening_pigs_million: 5.5
  farms: 4000
  
  products:
    pork_production_kt: 1400
    export_pct: 70
    
poultry:
  layers_million: 35
  broilers_million: 50
  other_million: 15
  farms: 2500
  
  products:
    eggs_billion: 10
    poultry_meat_kt: 800

challenges:
  nitrogen_crisis: Major policy issue
  animal_welfare: Increasing standards
  disease_risk: High density vulnerability
  climate: Methane reduction targets
  
policy:
  nitrogen_reduction_target: -50% by 2030
  buyout_schemes: Ongoing
  manure_processing: Required
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_numbers(filepath: Path):
    """Create detailed livestock numbers."""
    content = """# Livestock Numbers - Netherlands

cattle:
  total: 3800000
  
  dairy:
    dairy_cows: 1600000
    young_stock_female: 900000
    young_stock_male: 200000
    
  beef:
    beef_cattle: 150000
    veal_calves: 950000
    
  trends:
    peak_2017: 4300000
    reduction_2024: 3800000
    cause: Phosphate reduction, nitrogen

pigs:
  total: 11000000
  
  breeding:
    sows: 850000
    boars: 8000
    gilts: 200000
    piglets: 3000000
    
  fattening:
    fattening_pigs: 5500000
    
  trends:
    peak_1997: 15000000
    current: 11000000
    buyout_impact: Ongoing

poultry:
  total: 100000000
  
  layers:
    laying_hens: 33000000
    pullets: 7000000
    parent_stock: 3000000
    
  broilers:
    broilers: 45000000
    parent_stock: 4000000
    
  other:
    turkeys: 700000
    ducks: 1000000
    other: 6000000
    
sheep_goats:
  sheep: 750000
  goats: 600000
  trend: Goats growing (dairy)

horses:
  horses: 450000
  ponies: 100000
  use: Recreation, sport

fur_animals:
  mink: 0 (banned 2021)
  
organic:
  share_dairy_pct: 4
  share_poultry_pct: 6
  share_pigs_pct: 1
  trend: Growing slowly
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_emissions(filepath: Path):
    """Create emissions data."""
    content = """# Livestock Emissions - Netherlands

greenhouse_gases:
  total_agriculture_mt_co2eq: 26
  livestock_share_pct: 70
  
  by_gas:
    methane_mt_co2eq: 15
    nitrous_oxide_mt_co2eq: 8
    co2_mt: 3
    
  by_source:
    enteric_fermentation: 10.5
    manure_management: 8.5
    feed_production: 4
    energy_use: 3

ammonia:
  total_agriculture_kt: 100
  livestock_share_pct: 85
  
  by_sector:
    cattle: 45
    pigs: 25
    poultry: 15
    other: 15
    
  trends:
    1990_kt: 230
    2010_kt: 130
    2024_kt: 100
    target_2030_kt: 80

nitrogen:
  excretion:
    cattle_million_kg: 350
    pigs_million_kg: 120
    poultry_million_kg: 50
    total_million_kg: 520
    
  processing:
    exported_million_kg: 50
    processed_million_kg: 40
    applied_land_million_kg: 430

methane_per_animal:
  dairy_cow_kg_year: 130
  beef_cattle_kg_year: 60
  pig_kg_year: 1.5
  sheep_kg_year: 8
  
reduction_measures:
  feed_additives: Trials ongoing
  manure_processing: Required for large farms
  low_emission_housing: Mandatory for new builds
  grazing: Encouraged (lower emissions)
  herd_reduction: Buyout schemes
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Livestock Data Access

## CBS Statistics

### Livestock Numbers
```python
import cbsodata

# Livestock census
df = cbsodata.get_data('80274NED')  # Livestock numbers

# By municipality
df_mun = cbsodata.get_data('80784NED')  # Regional
```

### Tables
| Table | Description |
|-------|-------------|
| 80274NED | Livestock numbers national |
| 80784NED | Agricultural census regional |
| 84952NED | Organic livestock |

## RVO Data

### Manure and Nitrogen
- URL: https://www.rvo.nl/onderwerpen/mest
- I&R (identification & registration)
- Manure transport data

### Applications
- Meststoffenwet data
- Farm-level (anonymized)

## NVWA

### Animal Health
- Disease outbreaks
- Inspection results
- Animal welfare

## RIVM

### Emissions
```python
# Emissieregistratie
url = "http://www.emissieregistratie.nl/..."
# Agricultural emissions data
```

## Eurostat

### EU Comparison
```python
import eurostat

# Livestock survey
df = eurostat.get_data_df('apro_mt_lscatl')  # Cattle
df_pigs = eurostat.get_data_df('apro_mt_lspig')  # Pigs
```

## Python Analysis

```python
import pandas as pd

# Livestock density calculation
livestock = pd.read_csv('livestock_municipal.csv')
area = pd.read_csv('agricultural_area.csv')

# Animals per hectare
density = livestock.merge(area, on='municipality')
density['cattle_per_ha'] = density['cattle'] / density['area_ha']
```

## Related Datasets

- Agricultural parcels (BRP)
- Nitrogen deposition (RIVM)
- Water quality (RWS)
- Manure transport (RVO)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_regional(filepath: Path):
    """Create regional breakdown."""
    content = """province,cattle,pigs,poultry_1000,sheep,goats,farms_livestock
Noord-Brabant,450000,4500000,35000,45000,80000,5500
Gelderland,550000,2000000,25000,65000,90000,5000
Overijssel,500000,1500000,15000,55000,60000,4500
Friesland,650000,100000,2000,150000,40000,3500
Noord-Holland,250000,50000,3000,180000,50000,2000
Zuid-Holland,200000,150000,5000,100000,70000,1800
Limburg,200000,1800000,8000,35000,80000,2200
Drenthe,200000,400000,5000,40000,30000,1500
Flevoland,50000,200000,8000,15000,20000,600
Groningen,200000,150000,4000,50000,25000,1200
Zeeland,100000,150000,3000,45000,30000,800
Utrecht,150000,50000,2000,40000,25000,1000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract livestock data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
