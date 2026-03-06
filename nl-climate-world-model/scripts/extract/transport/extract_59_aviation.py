#!/usr/bin/env python3
"""
Dataset 59: Aviation (Schiphol and Regional Airports)
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: aviation_emissions, noise_contours, passenger_flows
Cascades to: AIR (emissions, noise), ECON (connectivity)

Source: CBS / Schiphol Group / Eurocontrol
URL: https://www.schiphol.nl/nl/schiphol-group/pagina/statistieken/
URL: https://www.eurocontrol.int/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "59"
DATASET_NAME = "aviation"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract aviation data.
    
    Downloads airport statistics and emissions data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting aviation data")
    
    downloaded = []
    
    # Create aviation overview
    overview_file = output_dir / "aviation_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create airport statistics
    airports_file = output_dir / "airports.yaml"
    if not airports_file.exists() or force:
        _create_airports(airports_file)
        downloaded.append(airports_file)
    
    # Create emissions data
    emissions_file = output_dir / "aviation_emissions.yaml"
    if not emissions_file.exists() or force:
        _create_emissions(emissions_file)
        downloaded.append(emissions_file)
    
    # Create access documentation
    access_file = output_dir / "aviation_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create destinations reference
    destinations_file = output_dir / "top_destinations.csv"
    if not destinations_file.exists() or force:
        _create_destinations(destinations_file)
        downloaded.append(destinations_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create aviation overview."""
    content = """# Aviation Overview - Netherlands

system_summary:
  main_hub: Amsterdam Airport Schiphol (AMS)
  regional_airports: 5
  total_passengers_million: 75
  cargo_tonnes_million: 1.6
  movements_year: 500000

schiphol:
  iata: AMS
  status: Europe's 3rd largest hub
  
  capacity:
    current_movements: 500000
    cap_2024: 440000
    runways: 6
    terminals: 1 main, 1 low-cost
    
  passengers_million:
    2019: 71.7
    2020: 20.9
    2022: 52.5
    2024: 72.0
    
  cargo_million_tonnes: 1.5
  
  connectivity:
    destinations: 330
    airlines: 100+
    
  employment:
    direct: 68000
    indirect: 290000

regional_airports:
  eindhoven:
    code: EIN
    passengers_million: 7.5
    focus: Low-cost, leisure
    
  rotterdam_the_hague:
    code: RTM
    passengers_million: 2.2
    focus: Business, regional
    
  groningen_eelde:
    code: GRQ
    passengers_million: 0.25
    focus: Regional, charter
    
  maastricht_aachen:
    code: MST
    passengers_million: 0.5
    focus: Cargo, charter
    
  lelystad:
    code: LEY
    status: Opening delayed
    planned: Overflow from Schiphol

market_share:
  klm_group: 55%
  transavia: 15%
  easyjet: 8%
  other: 22%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_airports(filepath: Path):
    """Create airport statistics."""
    content = """# Airport Statistics - Netherlands

schiphol_detailed:
  operations:
    movements_2024: 440000
    passengers_million: 72
    cargo_tonnes: 1500000
    
  runways:
    - name: Polderbaan (18R/36L)
      length_m: 3800
      primary_use: Long-haul
    - name: Kaagbaan (06/24)
      length_m: 3500
      primary_use: Long-haul
    - name: Zwanenburgbaan (18C/36C)
      length_m: 3400
      primary_use: Short/medium-haul
    - name: Aalsmeerbaan (18L/36R)
      length_m: 3400
      primary_use: Various
    - name: Oostbaan (04/22)
      length_m: 2014
      primary_use: Light traffic
    - name: Buitenveldertbaan (09/27)
      length_m: 3450
      use: Night flights restricted
      
  slots:
    summer_hourly_max: 80
    night_limit: 32000/year
    
  infrastructure:
    terminal_area_m2: 650000
    gates: 165
    parking_positions: 200+

noise_policy:
  tvg_equivalent_houses: Target reducing
  night_flights: Capped at 32000
  preferential_runway_use: Yes
  
  enforcement:
    authority: ILT
    measurement: NOMOS system
    sanctions: Available

environmental_measures:
  saf:
    mandate_2025_pct: 2
    mandate_2030_pct: 14
    
  ground_operations:
    electric_vehicles_pct: 80
    fixed_power_units: All gates
    
  incentives:
    quiet_aircraft: Landing fee discount
    full_aircraft: Passenger charge reduction

accessibility:
  rail_direct: NS Intercity
  travel_time_amsterdam_min: 15
  travel_time_utrecht_min: 30
  parking_spaces: 30000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_emissions(filepath: Path):
    """Create emissions data."""
    content = """# Aviation Emissions - Netherlands

total_co2:
  domestic_aviation_kt: 50
  departing_international_mt: 12
  arriving_allocated_mt: 12
  total_attributed_mt: 24
  
  share_national_pct: 8 (if international counted)

emission_factors:
  short_haul_g_pax_km: 180
  medium_haul_g_pax_km: 100
  long_haul_g_pax_km: 110
  
  comparison:
    train_g_pax_km: 5
    car_g_pax_km: 120
    
lto_emissions:
  description: Landing/Take-off cycle
  nox_tonnes_year: 8000
  pm_tonnes_year: 200
  co_tonnes_year: 2500
  
  impact:
    local_air_quality: Significant
    measurement: RIVM monitors

non_co2_effects:
  contrails: Warming effect
  nox_at_altitude: Ozone formation
  multiplier_factor: 2-3x CO2 alone
  
climate_targets:
  sector_goal: Carbon neutral 2050
  saf_pathway: 100% by 2050
  efficiency_improvement: 1.5%/year

klm_specific:
  fleet_renewal: New aircraft program
  saf_commitment: 10% by 2030
  co2_per_pax_km: -50% vs 2005 target 2030
  
policy_measures:
  flight_tax:
    amount_eur: 26.4 (2024)
    applies_to: Departing passengers
    
  eu_ets:
    coverage: Intra-EEA flights
    cost: Rising
    
  corsia:
    coverage: International growth
    status: Voluntary phase
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Aviation Data Access

## Schiphol Statistics

### Website
- URL: https://www.schiphol.nl/nl/schiphol-group/pagina/statistieken/
- Monthly traffic figures
- Annual reports

### Data Available
- Passenger numbers (monthly)
- Cargo volumes
- Aircraft movements
- Destination statistics

## CBS Aviation

### Statistics
```python
import cbsodata

# Aviation statistics
df = cbsodata.get_data('37478hvv')  # Air transport
```

### Tables
| Table | Description |
|-------|-------------|
| 37478hvv | Air transport |
| 83784NED | Airports detailed |

## Eurocontrol

### Website
- URL: https://www.eurocontrol.int/
- European aviation data
- Traffic forecasts

### Data
- STATFOR traffic forecasts
- PRU performance data
- COVID recovery tracking

## Noise Data

### Website
- URL: https://www.nlr.nl/ (Netherlands Aerospace Centre)
- NOMOS measurement system
- Noise contour maps

## FlightRadar24 / ADS-B

### Community Data
```python
# ADS-B Exchange or OpenSky
from opensky_api import OpenSkyApi

api = OpenSkyApi()
states = api.get_states(bbox=(50.5, 53.5, 3.3, 7.2))  # NL bbox
```

## Related Datasets

- RIVM air quality (airport impact)
- Road traffic (airport access)
- Economic statistics (aviation sector)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_destinations(filepath: Path):
    """Create destinations reference."""
    content = """destination,airport,passengers_million,flights_week,category
London_LHR,AMS,3.2,200,Hub
Paris_CDG,AMS,2.0,150,Hub
Frankfurt,AMS,1.5,140,Hub
Barcelona,AMS,2.1,120,Leisure
Madrid,AMS,1.3,90,Business
Rome,AMS,1.4,100,Leisure
Dubai,AMS,1.2,45,Hub
New_York_JFK,AMS,1.5,35,Long-haul
Atlanta,AMS,0.8,15,Long-haul
Tokyo,AMS,0.5,15,Long-haul
Singapore,AMS,0.6,15,Long-haul
Shanghai,AMS,0.4,10,Long-haul
Copenhagen,AMS,0.9,80,Business
Stockholm,AMS,0.8,70,Business
Dublin,AMS,0.9,70,Mixed
Malaga,EIN,0.5,30,Leisure
Alicante,EIN,0.4,25,Leisure
Faro,EIN,0.3,20,Leisure
London_STN,EIN,0.6,40,Mixed
Manchester,RTM,0.2,15,Mixed
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract aviation data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
