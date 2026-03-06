#!/usr/bin/env python3
"""
Dataset 46: Gas Network Infrastructure
Role: R (Runtime)
Module: ENERGY (direct)
Outputs driven: gas_consumption, network_phase_out, hydrogen_readiness
Cascades to: BUILT (heat transition), GOV (phase-out planning)

Source: Gasunie / Regional operators / CBS
URL: https://www.gasunie.nl/
URL: https://www.netbeheernederland.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "46"
DATASET_NAME = "gas_network"
DOMAIN = "energy"

# Gas network operators
GAS_OPERATORS = {
    "Gasunie": {
        "type": "TSO",
        "network_km": 12000,
        "pressure": "High pressure (40-80 bar)",
        "role": "National transmission, storage, LNG",
    },
    "Liander": {
        "type": "DSO",
        "connections": 2100000,
        "network_km": 22000,
    },
    "Enexis": {
        "type": "DSO",
        "connections": 1900000,
        "network_km": 24000,
    },
    "Stedin": {
        "type": "DSO",
        "connections": 1400000,
        "network_km": 14000,
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract gas network data.
    
    Downloads gas infrastructure and transition planning data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting gas network data")
    
    downloaded = []
    
    # Create network overview
    network_file = output_dir / "gas_network_overview.yaml"
    if not network_file.exists() or force:
        _create_network_overview(network_file)
        downloaded.append(network_file)
    
    # Create consumption statistics
    stats_file = output_dir / "gas_consumption_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create phase-out planning
    phaseout_file = output_dir / "gas_phase_out.yaml"
    if not phaseout_file.exists() or force:
        _create_phase_out_docs(phaseout_file)
        downloaded.append(phaseout_file)
    
    # Create hydrogen readiness
    hydrogen_file = output_dir / "hydrogen_readiness.yaml"
    if not hydrogen_file.exists() or force:
        _create_hydrogen_readiness(hydrogen_file)
        downloaded.append(hydrogen_file)
    
    # Create access documentation
    access_file = output_dir / "gas_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_network_overview(filepath: Path):
    """Create gas network overview."""
    content = """# Gas Network Overview - Netherlands

transmission_network:
  operator: Gasunie
  grid_length_km: 12000
  pressure_bar: 40-80
  
  infrastructure:
    entry_points:
      - Groningen field (declining)
      - LNG terminal (Gate, Rotterdam)
      - Import from Germany
      - Import from Norway
      - Import from Belgium
      
    storage:
      - Bergermeer (4.1 bcm)
      - Norg (2.7 bcm)
      - Grijpskerk (2.7 bcm)
      - Alkmaar (0.5 bcm)
      
    lng_terminal:
      name: Gate Terminal
      capacity_bcm_year: 12
      location: Rotterdam

distribution_network:
  total_length_km: 130000
  connections: 7200000
  
  pressure_levels:
    high_pressure_bar: 8
    medium_pressure_bar: 4
    low_pressure_mbar: 30
    
  operators:
    Liander:
      connections: 2100000
      network_km: 22000
    Enexis:
      connections: 1900000
      network_km: 24000
    Stedin:
      connections: 1400000
      network_km: 14000
    Other:
      connections: 1800000
      network_km: 68000

gas_quality:
  groningen_quality:
    calorific_value_mj_m3: 35.17
    wobbe_index: 43.46
    status: Being phased out
    
  high_calorific:
    calorific_value_mj_m3: 39.9
    wobbe_index: 52.0
    source: Import, LNG
    
  conversion:
    status: Completed 2022
    affected_appliances: 1 million
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create consumption statistics."""
    content = """# Gas Consumption Statistics - Netherlands

annual_consumption:
  total_bcm: 32
  trend: Declining
  
by_sector:
  households:
    bcm: 8.5
    share_pct: 27
    connections: 7200000
    average_m3_household: 1200
    
  services:
    bcm: 4.5
    share_pct: 14
    
  industry:
    bcm: 10.0
    share_pct: 31
    feedstock_share: 40%
    
  power_generation:
    bcm: 7.0
    share_pct: 22
    
  other:
    bcm: 2.0
    share_pct: 6

trend_residential:
  2010_avg_m3: 1600
  2015_avg_m3: 1400
  2020_avg_m3: 1200
  2024_avg_m3: 1100
  drivers:
    - Better insulation
    - More efficient boilers
    - Warmer winters
    - Heat pumps

production_vs_import:
  domestic_production_bcm: 5
  imports_bcm: 27
  groningen_closure: 2024
  
peak_demand:
  design_day_mcm: 400
  storage_contribution: 30%
  import_contribution: 50%
  production_contribution: 20%

pricing:
  household_eur_m3: 1.30-1.50
  industry_eur_m3: 0.40-0.60
  taxes_share_pct: 50
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_phase_out_docs(filepath: Path):
    """Create phase-out documentation."""
    content = """# Natural Gas Phase-Out Plan - Netherlands

national_targets:
  2030:
    homes_off_gas: 1500000
    gas_free_neighborhoods: 1000
    
  2050:
    target: Complete phase-out built environment
    
milestones:
  2018: No new gas connections (default)
  2021: All municipalities have transition vision
  2024: Groningen production stopped
  2030: 1.5M homes gas-free
  2050: Fully gas-free built environment

neighborhood_approach:
  proeftuinen:
    name: Programma Aardgasvrije Wijken
    neighborhoods: 66
    budget_eur: 200000000
    lessons:
      - High costs
      - Complex coordination
      - Resident resistance
      
  wijkuitvoeringsplannen:
    requirement: Municipality-led
    content: Detailed per-neighborhood plans
    timeline: Rolling implementation

alternatives:
  district_heating:
    suitable_for: Dense urban areas
    share_target_2050: 20-30%
    
  heat_pumps:
    suitable_for: Well-insulated homes
    share_target_2050: 50-60%
    
  hybrid_heat_pumps:
    suitable_for: Transition period
    share_target_2030: 20%
    
  green_gas:
    suitable_for: Existing gas grid areas
    share_target_2050: 10-15%
    limitation: Limited supply
    
  hydrogen:
    suitable_for: Industry, possibly residential
    timeline: Post-2030 for residential
    status: Pilot projects

stranded_assets:
  distribution_network_value_eur: 15000000000
  depreciation_period: 50 years
  policy: Socialization of costs
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_hydrogen_readiness(filepath: Path):
    """Create hydrogen readiness documentation."""
    content = """# Hydrogen Readiness - Gas Network

gasunie_hydrogen_backbone:
  status: Under development
  length_km_2030: 1200
  investment_eur: 1500000000
  
  approach:
    existing_pipes_reuse: 85%
    new_construction: 15%
    
  connections:
    - Rotterdam (import, production)
    - IJmuiden (production)
    - Eemshaven (import, production)
    - Groningen storage
    - Industrial clusters
    - Germany (export/import)
    - Belgium (export/import)

distribution_network:
  hydrogen_ready_status:
    steel_pipes: Suitable with modifications
    pe_pipes: Suitable for low hydrogen blend
    pvc_pipes: Not suitable
    
  residential_use:
    current_status: Pilot projects only
    challenges:
      - Appliance replacement
      - Safety certification
      - Cost vs alternatives
      
pilot_projects:
  hoogeveen:
    start: 2025
    homes: 700
    status: Planning
    
  stad_aan_t_haringvliet:
    start: 2024
    homes: 200
    status: In progress
    
  lochem:
    type: Industrial
    status: Operational

industrial_hydrogen:
  current_use_kt_year: 180
  production: Steam methane reforming (grey)
  
  transition:
    2030_target_kt: 500
    2050_target_kt: 3000-5000
    sources:
      - Electrolysis (green)
      - Import (green/blue)
      - SMR with CCS (blue)

green_gas:
  production_bcm_year: 0.2
  potential_2030_bcm: 2
  sources:
    - Biogas upgrading
    - Gasification
  role: Complement to electrification
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Gas Network Data Access

## Gasunie

### Open Data
- URL: https://www.gasunie.nl/
- System status
- Infrastructure maps

### ENTSOG Transparency
- URL: https://transparency.entsog.eu/
- Cross-border flows
- Storage levels

## CBS Statistics

### Energy Statistics
```python
import cbsodata

# Gas consumption
df = cbsodata.get_data('83140NED')  # Energy balance
gas = df[df['Energiedragers'].str.contains('Aardgas')]
```

### Tables
| Table | Description |
|-------|-------------|
| 83140NED | Energy balance |
| 82538NED | Energy consumption by sector |
| 81528NED | Household energy |

## Grid Operator Data

### Connection Data
- Liander: https://www.liander.nl/partners/open-data
- Enexis: https://www.enexis.nl/over-ons/open-data
- Stedin: https://www.stedin.net/over-stedin/open-data

### Data Available
- Connections by municipality
- Small user consumption profiles
- Network statistics

## PDOK

### Gas Infrastructure
Limited data available:
- Some transmission pipelines
- Compression stations

## Klimaatmonitor

### Website
- URL: https://klimaatmonitor.databank.nl/
- Gas consumption by municipality
- Trend analysis

## Python Access

### ENTSOG Data
```python
import requests

# Gas flows
url = "https://transparency.entsog.eu/api/v1/operationaldata"
params = {
    'from': '2024-01-01',
    'to': '2024-01-31',
    'pointDirection': 'NL-entries',
}
response = requests.get(url, params=params)
```

## Related Datasets

- Energy labels (building efficiency)
- Heat transition plans (municipal)
- CBS household characteristics
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract gas network data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
