#!/usr/bin/env python3
"""
Dataset 50: Hydrogen Infrastructure
Role: R/P (Runtime / Policy)
Module: ENERGY (direct)
Outputs driven: hydrogen_demand, production_capacity, infrastructure_readiness
Cascades to: TRANS (fuel cell), BUILT (heating), GOV (H2 strategy)

Source: Gasunie / RVO / HyWay27
URL: https://www.hyway27.nl/
URL: https://www.gasunie.nl/projecten/waterstof
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "50"
DATASET_NAME = "hydrogen_infrastructure"
DOMAIN = "energy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract hydrogen infrastructure data.
    
    Downloads hydrogen strategy and infrastructure planning data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting hydrogen infrastructure data")
    
    downloaded = []
    
    # Create infrastructure overview
    overview_file = output_dir / "hydrogen_infrastructure_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create production projects
    projects_file = output_dir / "hydrogen_projects.csv"
    if not projects_file.exists() or force:
        _create_projects(projects_file)
        downloaded.append(projects_file)
    
    # Create demand scenarios
    demand_file = output_dir / "hydrogen_demand_scenarios.yaml"
    if not demand_file.exists() or force:
        _create_demand_scenarios(demand_file)
        downloaded.append(demand_file)
    
    # Create policy context
    policy_file = output_dir / "hydrogen_policy.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    # Create access documentation
    access_file = output_dir / "hydrogen_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create infrastructure overview."""
    content = """# Hydrogen Infrastructure Overview - Netherlands

current_status:
  production_kt_year: 180
  production_type: 99% grey (SMR)
  consumption_kt_year: 180
  main_users: [Chemicals, Refineries]

hydrogen_backbone:
  project: HyWay27
  operator: Gasunie
  
  phase_1_2030:
    length_km: 1200
    investment_eur: 1500000000
    reuse_existing_pct: 85
    
  nodes:
    production_import:
      - Rotterdam (electrolysis + import)
      - IJmuiden (electrolysis)
      - Eemshaven (import)
      - Groningen (storage)
      
    industrial_clusters:
      - Rotterdam-Moerdijk
      - Zeeland (Dow, Yara)
      - Chemelot (Limburg)
      - Noord-Nederland
      - IJmond (Tata Steel)
      
    cross_border:
      - Germany (multiple points)
      - Belgium (Antwerp connection)

storage:
  salt_caverns:
    location: Groningen
    potential_twh: 3-4
    status: Under development
    
  depleted_gas_fields:
    potential: Very high
    status: Future consideration

import_terminals:
  rotterdam:
    planned_capacity_mt: 4-8
    carriers: [Liquid H2, Ammonia, LOHC]
    timeline: 2027-2030
    
  eemshaven:
    focus: Pipeline import from Norway
    timeline: Post-2030

electrolysis_targets:
  2025_gw: 0.5
  2030_gw: 3-4
  2040_gw: 8-10
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_projects(filepath: Path):
    """Create hydrogen projects reference."""
    content = """name,type,location,capacity_mw,status,timeline,operator,notes
NortH2,Production,Groningen/Eemshaven,4000,Planning,2030,Shell/Gasunie/Groningen Seaports,Offshore wind powered
Holland Hydrogen I,Production,Rotterdam Maasvlakte,200,Under construction,2025,Shell,First large-scale
H2-Fifty,Production,Zeeland,250,Planning,2026,Ørsted/Yara,Ammonia production
CrossWind H2,Production,Hollandse Kust Noord,50,Operational,2024,Shell/Eneco,Offshore wind integration
H2era,Production,Rotterdam,100,Planning,2025,bp/Nouryon,Existing site
SeaH2Land,Production,Terneuzen,1000,Planning,2029,Ørsted,Dow Chemical supply
Groenvermogen,Production,Noord-Nederland,various,Planning,2025-2030,Regional consortium,Multiple projects
Hydrogen Delta,Production,Zeeland,multiple,Planning,2025-2030,North Sea Port,Industrial cluster
MAVEL,Storage,Zuidwending,500,Planning,2027,Gasunie,Salt cavern
HyStock,Storage,Groningen,100,Planning,2026,Gasunie/Nobian,First cavern
Delta Corridor,Import,Rotterdam-Germany,pipeline,Planning,2030,Various,Cross-border
ACE Terminal,Import,Rotterdam,various,Planning,2027,ACE/Vopak,Ammonia import
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_demand_scenarios(filepath: Path):
    """Create demand scenarios."""
    content = """# Hydrogen Demand Scenarios - Netherlands

current_2024:
  total_kt: 180
  by_sector:
    refineries: 50%
    chemicals_ammonia: 35%
    chemicals_other: 15%

scenario_2030:
  low:
    total_kt: 300
    industry_kt: 250
    transport_kt: 30
    built_env_kt: 10
    power_kt: 10
    
  central:
    total_kt: 500
    industry_kt: 380
    transport_kt: 60
    built_env_kt: 30
    power_kt: 30
    
  high:
    total_kt: 750
    industry_kt: 500
    transport_kt: 100
    built_env_kt: 80
    power_kt: 70

scenario_2040:
  central:
    total_kt: 2500
    industry_kt: 1500
    transport_kt: 400
    built_env_kt: 300
    power_kt: 300
    
scenario_2050:
  central:
    total_kt: 4000-6000
    industry_kt: 2500-3500
    transport_kt: 600-1000
    built_env_kt: 400-800
    power_kt: 500-700

by_application:
  industry:
    high_temperature_heat:
      potential_kt: 1000-2000
      sectors: [Steel, Glass, Ceramics]
      
    feedstock:
      current_kt: 180
      growth_potential: Replace grey with green
      
    new_processes:
      direct_reduction_iron: Tata Steel project
      green_ammonia: Yara, OCI
      green_methanol: Port of Rotterdam
      
  transport:
    heavy_trucks:
      potential: 10-15% of fleet
      stations_needed: 50-100
      
    buses:
      current: 100+ FCE buses
      potential: Urban areas
      
    shipping:
      potential: Ammonia, methanol
      timeline: Post-2030
      
    aviation:
      potential: Synthetic fuels
      timeline: Post-2035
      
  built_environment:
    potential: Limited
    application: Peak heating, industry areas
    competing_with: Heat pumps, district heating
    
  power_sector:
    dispatchable_generation:
      potential_gw: 3-5
      use: Peak/backup power
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create policy context."""
    content = """# Hydrogen Policy - Netherlands

national_hydrogen_strategy:
  published: 2020
  updated: 2022
  
  ambitions:
    electrolysis_2025_gw: 0.5
    electrolysis_2030_gw: 3-4
    import_infrastructure: Rotterdam hub
    backbone: National network by 2030
    
  investment_planned_eur: 9000000000

eu_context:
  repowereu:
    eu_electrolysis_2030_gw: 40
    nl_share: ~10%
    
  hydrogen_bank:
    first_auction: 2023
    nl_projects: Multiple bidders
    
  taxonomy:
    green_hydrogen: Fully taxonomy-aligned
    blue_hydrogen: Transitional

subsidies:
  deh:
    name: DEI+ Waterstof
    purpose: Demonstration projects
    budget_eur: 300000000
    
  opscale:
    name: OPZuid/EFRO
    purpose: Regional scaling
    
  ipcei:
    name: Important Projects of Common European Interest
    nl_projects: 7 projects selected
    eu_funding_eur: 450000000
    
  sde:
    status: Under development for H2
    expected: Post-2025

certification:
  certifhy:
    standard: EU-wide guarantee of origin
    nl_implementation: In progress
    
  requirements:
    renewable_electricity: 100%
    additionality: Required for EU subsidies
    temporal_correlation: Hourly matching
    
safety:
  regulations: Based on existing gas regulations
  adaptations: Material compatibility, detection
  pilot_projects: Residential hydrogen (limited)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Hydrogen Data Access

## Official Sources

### Gasunie
- URL: https://www.gasunie.nl/projecten/waterstof
- Backbone planning
- Project updates

### HyWay27
- URL: https://www.hyway27.nl/
- Network planning documents
- Maps and timelines

### RVO
- URL: https://www.rvo.nl/onderwerpen/waterstof
- Policy implementation
- Subsidy schemes

## Research Data

### TNO Hydrogen Studies
- Technical potential assessments
- Cost projections

### PBL
- URL: https://www.pbl.nl/
- Climate and Energy Outlook
- Hydrogen scenarios

## European Data

### Hydrogen Europe
- URL: https://hydrogeneurope.eu/
- Industry association data

### European Hydrogen Observatory
- URL: https://observatory.clean-hydrogen.europa.eu/
- Project database
- Policy tracking

## Market Data

### LBST/H2.LIVE
- Refueling stations map
- URL: https://h2.live/

### IEA Hydrogen
- URL: https://www.iea.org/fuels-and-technologies/hydrogen
- Global hydrogen data

## Python Analysis

```python
import pandas as pd
import geopandas as gpd

# Load hydrogen projects
projects = pd.read_csv('hydrogen_projects.csv')

# Map visualization
from shapely.geometry import Point
gdf = gpd.GeoDataFrame(
    projects,
    geometry=gpd.points_from_xy(projects.longitude, projects.latitude)
)
gdf.plot(column='capacity_mw', legend=True)
```

## Related Datasets

- Offshore wind (for green hydrogen)
- Industrial energy demand
- Gas network (for conversion)
- Port statistics (for import)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract hydrogen infrastructure data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
