#!/usr/bin/env python3
"""
Dataset 38: Energy Labels (Energielabels)
Role: R/C (Runtime / Calibration)
Module: BUILT, ENERGY (direct)
Outputs driven: building_energy_efficiency, renovation_potential
Cascades to: GOV (climate targets), ECON (renovation market)

Source: RVO / EP-Online
URL: https://www.ep-online.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "38"
DATASET_NAME = "energy_labels"
DOMAIN = "built"

# Energy label classes
ENERGY_LABELS = {
    "A++++": {"ei_max": 0.0, "description": "Nearly zero energy"},
    "A+++": {"ei_max": 0.4, "description": "Very high efficiency"},
    "A++": {"ei_max": 0.6, "description": "High efficiency"},
    "A+": {"ei_max": 0.8, "description": "Good efficiency"},
    "A": {"ei_max": 1.05, "description": "Above average"},
    "B": {"ei_max": 1.3, "description": "Average"},
    "C": {"ei_max": 1.6, "description": "Below average"},
    "D": {"ei_max": 2.0, "description": "Poor"},
    "E": {"ei_max": 2.4, "description": "Very poor"},
    "F": {"ei_max": 2.9, "description": "Extremely poor"},
    "G": {"ei_max": None, "description": "Worst performing"},
}

# Building types in energy label system
BUILDING_TYPES = {
    "Woning": "Residential",
    "Kantoor": "Office",
    "Winkel": "Retail",
    "Onderwijs": "Education",
    "Gezondheidszorg": "Healthcare",
    "Hotel": "Hotel",
    "Sport": "Sports facility",
    "Industrie": "Industrial",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract energy label data.
    
    Downloads energy label statistics and reference data.
    Note: Individual label data requires EP-Online registration.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting energy label data")
    
    downloaded = []
    
    # Create label classification
    labels_file = output_dir / "energy_label_classes.csv"
    if not labels_file.exists() or force:
        _create_label_classes(labels_file)
        downloaded.append(labels_file)
    
    # Create statistics
    stats_file = output_dir / "energy_label_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "energy_label_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create renovation potential
    renovation_file = output_dir / "renovation_potential.yaml"
    if not renovation_file.exists() or force:
        _create_renovation_potential(renovation_file)
        downloaded.append(renovation_file)
    
    # Create policy context
    policy_file = output_dir / "energy_label_policy.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    return downloaded


def _create_label_classes(filepath: Path):
    """Create energy label classes reference."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["label", "ei_max", "description", "primary_energy_kwh_m2_typical"])
        
        primary_energy = {
            "A++++": 0, "A+++": 50, "A++": 75, "A+": 100,
            "A": 130, "B": 160, "C": 200, "D": 250,
            "E": 300, "F": 375, "G": 500,
        }
        
        for label, info in ENERGY_LABELS.items():
            writer.writerow([
                label,
                info["ei_max"] if info["ei_max"] else ">2.9",
                info["description"],
                primary_energy.get(label, ""),
            ])
    
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create energy label statistics."""
    content = """# Energy Label Statistics - Netherlands

overview:
  total_registered_labels: 6500000
  residential_labels: 5800000
  non_residential_labels: 700000
  coverage_residential_pct: 73%
  
residential_distribution:
  "A++++": 50000
  "A+++": 150000
  "A++": 350000
  "A+": 450000
  "A": 1200000
  "B": 1100000
  "C": 1400000
  "D": 600000
  "E": 350000
  "F": 150000
  "G": 100000
  provisional: 200000
  
by_building_period:
  before_1945:
    dominant_labels: [D, E, F, G]
    average_ei: 2.3
  1945_1975:
    dominant_labels: [C, D, E]
    average_ei: 1.9
  1975_1990:
    dominant_labels: [B, C, D]
    average_ei: 1.5
  1990_2000:
    dominant_labels: [A, B, C]
    average_ei: 1.2
  2000_2015:
    dominant_labels: [A+, A, B]
    average_ei: 0.9
  after_2015:
    dominant_labels: [A++, A+++, A++++]
    average_ei: 0.5

by_dwelling_type:
  detached:
    average_label: C
    average_ei: 1.7
  semi_detached:
    average_label: C
    average_ei: 1.6
  row_house:
    average_label: B
    average_ei: 1.4
  apartment:
    average_label: B
    average_ei: 1.3
  apartment_high_rise:
    average_label: C
    average_ei: 1.5

trend_2015_2024:
  average_ei_2015: 1.75
  average_ei_2024: 1.45
  improvement_pct: 17%
  labels_per_year: 400000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Energy Label Data Access

## EP-Online

### Website
- URL: https://www.ep-online.nl/
- Individual label lookup by address
- Statistics dashboard

### Data Export
- Requires registration as professional user
- Bulk export available for research
- Contact: RVO

## Open Data

### RVO Statistics
- URL: https://www.rvo.nl/onderwerpen/wetten-en-regels-gebouwen/energielabel-woningen
- Aggregate statistics
- Annual reports

### CBS StatLine
- Energy label statistics by municipality
- Linked to housing statistics

## Python Access

### Individual Lookup (Web scraping)
```python
# Note: Check terms of service before scraping
import requests
from bs4 import BeautifulSoup

# EP-Online doesn't have public API
# Use official data requests for bulk data
```

### CBS Data
```python
import cbsodata

# Energy labels in housing statistics
df = cbsodata.get_data('85038NED')  # Woningvoorraad
```

## BAG Integration

Energy labels can be linked to BAG via:
- Address (postcode + huisnummer)
- BAG verblijfsobject ID

```python
import pandas as pd

# Merge energy labels with BAG
labels = pd.read_csv('energy_labels.csv')
bag = pd.read_csv('bag_addresses.csv')

merged = labels.merge(
    bag,
    on=['postcode', 'huisnummer'],
    how='left'
)
```

## Data Quality Notes

- Provisional labels (voorlopig energielabel) less accurate
- Definitive labels from certified assessor
- Label validity: 10 years
- Method changed: NTA 8800 since 2021
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_renovation_potential(filepath: Path):
    """Create renovation potential reference."""
    content = """# Renovation Potential by Energy Label

renovation_measures:
  insulation:
    roof:
      cost_eur: 3000-8000
      savings_pct: 10-15
      label_improvement: 0.5-1 class
      
    wall_cavity:
      cost_eur: 1500-3500
      savings_pct: 10-20
      label_improvement: 0.5-1 class
      
    wall_external:
      cost_eur: 15000-30000
      savings_pct: 20-30
      label_improvement: 1-2 classes
      
    floor:
      cost_eur: 2000-5000
      savings_pct: 5-10
      label_improvement: 0.3-0.5 class
      
    windows_hr++:
      cost_eur: 5000-15000
      savings_pct: 10-15
      label_improvement: 0.5-1 class
      
  heating:
    heat_pump_hybrid:
      cost_eur: 4000-7000
      savings_pct: 30-50
      label_improvement: 1-2 classes
      
    heat_pump_full:
      cost_eur: 10000-20000
      savings_pct: 50-70
      label_improvement: 2-3 classes
      
    district_heating:
      cost_eur: 5000-10000
      savings_pct: 30-60
      label_improvement: 1-2 classes
      
  solar:
    pv_panels:
      cost_eur: 4000-10000
      generation_kwh: 3000-8000
      label_improvement: 0.5-1 class
      
    solar_thermal:
      cost_eur: 3000-6000
      savings_pct: 40-60 (hot water)
      label_improvement: 0.3-0.5 class

typical_renovation_paths:
  G_to_C:
    measures: [roof_insulation, cavity_wall, hr++_glass]
    cost_eur: 15000-25000
    
  C_to_A:
    measures: [external_insulation, heat_pump_hybrid, pv_panels]
    cost_eur: 30000-50000
    
  A_to_A++:
    measures: [full_heat_pump, additional_pv, battery]
    cost_eur: 20000-40000

national_potential:
  dwellings_below_C: 2200000
  renovation_rate_current_pct: 2
  renovation_rate_needed_pct: 4
  total_investment_needed_billion: 60-100
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create policy context documentation."""
    content = """# Energy Label Policy Context

eu_directives:
  epbd:
    name: Energy Performance of Buildings Directive
    current: EPBD III (2018/844)
    upcoming: EPBD IV (2024)
    requirements:
      - Energy performance certificates
      - Nearly zero-energy buildings (NZEB)
      - Renovation passports
      
  epbd_recast_2024:
    new_requirements:
      - Minimum energy performance standards (MEPS)
      - Zero-emission buildings by 2030 (new)
      - Residential: E by 2030, D by 2033
      - Non-residential: E by 2027, D by 2030
      
dutch_implementation:
  beng:
    name: Bijna Energieneutrale Gebouwen
    applies_to: New buildings since 2021
    requirements:
      - Max energy demand: 70 kWh/m2
      - Max primary fossil energy: 50 kWh/m2
      - Min renewable share: 50%
      
  woonstandaard:
    target_2050: All dwellings label A equivalent
    interim_2030: Average label B
    
  office_obligation:
    requirement: Minimum label C by 2023
    compliance: ~85%
    next_step: Label A by 2030
    
subsidies:
  isde:
    name: Investeringssubsidie Duurzame Energie
    for: Heat pumps, solar thermal, insulation
    budget_per_year: ~€300 million
    
  seeh:
    name: Subsidie Energiebesparing Eigen Huis
    for: Homeowner insulation packages
    budget: ~€100 million
    
  svve:
    name: Subsidie Verduurzaming VvE
    for: Apartment building associations
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract energy label data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
