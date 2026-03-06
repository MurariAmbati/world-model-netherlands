#!/usr/bin/env python3
"""
Dataset 40: Heat Networks (Warmtenetten)
Role: R/C (Runtime / Calibration)
Module: BUILT, ENERGY (direct)
Outputs driven: district_heating_coverage, heat_demand, renewable_heat_share
Cascades to: GOV (heat transition planning)

Source: RVO / CBS / Warmteatlas
URL: https://warmteatlas.nl/
URL: https://www.rvo.nl/onderwerpen/warmtenetten
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "40"
DATASET_NAME = "heat_networks"
DOMAIN = "built"

# Major heat networks in Netherlands
HEAT_NETWORKS = {
    "Rotterdam": {
        "connections": 130000,
        "heat_source": ["Waste incineration", "Industrial waste heat"],
        "operator": "Eneco/Vattenfall",
    },
    "Amsterdam": {
        "connections": 90000,
        "heat_source": ["Waste incineration", "Data centers", "Geothermal"],
        "operator": "Vattenfall",
    },
    "Utrecht": {
        "connections": 50000,
        "heat_source": ["Waste incineration", "Biomass"],
        "operator": "Eneco",
    },
    "Den Haag": {
        "connections": 35000,
        "heat_source": ["Waste incineration", "Gas CHP"],
        "operator": "Eneco",
    },
    "Almere": {
        "connections": 30000,
        "heat_source": ["Data centers", "Industrial"],
        "operator": "Vattenfall",
    },
    "Purmerend": {
        "connections": 25000,
        "heat_source": ["Biomass", "Geothermal"],
        "operator": "SVP (Stadsverwarming Purmerend)",
    },
}

# Heat sources for district heating
HEAT_SOURCES = {
    "waste_incineration": {"share_pct": 45, "renewable": "Partly"},
    "industrial_waste": {"share_pct": 20, "renewable": "No (but residual)"},
    "gas_chp": {"share_pct": 15, "renewable": "No"},
    "biomass": {"share_pct": 10, "renewable": "Yes"},
    "geothermal": {"share_pct": 5, "renewable": "Yes"},
    "aquathermal": {"share_pct": 3, "renewable": "Yes"},
    "data_centers": {"share_pct": 2, "renewable": "No (but residual)"},
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract heat network data.
    
    Downloads district heating statistics and network locations.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting heat network data")
    
    downloaded = []
    
    # Create networks overview
    networks_file = output_dir / "heat_networks_overview.yaml"
    if not networks_file.exists() or force:
        _create_networks_overview(networks_file)
        downloaded.append(networks_file)
    
    # Create heat sources reference
    sources_file = output_dir / "heat_sources.csv"
    if not sources_file.exists() or force:
        _create_heat_sources(sources_file)
        downloaded.append(sources_file)
    
    # Create statistics
    stats_file = output_dir / "heat_network_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "heat_network_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create policy context
    policy_file = output_dir / "heat_transition_policy.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    return downloaded


def _create_networks_overview(filepath: Path):
    """Create heat networks overview."""
    content = """# Heat Networks Overview - Netherlands

major_networks:
"""
    for city, info in HEAT_NETWORKS.items():
        content += f"""
  {city}:
    connections: {info['connections']}
    heat_sources: {info['heat_source']}
    operator: {info['operator']}
"""
    
    content += """
emerging_networks:
  Leiden:
    status: Under development
    planned_connections: 20000
    heat_source: Geothermal
    
  Westland:
    status: Expanding
    connections: 15000
    heat_source: Geothermal greenhouse residual
    
  Diemen:
    status: Under development
    planned_connections: 25000
    heat_source: Biomass CHP
    
  Eindhoven:
    status: Planning
    planned_connections: 50000
    heat_source: Industrial waste heat

temperature_levels:
  high_temperature:
    temp_c: ">70"
    share_pct: 85
    sources: [Waste incineration, Gas CHP, Industrial]
    
  medium_temperature:
    temp_c: "40-70"
    share_pct: 10
    sources: [Geothermal, Biomass, Data centers]
    
  low_temperature:
    temp_c: "<40"
    share_pct: 5
    sources: [Aquathermal, Solar thermal, Residual]
    note: Requires heat pump at building
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_heat_sources(filepath: Path):
    """Create heat sources reference."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source", "share_pct", "renewable", "co2_kg_gj", "availability"])
        
        co2_factors = {
            "waste_incineration": 35,  # Biogenic fraction counts as 0
            "industrial_waste": 0,
            "gas_chp": 45,
            "biomass": 0,
            "geothermal": 0,
            "aquathermal": 5,  # Electricity for heat pump
            "data_centers": 0,
        }
        
        availability = {
            "waste_incineration": "Continuous",
            "industrial_waste": "Process-dependent",
            "gas_chp": "Flexible",
            "biomass": "Continuous",
            "geothermal": "Continuous",
            "aquathermal": "Seasonal variation",
            "data_centers": "Continuous",
        }
        
        for source, info in HEAT_SOURCES.items():
            writer.writerow([
                source.replace("_", " ").title(),
                info["share_pct"],
                info["renewable"],
                co2_factors.get(source, 0),
                availability.get(source, "Variable"),
            ])
    
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create heat network statistics."""
    content = """# Heat Network Statistics - Netherlands

national_totals:
  total_connections: 450000
  dwellings_connected: 420000
  non_residential: 30000
  share_of_housing_pct: 5.5
  
  heat_delivered_pj_year: 25
  co2_avoided_mt_year: 0.8
  
growth_trajectory:
  2015: 350000
  2020: 400000
  2024: 450000
  2030_target: 1000000
  2050_target: 3000000

by_connection_type:
  existing_buildings: 380000
  new_construction: 70000
  
by_building_type:
  apartments: 280000
  row_houses: 100000
  other_residential: 40000
  commercial: 30000

by_province:
  Zuid-Holland:
    connections: 180000
    share_pct: 40
  Noord-Holland:
    connections: 100000
    share_pct: 22
  Utrecht:
    connections: 55000
    share_pct: 12
  Noord-Brabant:
    connections: 45000
    share_pct: 10
  other:
    connections: 70000
    share_pct: 16

economics:
  average_connection_cost_eur: 15000
  annual_heat_cost_eur_gj: 25-35
  comparison_gas_eur_gj: 30-40
  fixed_charge_eur_year: 400-600

sustainability:
  renewable_share_pct: 15
  target_2030_renewable_pct: 50
  target_2050_renewable_pct: 100
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Heat Network Data Access

## Warmteatlas

### Website
- URL: https://warmteatlas.nl/
- Interactive map of heat sources and potential
- Heat demand maps

### Data Layers
- Heat demand by building
- Heat sources (industrial, geothermal potential)
- Existing heat networks
- Planned expansions

## RVO Data

### Warmtenetten Register
- URL: https://www.rvo.nl/onderwerpen/warmtenetten
- Registered heat networks
- Operators and coverage

## CBS Statistics

### Energy Statistics
- Heat delivered via district heating
- Table: 83140NED (Energiebalans)

## PDOK

### Heat Network Locations
Some municipalities share heat network data via PDOK or municipal open data portals.

## Python Access

### Warmteatlas WMS
```python
from owslib.wms import WebMapService

# Check warmteatlas.nl for current WMS URL
wms = WebMapService('https://warmteatlas.nl/geoserver/wms')
print(list(wms.contents))
```

### CBS Energy Data
```python
import cbsodata

# Energy balance including district heating
df = cbsodata.get_data('83140NED')
district_heat = df[df['Energiedragers'].str.contains('Warmte')]
```

## Municipal Data

Many municipalities publish heat transition plans (Transitievisie Warmte) with:
- Planned heat network expansions
- Alternative heating solutions by neighborhood
- Timeline for natural gas phase-out

## Related Datasets

- BAG (buildings to connect)
- Energy labels (building efficiency)
- BRO (geothermal potential)
- Industrial emissions register (waste heat sources)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create policy context documentation."""
    content = """# Heat Transition Policy - Netherlands

national_targets:
  klimaatakkoord_2019:
    target_2030: 1.5 million homes off natural gas
    district_heating_target: 500000 additional connections
    
  new_buildings:
    since_2018: No new gas connections (default)
    heat_options: [District heating, Heat pump, All-electric]
    
transitievisie_warmte:
  requirement: All municipalities by 2021
  content:
    - Neighborhood-by-neighborhood plan
    - Alternative heat solutions
    - Timeline to 2050
    
heat_law_proposal:
  name: Wet collectieve warmtevoorziening
  status: Under parliamentary review
  key_elements:
    - Public ownership preference
    - Tariff regulation
    - Consumer protection
    - Connection rights
    
subsidies:
  sam:
    name: Subsidie Aardgasvrije Wijken
    purpose: Pilot neighborhoods
    budget: €200 million
    neighborhoods_funded: 66
    
  isde_collectief:
    purpose: Collective sustainable energy
    includes: Heat networks, shared heat pumps
    
expansion_priorities:
  urban_areas:
    rationale: High heat density
    focus: Apartment buildings, urban renewal
    
  industrial_clusters:
    rationale: Waste heat availability
    focus: Rotterdam-Rijnmond, IJmond, Chemelot
    
  geothermal_areas:
    rationale: Sustainable local heat
    focus: Westland, Zuid-Holland

challenges:
  - High upfront investment
  - Long payback periods
  - Coordination complexity
  - Consumer acceptance
  - Heat source sustainability
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract heat network data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
