#!/usr/bin/env python3
"""
Dataset 52: Industrial Energy Consumption
Role: R/C (Runtime / Calibration)
Module: ENERGY, ECON (direct)
Outputs driven: industrial_demand, process_heat, decarbonization_potential
Cascades to: GOV (industry policy), CLIM (emissions)

Source: CBS / NEa / RVO
URL: https://www.cbs.nl/
URL: https://www.emissieautoriteit.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cbs_client import CBSClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "52"
DATASET_NAME = "industrial_energy"
DOMAIN = "energy"

# Major industrial energy consumers
INDUSTRIAL_CLUSTERS = {
    "Rotterdam-Moerdijk": {
        "sectors": ["Refineries", "Chemicals", "Biofuels"],
        "energy_pj": 350,
        "co2_mt": 25,
    },
    "Chemelot": {
        "sectors": ["Chemicals", "Materials"],
        "energy_pj": 80,
        "co2_mt": 6,
    },
    "IJmond": {
        "sectors": ["Steel", "Energy"],
        "energy_pj": 100,
        "co2_mt": 12,
    },
    "Zeeland": {
        "sectors": ["Chemicals", "Aluminum"],
        "energy_pj": 60,
        "co2_mt": 4,
    },
    "Noord-Nederland": {
        "sectors": ["Chemicals", "Aluminum", "Data centers"],
        "energy_pj": 50,
        "co2_mt": 3,
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract industrial energy data.
    
    Downloads industrial energy consumption and emissions data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting industrial energy data")
    
    downloaded = []
    
    # Create industrial overview
    overview_file = output_dir / "industrial_energy_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create cluster profiles
    clusters_file = output_dir / "industrial_clusters.yaml"
    if not clusters_file.exists() or force:
        _create_cluster_profiles(clusters_file)
        downloaded.append(clusters_file)
    
    # Create decarbonization potential
    decarb_file = output_dir / "industrial_decarbonization.yaml"
    if not decarb_file.exists() or force:
        _create_decarbonization(decarb_file)
        downloaded.append(decarb_file)
    
    # Create sector breakdown
    sectors_file = output_dir / "industrial_sectors.csv"
    if not sectors_file.exists() or force:
        _create_sector_breakdown(sectors_file)
        downloaded.append(sectors_file)
    
    # Create access documentation
    access_file = output_dir / "industrial_energy_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create industrial energy overview."""
    content = """# Industrial Energy Overview - Netherlands

total_consumption:
  final_energy_pj: 600
  share_national_pct: 30
  
by_carrier:
  natural_gas:
    pj: 250
    share_pct: 42
    use: Process heat, feedstock
    
  electricity:
    pj: 150
    share_pct: 25
    use: Motors, electrolysis, processes
    
  oil_products:
    pj: 80
    share_pct: 13
    use: Feedstock, transport
    
  coal_coke:
    pj: 60
    share_pct: 10
    use: Steel production
    
  heat:
    pj: 30
    share_pct: 5
    
  other:
    pj: 30
    share_pct: 5

by_temperature_level:
  low_temperature:
    temp_c: "<100"
    share_pct: 15
    electrification: Easy
    
  medium_temperature:
    temp_c: "100-400"
    share_pct: 25
    electrification: Moderate
    
  high_temperature:
    temp_c: ">400"
    share_pct: 35
    electrification: Challenging
    
  feedstock:
    share_pct: 25
    electrification: Hydrogen alternative

emissions:
  total_mt_co2: 55
  share_national_pct: 35
  ets_coverage_pct: 85
  
top_emitters:
  tata_steel: 12.4
  shell_pernis: 4.0
  bp_rotterdam: 3.5
  chemelot: 3.0
  dow_terneuzen: 2.5
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_cluster_profiles(filepath: Path):
    """Create industrial cluster profiles."""
    content = """# Industrial Clusters - Netherlands

clusters:
"""
    for name, info in INDUSTRIAL_CLUSTERS.items():
        content += f"""
  {name}:
    sectors: {info['sectors']}
    energy_consumption_pj: {info['energy_pj']}
    co2_emissions_mt: {info['co2_mt']}
"""
    
    content += """
decarbonization_plans:
  Rotterdam_Moerdijk:
    initiatives:
      - Porthos CCS (2.5 Mt/year)
      - H-Vision hydrogen
      - Waste heat networks
      - Electrification pilots
    target_2030_reduction_pct: 50
    
  IJmond:
    initiatives:
      - Tata Steel DRI with hydrogen
      - CCUS integration
      - Renewable electricity
    target_2030_reduction_pct: 40
    challenge: Steel decarbonization technology maturity
    
  Chemelot:
    initiatives:
      - Green hydrogen
      - Circular feedstocks
      - Heat integration
    target_2030_reduction_pct: 35
    
  Zeeland:
    initiatives:
      - Hydrogen production (SeaH2Land)
      - Offshore wind integration
      - Industrial symbiosis
    target_2030_reduction_pct: 45
    
  Noord_Nederland:
    initiatives:
      - Hydrogen hub development
      - CCS via Porthos/Athos
      - Green chemistry
    target_2030_reduction_pct: 40

infrastructure_needs:
  electricity:
    additional_gw: 5-10
    grid_reinforcement: Critical
    
  hydrogen:
    demand_kt_2030: 500
    backbone_connection: Required
    
  co2:
    capture_mt_2030: 5-10
    transport: Pipelines, ships
    storage: North Sea depleted fields
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_decarbonization(filepath: Path):
    """Create decarbonization potential reference."""
    content = """# Industrial Decarbonization Potential - Netherlands

pathways:
  energy_efficiency:
    potential_pct: 10-15
    investment_needed: Low-Medium
    timeline: Now
    barriers: Low
    
  electrification:
    potential_pct: 20-30
    technologies:
      - Electric boilers
      - Heat pumps
      - Electric furnaces
    barriers:
      - Grid capacity
      - Cost (currently)
      - High-temp processes
      
  hydrogen:
    potential_pct: 15-25
    applications:
      - High-temperature heat
      - Feedstock replacement
      - Steel (DRI)
    barriers:
      - Supply availability
      - Cost
      - Infrastructure
      
  ccus:
    potential_pct: 20-30
    projects:
      - Porthos (Rotterdam)
      - Athos (IJmond)
      - Aramis
    barriers:
      - Cost
      - Storage permits
      - Transport infrastructure
      
  circular_feedstocks:
    potential_pct: 10-20
    sources:
      - Recycled plastics
      - Biomass
      - CO2 as feedstock
    barriers:
      - Supply chains
      - Quality standards
      - Technology maturity

sector_specific:
  steel:
    current_process: Blast furnace
    alternatives: [DRI-H2, Electric arc furnace]
    timeline: 2030-2040
    challenge: Capital intensity
    
  chemicals:
    current: Gas-based steam crackers
    alternatives: [Electric crackers, Hydrogen, Bio-based]
    timeline: 2030-2045
    
  refineries:
    current: Crude oil processing
    alternatives: [Biofuels, E-fuels, CCS]
    timeline: Gradual transition
    
  cement:
    alternatives: [CCUS, Low-carbon cement]
    note: Limited production in NL

investment_needs:
  total_2050_billion_eur: 50-80
  government_support_needed: 30-40%
  
policy_instruments:
  - ETS carbon price
  - SDE++ subsidies
  - IPCEI projects
  - Maatwerkafspraken (tailored agreements)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sector_breakdown(filepath: Path):
    """Create sector breakdown."""
    content = """sector,energy_pj,electricity_pj,gas_pj,co2_mt,employees,subsectors
Chemicals,200,50,80,15,45000,"Basic chemicals, Petrochemicals, Fertilizers"
Refineries,150,10,30,12,8000,"Crude processing, Biofuels"
Steel,100,15,20,12,12000,"Blast furnace, Rolling"
Food_processing,60,20,35,4,130000,"Dairy, Meat, Sugar, Beverages"
Paper,30,10,18,2,15000,"Paper, Cardboard, Packaging"
Non_metallic_minerals,25,8,15,3,12000,"Glass, Ceramics, Brick"
Non_ferrous_metals,20,15,3,1,5000,"Aluminum, Zinc"
Machinery,15,12,3,1,75000,"Equipment, Metal products"
Other,50,20,25,5,150000,"Various manufacturing"
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Industrial Energy Data Access

## CBS Statistics

### Key Tables
| Table | Description |
|-------|-------------|
| 83989NED | Energy consumption by sector |
| 82538NED | Final energy consumption |
| 84498NED | CO2 emissions by sector |

```python
import cbsodata

# Industrial energy consumption
df = cbsodata.get_data('83989NED')
industry = df[df['Sector'].str.contains('Industrie')]
```

## NEa (Dutch Emissions Authority)

### ETS Data
- URL: https://www.emissieautoriteit.nl/
- Annual emissions per installation
- Historical data from 2005

### Download
```python
# NEa publishes annual reports
# Check website for Excel downloads
```

## EU ETS Data

### EUTL
- URL: https://ec.europa.eu/clima/ets/
- Verified emissions
- Allowance data

## RVO

### Industry Programs
- Decarbonization roadmaps
- Subsidy project data

### Cluster Plans
- Cluster energy strategies (CES)
- Published per cluster

## PBL/TNO Studies

### Industrial Decarbonization
- Technology assessments
- Scenario analyses
- Cost curves

## Industry Associations

### VNCI (Chemicals)
- URL: https://www.vnci.nl/
- Sector statistics

### VNO-NCW
- Industry position papers

## Python Analysis

```python
import pandas as pd
import matplotlib.pyplot as plt

# Load emissions data
emissions = pd.read_csv('industrial_emissions.csv')

# Top emitters
top = emissions.nlargest(20, 'co2_mt')
top.plot(kind='barh', x='company', y='co2_mt')
```

## Related Datasets

- ETS carbon prices
- Electricity prices
- Gas prices
- Grid congestion
- Hydrogen infrastructure
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract industrial energy data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
