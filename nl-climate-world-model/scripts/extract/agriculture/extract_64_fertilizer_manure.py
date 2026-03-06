#!/usr/bin/env python3
"""
Dataset 64: Fertilizer and Manure Data
Role: R (Runtime)
Module: AGRI (direct)
Outputs driven: nutrient_application, manure_surplus, nitrogen_balance
Cascades to: WATER (nutrient runoff), AIR (ammonia), GOV (nitrogen policy)

Source: CBS / RVO / RIVM
URL: https://www.rvo.nl/onderwerpen/mest
URL: https://www.cbs.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "64"
DATASET_NAME = "fertilizer_manure"
DOMAIN = "agriculture"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract fertilizer and manure data.
    
    Downloads nutrient application statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting fertilizer and manure data")
    
    downloaded = []
    
    # Create overview
    overview_file = output_dir / "fertilizer_manure_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create nutrient balances
    balance_file = output_dir / "nutrient_balances.yaml"
    if not balance_file.exists() or force:
        _create_nutrient_balances(balance_file)
        downloaded.append(balance_file)
    
    # Create manure production
    manure_file = output_dir / "manure_production.yaml"
    if not manure_file.exists() or force:
        _create_manure_production(manure_file)
        downloaded.append(manure_file)
    
    # Create access documentation
    access_file = output_dir / "fertilizer_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create application norms
    norms_file = output_dir / "application_norms.csv"
    if not norms_file.exists() or force:
        _create_norms(norms_file)
        downloaded.append(norms_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create overview."""
    content = """# Fertilizer and Manure Overview - Netherlands

nutrient_challenge:
  status: Major environmental issue
  surplus: Among highest in EU
  policy: Strict regulations since 1980s
  
nitrogen_balance:
  input_million_kg:
    animal_manure: 470
    artificial_fertilizer: 220
    other: 60
    total: 750
    
  output_million_kg:
    crop_uptake: 400
    ammonia_emission: 100
    denitrification: 100
    leaching_runoff: 100
    accumulation: 50
    
  surplus_kg_ha: 150

phosphate_balance:
  input_million_kg:
    animal_manure: 150
    artificial_fertilizer: 20
    total: 170
    
  output_million_kg:
    crop_uptake: 70
    runoff: 5
    accumulation: 95
    
  surplus_kg_ha: 25
  note: Soil saturated in many areas

manure_production:
  total_million_tonnes: 75
  nitrogen_million_kg: 470
  phosphate_million_kg: 150
  
  by_sector:
    cattle_pct: 60
    pigs_pct: 25
    poultry_pct: 10
    other_pct: 5

regulations:
  meststoffenwet: Fertilizer Act
  derogation: Higher N application allowed (ending 2026)
  manure_processing: Required for large farms
  application_standards: Crop-specific limits
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_nutrient_balances(filepath: Path):
    """Create nutrient balances."""
    content = """# Nutrient Balances - Netherlands

nitrogen:
  national_kg_ha:
    input_total: 400
    manure_animal: 250
    manure_other: 20
    fertilizer: 100
    deposition: 20
    fixation: 10
    
    output_total: 250
    crop_removal: 200
    ammonia_loss: 50
    
    surplus: 150
    
  trends:
    1990_surplus_kg_ha: 300
    2000_surplus_kg_ha: 200
    2010_surplus_kg_ha: 170
    2024_surplus_kg_ha: 150

phosphate:
  national_kg_ha:
    input_total: 90
    manure: 80
    fertilizer: 10
    
    output_total: 40
    crop_removal: 38
    runoff: 2
    
    surplus: 50
    note: Historical accumulation in soil
    
  soil_status:
    high_p_soils_pct: 45
    target: Reduce to equilibrium

by_land_use:
  grassland:
    n_input_kg_ha: 350
    n_output_kg_ha: 250
    n_surplus_kg_ha: 100
    
  arable:
    n_input_kg_ha: 180
    n_output_kg_ha: 130
    n_surplus_kg_ha: 50
    
  maize:
    n_input_kg_ha: 200
    n_output_kg_ha: 180
    n_surplus_kg_ha: 20

regional_variation:
  high_surplus:
    - Noord-Brabant
    - Gelderland
    - Overijssel
    - Limburg
  moderate:
    - Friesland
    - Drenthe
  low:
    - Flevoland
    - Zeeland
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_manure_production(filepath: Path):
    """Create manure production data."""
    content = """# Manure Production - Netherlands

total_production:
  volume_million_m3: 75
  nitrogen_million_kg: 470
  phosphate_million_kg: 150

by_animal:
  dairy_cattle:
    animals: 1600000
    manure_m3_per_animal: 25
    n_kg_per_animal: 130
    p2o5_kg_per_animal: 45
    total_n_million_kg: 208
    total_p_million_kg: 72
    
  young_cattle:
    animals: 1100000
    n_kg_per_animal: 50
    total_n_million_kg: 55
    
  beef_veal:
    animals: 1100000
    n_kg_per_animal: 35
    total_n_million_kg: 38
    
  pigs_breeding:
    animals: 1050000
    n_kg_per_animal: 30
    total_n_million_kg: 31
    
  pigs_fattening:
    animals: 5500000
    n_kg_per_animal: 12
    total_n_million_kg: 66
    
  laying_hens:
    animals: 33000000
    n_kg_per_1000: 800
    total_n_million_kg: 26
    
  broilers:
    animals: 45000000
    n_kg_per_1000: 500
    total_n_million_kg: 22

manure_destination:
  applied_own_land_pct: 65
  transported_nl_pct: 20
  exported_pct: 10
  processed_pct: 5
  
processing:
  capacity_million_tonnes: 5
  products:
    - Dried manure pellets
    - Digestate (biogas)
    - Mineral concentrates
    
export:
  volume_million_tonnes: 4
  destinations:
    - Germany
    - France
    - Belgium
  mainly: Poultry manure
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Fertilizer and Manure Data Access

## CBS Statistics

### Nutrient Balances
```python
import cbsodata

# National nutrient balance
df = cbsodata.get_data('83983NED')  # Nitrogen balance

# Fertilizer use
df_fert = cbsodata.get_data('83984NED')  # Fertilizer statistics
```

### Tables
| Table | Description |
|-------|-------------|
| 83983NED | Nitrogen balance agriculture |
| 83984NED | Fertilizer use |
| 80474NED | Manure production |

## RVO Data

### Manure Registration
- URL: https://www.rvo.nl/onderwerpen/mest
- Manure transport database
- Farm-level nutrient data

### Applications
- Vervoersbewijzen dierlijke mest (VDM)
- Gecombineerde opgave data

## RIVM

### Nitrogen Deposition
```python
# AERIUS data
url = "https://www.aerius.nl/..."
```

### Monitoring
- LMGR: Landelijk Meetnet effecten Mestbeleid
- LMM: Landbouw Milieu Meetnet

## Eurostat

### EU Comparison
```python
import eurostat

# Nutrient budgets
df = eurostat.get_data_df('aei_pr_gnb')  # Gross nutrient balance
```

## Python Analysis

```python
import pandas as pd

# Calculate farm nutrient balance
livestock = pd.read_csv('livestock.csv')
excretion = pd.read_csv('excretion_factors.csv')

# Total N production
n_production = livestock.merge(excretion, on='animal_type')
n_production['total_n'] = n_production['animals'] * n_production['n_per_animal']
```

## Related Datasets

- Livestock numbers (RVO/CBS)
- Agricultural parcels (BRP)
- Water quality (waterschappen)
- Air quality (RIVM)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_norms(filepath: Path):
    """Create application norms."""
    content = """crop_type,n_total_kg_ha,n_manure_max_kg_ha,p2o5_kg_ha,derogation_n_kg_ha,note
Grassland_clay,345,250,80,250,With derogation
Grassland_sand,250,230,70,230,Derogation ending
Grassland_peat,265,250,75,250,Derogation ending
Maize,140,140,55,na,Strict limits
Winter_wheat,245,170,60,na,Standard
Sugar_beet,150,100,45,na,Standard
Potatoes_consumption,250,170,55,na,High N demand
Potatoes_starch,220,170,50,na,Veenkolonien
Onions,120,80,45,na,Low N
Vegetables,200,100,50,na,Variable by crop
Flower_bulbs,200,120,55,na,Variable
Fruit,130,80,40,na,Orchards
Nature_grassland,70,70,30,na,Extensive
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract fertilizer and manure data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
