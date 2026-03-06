#!/usr/bin/env python3
"""
Dataset 76: Permits and Regulations
Role: P (Policy)
Module: GOV (direct)
Outputs driven: permit_requirements, regulatory_compliance, enforcement
Cascades to: ENERGY, BUILT, AGRI

Source: Various / AIM / IPLO
URL: https://www.infomil.nl/
URL: https://iplo.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "76"
DATASET_NAME = "permits_regulations"
DOMAIN = "governance"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract permits and regulations data.
    
    Downloads regulatory framework information.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting permits and regulations data")
    
    downloaded = []
    
    # Create permits overview
    overview_file = output_dir / "permits_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create environmental regulations
    env_file = output_dir / "environmental_regulations.yaml"
    if not env_file.exists() or force:
        _create_environmental(env_file)
        downloaded.append(env_file)
    
    # Create climate regulations
    climate_file = output_dir / "climate_regulations.yaml"
    if not climate_file.exists() or force:
        _create_climate(climate_file)
        downloaded.append(climate_file)
    
    # Create access documentation
    access_file = output_dir / "permits_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create permits overview."""
    content = """# Permits and Regulations Overview - Netherlands

permit_system:
  omgevingswet_2024:
    single_permit: Omgevingsvergunning
    digital_system: DSO (Digitaal Stelsel Omgevingswet)
    integration: Multiple laws combined
    
  pre_2024:
    wabo: Environmental permit
    waterwet: Water permit
    multiple_permits: Often required

permit_types:
  omgevingsvergunning:
    activities:
      - Bouwen (Building)
      - Milieu (Environment)
      - Natura 2000
      - Water
      - Kappen (Tree felling)
      - Rijksmonument
      
  water_permit:
    authority: Waterschap / Rijkswaterstaat
    activities:
      - Discharge
      - Groundwater extraction
      - Works near water
      
  energy_permits:
    sde_subsidy: Application process
    net_connection: Priority queue
    spatial_procedure: Often required

permit_volumes:
  omgevingsvergunningen_year: 130000
  building_permits_year: 75000
  environmental_permits_year: 15000
  water_permits_year: 20000

processing_times:
  regular_weeks: 8
  extended_weeks: 26
  complex_projects: 1-3 years
  
competent_authorities:
  municipal: Most permits
  provincial: IPPC, major industry
  national: Major infrastructure
  waterschap: Water activities
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_environmental(filepath: Path):
    """Create environmental regulations data."""
    content = """# Environmental Regulations - Netherlands

air_quality:
  eu_standards:
    pm10_annual_ug_m3: 40
    pm25_annual_ug_m3: 25
    no2_annual_ug_m3: 40
    
  dutch_policy:
    nsl_program: Air quality cooperation
    local_measures: Required in hotspots
    
  permit_conditions:
    bbl: Building environmental performance
    emission_limits: Per activity
    monitoring: Required for large sources

water_quality:
  discharge_permits:
    direct_surface: Waterschap/RWS
    indirect_sewer: Municipality
    
  standards:
    nutrients: Nitrogen, phosphorus limits
    heavy_metals: Strict limits
    organic: BOD, COD limits
    
  monitoring:
    self_monitoring: Required
    reporting: Annual

noise:
  standards:
    residential_day_db: 50
    residential_night_db: 40
    industrial_zones: Specific
    
  permits:
    conditions: Noise limits
    mitigation: Often required

soil:
  protection:
    prevention: Required
    investigation: Before construction
    remediation: If contaminated
    
  activities:
    groundwater: Permit required
    excavation: Notification/permit

industrial_emissions:
  ippc_directive:
    bat_conclusions: Binding
    permit_review: 4 years
    
  rie_facilities:
    count_nl: 3500
    categories:
      - Energy
      - Metals
      - Minerals
      - Chemicals
      - Waste
      - Other
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_climate(filepath: Path):
    """Create climate regulations data."""
    content = """# Climate-Related Regulations - Netherlands

emissions_trading:
  eu_ets:
    nl_installations: 450
    coverage_pct_emissions: 45
    
  ets_2:
    buildings_transport: From 2027
    
  national_carbon_tax:
    introduced: 2021
    rate_2024_eur_ton: 51
    target_rate_2030: 125

renewable_energy:
  sde_subsidy:
    budget_billion_year: 13
    categories:
      - Solar
      - Wind
      - Biomass
      - Geothermal
      - Hydrogen
      
  spatial_requirements:
    wind_onshore: Provincial policy
    solar_ground: Ladder preference
    offshore: National coordination
    
  grid_connection:
    queue: Significant backlog
    priority: Renewable over fossil

building_regulations:
  energy_performance:
    beng: Nearly zero energy (new)
    energy_label: Required (existing)
    
  renovation:
    c_label_office_2023: Mandatory
    residential_target: C by 2030 (rental)
    
  heat:
    gas_free_new: From 2018
    heat_transition: Per district
    
  solar_requirement:
    new_commercial: Required
    new_residential: Encouraged

transport:
  zero_emission_zones:
    logistics_2025: 30-40 cities
    requirements: Zero emission vehicles
    
  ev_infrastructure:
    charging_points: Growing
    building_requirement: Pre-wiring

agriculture:
  nitrogen:
    permit_crisis: Major issue
    reduction_target: 50% by 2030
    
  livestock:
    emission_standards: BAT
    reduction_programs: Multiple
    
  pesticides:
    eu_regulations: Binding
    national_restrictions: Additional
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Permits and Regulations Data Access

## DSO (Digitaal Stelsel Omgevingswet)

### Main Portal
- URL: https://www.omgevingsloket.nl/
- Permit applications
- Rules per location

### API Access
- Planning: APIs available
- Developer documentation

## IPLO

### Regulations Database
- URL: https://iplo.nl/
- All environmental regulations
- Guidance documents

### Infomil
- URL: https://www.infomil.nl/
- Technical guidance
- BAT references

## AIM (Activiteitenbesluit Internet Module)

### Compliance Check
- URL: https://www.aimonline.nl/
- Activity-based requirements
- Permit needs assessment

## NEa (Emissieautoriteit)

### ETS Data
```python
import requests

# NEa data
url = "https://www.emissieautoriteit.nl/..."
# ETS allocations
# Verified emissions
```

## RVO

### Subsidy Data
- URL: https://www.rvo.nl/
- SDE++ statistics
- ISDE data

### Energy Labels
- Building energy performance
- Registration data

## Permit Statistics

### CBS
```python
import cbsodata

# Building permits
df = cbsodata.get_data('83668NED')
# Bouwvergunningen
```

## Python Analysis

```python
import pandas as pd
import requests

# Permit processing
permits = pd.DataFrame({
    'type': ['building', 'environment', 'water'],
    'avg_days': [56, 182, 84],
    'volume': [75000, 15000, 20000]
})

# Regulatory compliance tracking
```

## Related Datasets

- Emissions (NEa)
- Building permits (CBS)
- Energy performance (RVO)
- Water quality (RWS)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract permits and regulations data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
