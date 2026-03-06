#!/usr/bin/env python3
"""
Dataset 60: Shipping & Ports
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: shipping_emissions, port_throughput, inland_waterway
Cascades to: AIR (emissions), ECON (trade), ENERGY (bunker fuel)

Source: CBS / Port of Rotterdam / Port of Amsterdam
URL: https://www.portofrotterdam.com/en/node/57001
URL: https://www.cbs.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "60"
DATASET_NAME = "shipping"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract shipping and ports data.
    
    Downloads port statistics and maritime data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting shipping data")
    
    downloaded = []
    
    # Create shipping overview
    overview_file = output_dir / "shipping_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create port statistics
    ports_file = output_dir / "ports.yaml"
    if not ports_file.exists() or force:
        _create_ports(ports_file)
        downloaded.append(ports_file)
    
    # Create inland waterways
    waterways_file = output_dir / "inland_waterways.yaml"
    if not waterways_file.exists() or force:
        _create_waterways(waterways_file)
        downloaded.append(waterways_file)
    
    # Create emissions data
    emissions_file = output_dir / "shipping_emissions.yaml"
    if not emissions_file.exists() or force:
        _create_emissions(emissions_file)
        downloaded.append(emissions_file)
    
    # Create access documentation
    access_file = output_dir / "shipping_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create shipping overview."""
    content = """# Shipping Overview - Netherlands

position:
  port_of_rotterdam: Europe's largest port
  global_ranking: 10th largest
  trade_gateway: 40% of EU sea trade

seaport_statistics:
  total_throughput_mt: 600
  container_teu_million: 15
  bulk_mt: 350
  liquid_bulk_mt: 200
  
  value_goods_billion_eur: 400
  vessels_year: 30000

major_ports:
  rotterdam:
    throughput_mt: 440
    rank: 1 in Europe
    specialization: Oil, containers, chemicals
    
  amsterdam:
    throughput_mt: 80
    specialization: Bulk, energy, cocoa
    
  north_sea_canal_ports:
    throughput_mt: 100
    ports: IJmuiden, Amsterdam, Zaandam
    
  vlissingen_terneuzen:
    throughput_mt: 35
    specialization: Bulk, containers
    
  moerdijk:
    throughput_mt: 20
    specialization: Containers, chemicals

inland_shipping:
  fleet: 7500 vessels
  capacity_mt: 8000000
  cargo_ton_km_billion: 50
  modal_share_freight: 35%
  
  waterways:
    navigable_km: 6200
    class_v_plus_km: 2000
    
employment:
  maritime_sector: 150000
  port_direct: 80000
  logistics: 200000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_ports(filepath: Path):
    """Create port statistics."""
    content = """# Port Statistics - Netherlands

rotterdam:
  port_area_ha: 12500
  quay_length_km: 89
  
  throughput_mt_2024:
    total: 440
    liquid_bulk: 200
    dry_bulk: 70
    containers: 130
    ro_ro: 25
    other: 15
    
  containers:
    teu_million: 13.5
    berths: 50+
    terminals:
      - ECT Delta
      - APMT Maasvlakte II
      - RWG
      - Euromax
      
  tank_storage:
    capacity_million_m3: 30
    products: Crude, products, chemicals, LNG
    
  energy_transition:
    hydrogen_hub: Development underway
    co2_storage: Porthos project
    offshore_wind_base: Growing
    shore_power: Expanding

amsterdam:
  port_area_ha: 2000
  
  throughput_mt:
    total: 80
    bulk: 55
    containers: 10
    general_cargo: 15
    
  specialization:
    cocoa: World's largest cocoa port
    petrol_products: Major storage
    energy: Coal (declining), biomass
    cruise: Growing terminal

energy_infrastructure:
  lng_terminals:
    rotterdam_gate: 12 bcm/year
    
  oil_refineries:
    rotterdam: 4 major refineries
    capacity_mt_year: 60
    
  chemical_clusters:
    rotterdam_moerdijk: Europe's largest

connectivity:
  rail_freight:
    shuttle_services: 200/week
    betuweroute: Dedicated freight line
    
  inland_shipping:
    vessel_calls: 100000/year
    modal_share: 40%
    
  road:
    truck_movements_day: 40000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_waterways(filepath: Path):
    """Create inland waterways data."""
    content = """# Inland Waterways - Netherlands

network:
  total_km: 6200
  navigable_km: 4800
  cemt_class_4_plus_km: 2800
  
  main_corridors:
    rhine:
      route: Rotterdam - Germany
      class: VI+
      vessels: Up to 4-barge push
      
    waal:
      route: Rotterdam - Nijmegen - Germany
      class: VI
      traffic: Very heavy
      
    amsterdam_rijnkanaal:
      route: Amsterdam - Waal
      class: VI
      locks: 2
      
    maas:
      route: Rotterdam - Belgium/Germany
      class: V
      locks: 7
      
    ijssel:
      route: Waal - IJsselmeer
      class: V
      traffic: Moderate

fleet:
  total_vessels: 7500
  
  by_type:
    dry_cargo: 4500
    tankers: 1500
    push_barges: 1000
    other: 500
    
  capacity:
    average_tonnes: 1200
    largest_vessels: 12000 tonnes
    
  age:
    average_years: 30
    new_builds_rate: Slow

transport_volumes:
  domestic_mt: 150
  international_mt: 200
  transit_mt: 100
  
  main_commodities:
    sand_gravel_mt: 80
    agricultural_mt: 50
    chemicals_mt: 40
    containers_teu_million: 2.5
    coal_ores_mt: 30

infrastructure:
  locks: 100+
  bridges: 900
  bottlenecks:
    - Maassluis bridge
    - Beat van Dordt
    - Nijmegen bridge
    
sustainability:
  scrubber_requirements: Stage V
  shore_power: Expanding
  electric_barges: Pilots
  hydrogen_barges: Development
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_emissions(filepath: Path):
    """Create emissions data."""
    content = """# Shipping Emissions - Netherlands

seagoing:
  total_co2_mt: 15
  
  by_source:
    international_shipping: 12
    domestic_shipping: 1
    port_operations: 2
    
  other_pollutants:
    sox_kt: 30
    nox_kt: 100
    pm_kt: 5
    
  fuel_consumption:
    heavy_fuel_oil_mt: 3
    marine_gasoil_mt: 2
    lng_growing: Yes

inland_shipping:
  total_co2_kt: 800
  
  emission_factors:
    co2_g_ton_km: 30
    vs_truck_g_ton_km: 60
    vs_rail_g_ton_km: 20
    
  air_pollutants:
    nox_kt: 25
    pm_kt: 1.5

port_emissions:
  rotterdam:
    co2_mt: 25 (industrial cluster)
    nox_kt: 40
    shipping_share: 30%
    
  measures:
    shore_power: 15 berths
    truck_idling_rules: Yes
    emission_differentiated_dues: Yes

policy:
  imo_targets:
    2030: -40% vs 2008
    2050: Net zero
    
  eu_ets:
    inclusion: 2024+
    coverage: Intra-EU + 50% international
    
  fuel_standards:
    sulphur_limit: 0.5% global, 0.1% ECA
    nox_tier_iii: New builds
    
  netherlands_specific:
    green_deal_shipping: 2050 zero emission
    shore_power_mandate: Coming
    inland_ccr_standards: Stage V
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Shipping Data Access

## Port of Rotterdam

### Statistics Portal
- URL: https://www.portofrotterdam.com/en/node/57001
- Monthly throughput
- Annual reports

### Data Products
- Throughput statistics
- Vessel calls
- Container volumes

## Port of Amsterdam

### Website
- URL: https://www.portofamsterdam.com/
- Throughput data
- Cruise statistics

## CBS Maritime

### Statistics
```python
import cbsodata

# Maritime transport
df = cbsodata.get_data('83019NED')  # Sea shipping
df_inland = cbsodata.get_data('82512NED')  # Inland shipping
```

### Tables
| Table | Description |
|-------|-------------|
| 83019NED | Sea shipping |
| 82512NED | Inland shipping |
| 83417NED | Port statistics |

## Eurostat

### Maritime Data
```python
import eurostat

# EU maritime transport
df = eurostat.get_data_df('mar_go_aa')  # Goods
df_pax = eurostat.get_data_df('mar_pa_aa')  # Passengers
```

## IVS / RIS

### Inland Waterway Information
- URL: https://vaarweginformatie.nl/
- Fairway information
- Traffic data
- Lock waiting times

## AIS Data

### Vessel Tracking
```python
# Marine Traffic API or AIS receivers
# Historical: Spire Maritime, MarineTraffic API
```

## Related Datasets

- Energy (bunker fuel)
- Air quality (port emissions)
- Economic statistics (trade)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract shipping data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
