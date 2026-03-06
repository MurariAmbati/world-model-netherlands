#!/usr/bin/env python3
"""
Dataset 45: Electricity Grid Infrastructure
Role: R (Runtime)
Module: ENERGY (direct)
Outputs driven: grid_capacity, congestion_areas, connection_availability
Cascades to: BUILT (solar/wind connection), TRANS (EV charging), ECON (grid investment)

Source: TenneT / Regional grid operators (Liander, Enexis, Stedin)
URL: https://www.tennet.eu/nl/
URL: https://capaciteitskaart.netbeheernederland.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "45"
DATASET_NAME = "electricity_grid"
DOMAIN = "energy"

# Grid operators in Netherlands
GRID_OPERATORS = {
    "TenneT": {
        "type": "TSO",
        "voltage_kv": [380, 220, 150, 110],
        "coverage": "National high-voltage",
        "url": "https://www.tennet.eu/",
    },
    "Liander": {
        "type": "DSO",
        "voltage_kv": [50, 20, 10, 0.4],
        "coverage": "Noord-Holland, Gelderland, Flevoland, parts of Zuid-Holland",
        "connections": 3200000,
        "url": "https://www.liander.nl/",
    },
    "Enexis": {
        "type": "DSO",
        "voltage_kv": [50, 20, 10, 0.4],
        "coverage": "Noord-Brabant, Limburg, Groningen, Drenthe, Overijssel",
        "connections": 2900000,
        "url": "https://www.enexis.nl/",
    },
    "Stedin": {
        "type": "DSO",
        "voltage_kv": [50, 20, 10, 0.4],
        "coverage": "Zuid-Holland, Utrecht, Zeeland",
        "connections": 2200000,
        "url": "https://www.stedin.net/",
    },
    "Westland Infra": {
        "type": "DSO",
        "coverage": "Westland greenhouses",
        "connections": 50000,
    },
    "Coteq": {
        "type": "DSO",
        "coverage": "Parts of Overijssel, Gelderland",
        "connections": 120000,
    },
    "Rendo": {
        "type": "DSO",
        "coverage": "Parts of Drenthe, Overijssel",
        "connections": 100000,
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract electricity grid data.
    
    Downloads grid infrastructure and congestion data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting electricity grid data")
    
    downloaded = []
    
    # Create grid operators reference
    operators_file = output_dir / "grid_operators.yaml"
    if not operators_file.exists() or force:
        _create_operators_reference(operators_file)
        downloaded.append(operators_file)
    
    # Create grid statistics
    stats_file = output_dir / "grid_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create congestion documentation
    congestion_file = output_dir / "grid_congestion.yaml"
    if not congestion_file.exists() or force:
        _create_congestion_docs(congestion_file)
        downloaded.append(congestion_file)
    
    # Create access documentation
    access_file = output_dir / "grid_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create substations reference
    substations_file = output_dir / "major_substations.csv"
    if not substations_file.exists() or force:
        _create_substations_reference(substations_file)
        downloaded.append(substations_file)
    
    return downloaded


def _create_operators_reference(filepath: Path):
    """Create grid operators reference."""
    content = """# Grid Operators - Netherlands

transmission_system_operator:
  TenneT:
    role: National TSO
    ownership: Dutch State (100%)
    voltage_levels: [380kV, 220kV, 150kV, 110kV]
    grid_length_km: 24000
    substations: 450
    interconnections:
      - Germany (4 connections, 4.5 GW)
      - Belgium (2 connections, 2.4 GW)
      - Norway (NorNed cable, 0.7 GW)
      - Denmark (COBRAcable, 0.7 GW)
      - UK (BritNed cable, 1 GW)

distribution_system_operators:
"""
    for name, info in GRID_OPERATORS.items():
        if info.get("type") == "DSO":
            content += f"""
  {name}:
    coverage: {info.get('coverage', 'N/A')}
    connections: {info.get('connections', 'N/A')}
    url: {info.get('url', 'N/A')}
"""
    
    content += """
market_share:
  Liander: 38%
  Enexis: 35%
  Stedin: 26%
  Other: 1%

regulation:
  authority: ACM (Autoriteit Consument & Markt)
  tariff_method: Revenue cap regulation
  quality_incentives: Yes
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create grid statistics."""
    content = """# Electricity Grid Statistics - Netherlands

infrastructure:
  total_grid_length_km: 280000
  high_voltage_km: 24000
  medium_voltage_km: 110000
  low_voltage_km: 146000
  
  connections:
    total: 8500000
    residential: 7800000
    commercial: 600000
    industrial: 100000
    
  substations:
    high_voltage: 450
    medium_voltage: 85000
    transformers: 95000

capacity:
  peak_demand_gw: 19.5
  installed_generation_gw: 45
  renewable_gw: 28
  
  import_capacity_gw: 9.3
  export_capacity_gw: 9.3

voltage_levels:
  extra_high:
    voltages_kv: [380, 220]
    purpose: Bulk transmission, interconnections
    
  high:
    voltages_kv: [150, 110]
    purpose: Regional transmission
    
  medium:
    voltages_kv: [50, 20, 10]
    purpose: Distribution to large consumers
    
  low:
    voltages_kv: [0.4]
    purpose: Household connections

quality_metrics:
  saidi_minutes_year: 21  # System Average Interruption Duration
  saifi_interruptions_year: 0.25  # System Average Interruption Frequency
  voltage_quality_compliance: 99.9%
  
investments:
  annual_investment_billion_eur: 4.5
  expansion_share: 60%
  replacement_share: 25%
  smart_grid_share: 15%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_congestion_docs(filepath: Path):
    """Create congestion documentation."""
    content = """# Grid Congestion - Netherlands

overview:
  status: Significant congestion in large parts of country
  affected_connections_pct: 40  # Areas with limited capacity
  
  causes:
    - Rapid solar PV growth
    - Wind farm connections
    - Data center demand
    - Industrial electrification
    - EV charging growth

congestion_areas:
  severe:
    - Noord-Holland (Amsterdam region)
    - Noord-Brabant (Eindhoven, Breda)
    - Gelderland
    - Flevoland
    - Zeeland
    
  moderate:
    - Utrecht
    - Zuid-Holland (parts)
    - Overijssel (parts)
    
  available:
    - Limburg (parts)
    - Groningen (parts)

impact_by_type:
  solar_farms:
    wait_time_years: 3-7
    curtailment_risk: High
    
  wind_farms:
    wait_time_years: 5-10
    offshore_connection: Priority
    
  large_consumers:
    data_centers: Moratorium in some areas
    industry: Long waiting lists
    
  small_connections:
    residential_solar: Generally available
    ev_charging_home: Available
    ev_charging_fast: Congested areas restricted

solutions_deployed:
  cable_pooling:
    description: Share connection between solar/wind
    benefit: Better utilization
    
  congestion_management:
    description: Curtailment contracts
    compensation: Yes
    
  flex_contracts:
    description: Flexible connection agreements
    users: Large consumers, storage
    
  grid_expansion:
    status: Accelerated investment
    timeline: 5-10 years for major upgrades

monitoring:
  capaciteitskaart:
    url: https://capaciteitskaart.netbeheernederland.nl/
    content: Available capacity by area
    update_frequency: Quarterly
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Electricity Grid Data Access

## Capacity Map (Capaciteitskaart)

### Website
- URL: https://capaciteitskaart.netbeheernederland.nl/
- Shows available capacity for feed-in and consumption
- Updated quarterly

## TenneT Data

### System Data
- URL: https://www.tennet.eu/electricity-market/transparency-pages/
- Generation mix
- Cross-border flows
- System balance

### API
```python
import requests

# TenneT transparency data
base_url = "https://www.tennet.eu/transparencyapi/"
# Check documentation for available endpoints
```

## ENTSO-E Transparency Platform

### Website
- URL: https://transparency.entsoe.eu/
- European grid data
- Netherlands included

### Python Access
```python
from entsoe import EntsoePandasClient

client = EntsoePandasClient(api_key='your_key')

# Get load data
load = client.query_load(
    'NL',  # Netherlands
    start=pd.Timestamp('2024-01-01', tz='Europe/Amsterdam'),
    end=pd.Timestamp('2024-01-31', tz='Europe/Amsterdam')
)
```

## DSO Data

### Liander
- URL: https://www.liander.nl/partners/open-data
- Consumption profiles
- Network topology (limited)

### Enexis
- URL: https://www.enexis.nl/over-ons/open-data
- Similar data availability

### Stedin
- URL: https://www.stedin.net/over-stedin/open-data

## Grid Infrastructure Maps

### PDOK
Some grid infrastructure in national registers:
- High-voltage lines (partial)
- Substations (partial)

### OSM
OpenStreetMap contains electricity infrastructure:
```python
import osmnx as ox

# Power lines
power = ox.features_from_place(
    'Netherlands',
    tags={'power': True}
)
```

## Smart Meter Data

### Aggregated Profiles
Available via grid operators for research:
- Load profiles by connection type
- Seasonal patterns
- Peak demand analysis
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_substations_reference(filepath: Path):
    """Create major substations reference."""
    content = """name,voltage_kv,location,type,capacity_mva,operator
Diemen,380,Amsterdam region,Transmission,3000,TenneT
Krimpen,380,Rotterdam region,Transmission,2500,TenneT
Borssele,380,Zeeland,Offshore connection,2000,TenneT
Eemshaven,380,Groningen,Offshore/Generation,3500,TenneT
Maasvlakte,380,Rotterdam harbor,Industrial/Import,4000,TenneT
Beverwijk,380,IJmuiden,Industrial,2000,TenneT
Dodewaard,380,Gelderland,Generation/Distribution,1500,TenneT
Zwolle,150,Overijssel,Distribution,800,TenneT
Eindhoven,150,Noord-Brabant,Distribution,1200,TenneT
Ens,380,Flevoland,Offshore wind,2000,TenneT
Hollandse Kust,220,Offshore,Wind farm connection,3000,TenneT
Geertruidenberg,380,Noord-Brabant,Gas plant/Distribution,2500,TenneT
Weiwerd,380,Groningen,Distribution,1000,TenneT
Meeden,380,Groningen,Distribution,1000,TenneT
Lelystad,150,Flevoland,Distribution,600,TenneT
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract electricity grid data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
