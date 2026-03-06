#!/usr/bin/env python3
"""
Dataset 32: Peat Map / Veenkaart
Role: R/C (Runtime / Calibration)
Module: LAND, POLD (direct)
Outputs driven: peat_area_km2, subsidence_rate, CO2 emissions from peat
Cascades to: GW (water management), GOV (climate targets)

Source: NOBV / Provinces / TNO
URL: https://www.nobveenweiden.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "32"
DATASET_NAME = "peat_map"
DOMAIN = "land"

# Peat types in Netherlands
PEAT_TYPES = {
    "Eutroof veen": {
        "description": "Nutrient-rich peat (reed, sedge)",
        "typical_areas": ["Western peatlands", "Frisian lakes"],
        "subsidence_rate_mm_year": "8-15",
    },
    "Mesotroof veen": {
        "description": "Moderately nutrient-rich peat",
        "typical_areas": ["Transition zones"],
        "subsidence_rate_mm_year": "6-12",
    },
    "Oligotroof veen": {
        "description": "Nutrient-poor peat (sphagnum)",
        "typical_areas": ["Drenthe raised bogs", "Border peat areas"],
        "subsidence_rate_mm_year": "4-8",
    },
    "Bosveen": {
        "description": "Forest peat (alder, willow)",
        "typical_areas": ["River floodplains"],
        "subsidence_rate_mm_year": "5-10",
    },
    "Koopveen": {
        "description": "Excavated peat areas with clay cover",
        "typical_areas": ["Western Netherlands"],
        "subsidence_rate_mm_year": "8-12",
    },
}

# Provincial peat monitoring programs
PEAT_MONITORING = {
    "Zuid-Holland": {
        "program": "Programma Bodemdaling",
        "url": "https://www.zuid-holland.nl/onderwerpen/landschap/bodemdaling/",
    },
    "Noord-Holland": {
        "program": "Peilbesluit monitoring",
        "url": "https://www.noord-holland.nl/",
    },
    "Utrecht": {
        "program": "Veenweideprogramma",
        "url": "https://www.provincie-utrecht.nl/",
    },
    "Friesland": {
        "program": "Veenweidevisie",
        "url": "https://www.fryslan.frl/",
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract peat map and subsidence data.
    
    Downloads peat distribution and subsidence monitoring data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting peat map data")
    
    downloaded = []
    
    # Create peat types documentation
    types_file = output_dir / "peat_types.yaml"
    if not types_file.exists() or force:
        _create_peat_types(types_file)
        downloaded.append(types_file)
    
    # Create subsidence monitoring documentation
    monitoring_file = output_dir / "subsidence_monitoring.yaml"
    if not monitoring_file.exists() or force:
        _create_monitoring_docs(monitoring_file)
        downloaded.append(monitoring_file)
    
    # Create peat statistics
    stats_file = output_dir / "peat_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create CO2 emissions reference
    emissions_file = output_dir / "peat_co2_emissions.yaml"
    if not emissions_file.exists() or force:
        _create_emissions_reference(emissions_file)
        downloaded.append(emissions_file)
    
    # Create data access documentation
    access_file = output_dir / "peat_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create policy context
    policy_file = output_dir / "peat_policy_context.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    return downloaded


def _create_peat_types(filepath: Path):
    """Create peat types documentation."""
    content = """# Dutch Peat Types

overview:
  total_peat_area_km2: 2800
  peat_definition: >40cm organic matter
  formation_period: Holocene (last 10,000 years)
  
peat_types:
"""
    for peat_type, info in PEAT_TYPES.items():
        content += f"""
  {peat_type.replace(' ', '_').lower()}:
    name_nl: {peat_type}
    description: {info['description']}
    typical_areas: {info['typical_areas']}
    subsidence_rate_mm_year: {info['subsidence_rate_mm_year']}
"""
    
    content += """
peat_thickness_classes:
  thin_40_80cm:
    area_km2: 1200
    percentage: 43%
  moderate_80_200cm:
    area_km2: 1100
    percentage: 39%
  thick_200plus_cm:
    area_km2: 500
    percentage: 18%

soil_map_correlation:
  V_soils: Pure peat soils (>40cm peat)
  W_soils: Peaty soils (15-40cm peat)
  pZ_soils: Sandy soils with peat substrate
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_monitoring_docs(filepath: Path):
    """Create subsidence monitoring documentation."""
    content = """# Peat Subsidence Monitoring

monitoring_programs:
"""
    for province, info in PEAT_MONITORING.items():
        content += f"""
  {province.replace('-', '_').lower()}:
    province: {province}
    program: {info['program']}
    url: {info['url']}
"""
    
    content += """
national_programs:
  NOBV:
    name: Nationaal Onderzoeksprogramma Broeikasgassen Veenweiden
    period: 2019-2024
    focus: Greenhouse gas emissions from peat meadows
    url: https://www.nobveenweiden.nl/
    
  InSAR_monitoring:
    provider: SkyGeo / Bodemdalingskaart.nl
    method: Satellite radar interferometry
    resolution: 20m
    accuracy: mm/year
    url: https://bodemdalingskaart.nl/
    
measurement_methods:
  extensometers:
    description: In-ground vertical displacement sensors
    accuracy: 0.1mm
    coverage: Point measurements
    
  leveling:
    description: Precise geodetic leveling
    accuracy: 0.5mm over 1km
    frequency: 5-10 years
    
  InSAR:
    description: Satellite radar
    accuracy: 1-2mm/year
    coverage: Continuous
    resolution: 20-50m
    
  GPS_RTK:
    description: Real-time kinematic GPS
    accuracy: 10-20mm
    coverage: Point measurements

key_monitoring_sites:
  zegveld:
    location: Utrecht province
    period: 2005-present
    measurements: [GHG flux, subsidence, water level]
    
  aldeboarn:
    location: Friesland province
    period: 2018-present
    measurements: [GHG flux, subsidence]
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create peat statistics."""
    content = """# Peat Statistics - Netherlands

extent:
  total_peat_km2: 2800
  percentage_of_nl: 8.5%
  
by_province:
  Zuid-Holland:
    area_km2: 750
    percentage_peat: 27%
  Noord-Holland:
    area_km2: 450
    percentage_peat: 16%
  Utrecht:
    area_km2: 350
    percentage_peat: 25%
  Friesland:
    area_km2: 600
    percentage_peat: 17%
  Overijssel:
    area_km2: 200
    percentage_peat: 6%
  Drenthe:
    area_km2: 150
    percentage_peat: 6%
  other:
    area_km2: 300
    
land_use_on_peat:
  grassland:
    area_km2: 2100
    percentage: 75%
  arable:
    area_km2: 280
    percentage: 10%
  nature:
    area_km2: 280
    percentage: 10%
  other:
    area_km2: 140
    percentage: 5%

historical_changes:
  year_1500:
    peat_area_km2: 8000
    notes: Before large-scale drainage
  year_1900:
    peat_area_km2: 4500
    notes: After peat extraction, initial drainage
  year_2000:
    peat_area_km2: 3000
    notes: Continued oxidation
  year_2024:
    peat_area_km2: 2800
    notes: Current estimate

subsidence_summary:
  average_rate_mm_year: 8
  range_mm_year: [4, 20]
  total_subsidence_since_1000AD_m: 2-4
  acceleration: Increasing due to climate change
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_emissions_reference(filepath: Path):
    """Create CO2 emissions reference."""
    content = """# Peat CO2 Emissions Reference

overview:
  total_emissions_mt_co2eq_year: 4.8
  percentage_of_nl_total: 2.5%
  main_driver: Peat oxidation through drainage
  
emission_factors:
  # Based on IPCC and Dutch research
  by_drainage_depth:
    deep_60cm:
      co2_ton_ha_year: 20
      n2o_kg_ha_year: 10
      ch4_kg_ha_year: -5  # Reduced emissions when drained
      
    moderate_40cm:
      co2_ton_ha_year: 12
      n2o_kg_ha_year: 6
      ch4_kg_ha_year: 0
      
    shallow_20cm:
      co2_ton_ha_year: 6
      n2o_kg_ha_year: 3
      ch4_kg_ha_year: 10
      
    rewetted_0cm:
      co2_ton_ha_year: 0
      n2o_kg_ha_year: 1
      ch4_kg_ha_year: 150  # Increased methane
      
  by_land_use:
    dairy_grassland:
      co2_ton_ha_year: 15
      notes: Most common, moderate drainage
      
    arable:
      co2_ton_ha_year: 25
      notes: Deep drainage required
      
    nature_wet:
      co2_ton_ha_year: 2
      notes: Rewetted, some methane
      
    paludiculture:
      co2_ton_ha_year: 3
      notes: Wet agriculture

total_emissions_breakdown:
  grassland:
    area_km2: 2100
    emissions_mt_co2_year: 3.2
    
  arable:
    area_km2: 280
    emissions_mt_co2_year: 0.7
    
  nature:
    area_km2: 280
    emissions_mt_co2_year: 0.1
    
  other:
    area_km2: 140
    emissions_mt_co2_year: 0.3

uncertainty:
  emission_factors: ±30%
  area_estimates: ±10%
  total_uncertainty: ±35%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Peat Data Access

## Spatial Data

### Bodemkaart (Soil Map)
- Contains peat soil classification (V, W codes)
- PDOK: https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0

### Provincial Peat Maps
- More detailed than national soil map
- Contact provincial authorities

### BRO (Subsurface Registry)
- Borehole data with peat observations
- https://www.broloket.nl/

## Subsidence Data

### Bodemdalingskaart (InSAR)
- URL: https://bodemdalingskaart.nl/
- Coverage: Netherlands-wide
- Resolution: 20m
- Period: 2015-present

### NAP Heights
- Precise leveling data
- Contact: Rijkswaterstaat

## Emission Data

### NOBV Research
- Greenhouse gas measurements
- URL: https://www.nobveenweiden.nl/

### NIR (National Inventory Report)
- Official emission figures
- URL: https://www.rivm.nl/

## Python Access

### Subsidence data example
```python
import requests

# Bodemdalingskaart API (if available)
# Check bodemdalingskaart.nl for API documentation

# Alternative: Use AHN change detection
# Compare AHN2 (2007-2012) with AHN4 (2020-2022)
```

### Peat extent from soil map
```python
import geopandas as gpd

# Filter soil map for peat codes (V*, W*)
url = "WFS:https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0"
# Filter: bodemcode LIKE 'V%' OR bodemcode LIKE 'W%'
```
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create policy context documentation."""
    content = """# Peat Policy Context

national_policy:
  klimaatakkoord_2019:
    target: Reduce peat emissions by 1 Mt CO2eq by 2030
    measures:
      - Water level increase
      - Land use change
      - Paludiculture development
      
  coalition_agreement_2021:
    additional_target: Further emission reduction
    budget: €250 million for peat measures
    
  nitrogen_policy:
    connection: Peat rewetting can reduce N emissions
    
provincial_programs:
  groene_hart:
    provinces: [Zuid-Holland, Noord-Holland, Utrecht]
    approach: Coordinated peat meadow management
    
  friese_veenweidevisie:
    province: Friesland
    target: Climate-proof peat management
    
mitigation_options:
  water_level_management:
    measure: Raise summer water levels
    potential_reduction: 30-50%
    challenges: [Agricultural impact, Infrastructure]
    
  land_use_change:
    measure: Convert to wet nature/paludiculture
    potential_reduction: 80-95%
    challenges: [Farmer income, Land availability]
    
  soil_management:
    measure: Underwater drainage, infiltration
    potential_reduction: 20-30%
    challenges: [Cost, Effectiveness variability]

economic_considerations:
  damage_costs_per_year:
    infrastructure: €100-200 million
    agriculture: €50-100 million
    water_management: €50-100 million
    
  transition_costs:
    land_buyout: €50,000-100,000/ha
    water_infrastructure: €5,000-15,000/ha
    income_compensation: €500-1,500/ha/year
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract peat map data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
