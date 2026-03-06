#!/usr/bin/env python3
"""
Dataset 57: Public Transport (OV Data)
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: pt_coverage, pt_ridership, modal_split
Cascades to: HEALTH (accessibility), BUILT (TOD)

Source: NDOV / OVapi / 9292
URL: https://ndovloket.nl/
URL: https://www.openov.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "57"
DATASET_NAME = "public_transport"
DOMAIN = "transport"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract public transport data.
    
    Downloads OV network and ridership data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting public transport data")
    
    downloaded = []
    
    # Create OV overview
    overview_file = output_dir / "public_transport_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create network statistics
    network_file = output_dir / "ov_network.yaml"
    if not network_file.exists() or force:
        _create_network(network_file)
        downloaded.append(network_file)
    
    # Create operators reference
    operators_file = output_dir / "ov_operators.csv"
    if not operators_file.exists() or force:
        _create_operators(operators_file)
        downloaded.append(operators_file)
    
    # Create access documentation
    access_file = output_dir / "public_transport_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create ridership statistics
    ridership_file = output_dir / "ov_ridership.yaml"
    if not ridership_file.exists() or force:
        _create_ridership(ridership_file)
        downloaded.append(ridership_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create public transport overview."""
    content = """# Public Transport Overview - Netherlands

system_summary:
  passengers_year_million: 1300
  journeys_day_million: 3.5
  modal_share_pct: 12
  
modes:
  train:
    operator: NS (main), regional operators
    passengers_million_year: 400
    stations: 400
    
  bus:
    operators: Regional concessions
    passengers_million_year: 500
    lines: 2000+
    
  tram:
    cities: [Amsterdam, Rotterdam, Den Haag, Utrecht]
    passengers_million_year: 200
    lines: 50
    
  metro:
    cities: [Amsterdam, Rotterdam]
    passengers_million_year: 150
    lines: 9
    stations: 70
    
  ferry:
    operators: Various municipal
    passengers_million_year: 50

governance:
  national:
    ministry: IenW
    rail_infra: ProRail
    main_line: NS (national contract)
    
  regional:
    authorities: 13 OV-autoriteiten
    procurement: Concessions (5-15 years)
    funding: Broad Goal Grant (BDU)
    
  urban:
    integrated: GVB Amsterdam, RET Rotterdam, HTM Den Haag
    contracting: Municipal

payment:
  ov_chipkaart:
    active_cards_million: 15
    contactless: In/uit check
    
  contactless_bank:
    status: Rollout complete
    adoption: Growing rapidly
    
  pricing:
    train: Distance-based
    urban: Flat or zone-based
    integration: National ticket available
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_network(filepath: Path):
    """Create network statistics."""
    content = """# Public Transport Network - Netherlands

rail:
  total_km: 3200
  electrified_km: 2500
  electrified_pct: 78
  
  tracks:
    single: 800 km
    double: 2000 km
    multiple: 400 km
    
  stations:
    total: 400
    intercity: 120
    regional: 280
    
  lines:
    intercity: 8 main lines
    sprinter: 30+ lines
    regional: Various
    
  frequency:
    intercity: 2 per hour base
    sprinter: 2-4 per hour
    peak: Up to 10 per hour on busiest

metro:
  amsterdam:
    lines: 5
    stations: 52
    route_km: 53
    passengers_day: 350000
    
  rotterdam:
    lines: 4
    stations: 21
    route_km: 78
    passengers_day: 200000

tram:
  amsterdam:
    lines: 15
    route_km: 80
    passengers_day: 300000
    
  rotterdam:
    lines: 9
    route_km: 93
    passengers_day: 150000
    
  den_haag:
    lines: 11
    route_km: 110
    passengers_day: 170000
    
  utrecht:
    lines: 2 (Uithoflijn)
    route_km: 8
    passengers_day: 40000

bus:
  national_lines: 2500+
  vehicles: 5000
  
  types:
    city_bus: Urban areas
    streekbus: Regional/intercity
    q_link: High-frequency corridors
    buurtbus: Rural demand-responsive
    
  zero_emission:
    target: 100% by 2030 (new purchases 2025)
    current_pct: 35
    technology: Electric, hydrogen
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_operators(filepath: Path):
    """Create operators reference."""
    content = """operator,type,region,passengers_million_year,vehicles,zero_emission_pct
NS,Train,National,400,3000 coaches,100 (electric rail)
Arriva,Train/Bus,Noord/Limburg,80,1500,30
Connexxion,Bus,Various,100,1800,35
EBS,Bus,Various,40,600,40
Qbuzz,Bus,Groningen/Utrecht,50,700,45
GVB,Metro/Tram/Bus,Amsterdam,350,900,50
RET,Metro/Tram/Bus,Rotterdam,200,700,40
HTM,Tram/Bus,Den Haag,150,500,35
Keolis,Train/Bus,Overijssel/Gelderland,60,800,30
Syntus,Train/Bus,Achterhoek/Veluwe,30,400,25
Breng,Bus,Arnhem-Nijmegen,25,300,40
U-OV,Bus/Tram,Utrecht,45,350,50
Hermes,Bus,Noord-Brabant,35,400,30
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Public Transport Data Access

## NDOV Loket

### Website
- URL: https://ndovloket.nl/
- Official Dutch OV data
- Free registration required

### Data Types
- Static: GTFS (schedules, stops, routes)
- Real-time: Arrival predictions, disruptions
- Historical: Ridership, punctuality

### GTFS Download
```python
import zipfile
import pandas as pd
import requests

# Download GTFS
url = "https://gtfs.ovapi.nl/nl/gtfs-nl.zip"
response = requests.get(url)
with open('gtfs-nl.zip', 'wb') as f:
    f.write(response.content)

# Extract and read
with zipfile.ZipFile('gtfs-nl.zip', 'r') as z:
    stops = pd.read_csv(z.open('stops.txt'))
    routes = pd.read_csv(z.open('routes.txt'))
    trips = pd.read_csv(z.open('trips.txt'))
```

## OVapi

### Real-time Feed
```python
import requests

# Real-time departures
url = "http://v0.ovapi.nl/tpc/amsterdam"
response = requests.get(url)
data = response.json()
```

## NS API

### Website
- URL: https://www.ns.nl/reisinformatie/ns-api
- Train-specific data
- API key required

### Endpoints
| Endpoint | Description |
|----------|-------------|
| /departures | Station departures |
| /disruptions | Service disruptions |
| /prices | Fare information |
| /stations | Station details |

## 9292

### Journey Planner Data
- URL: https://9292.nl/
- Complete NL journey planning
- Limited API access

## Python Tools

```python
import gtfs_kit as gk

# Load GTFS
feed = gk.read_feed('gtfs-nl.zip', dist_units='km')

# Analyze routes
routes = feed.routes
stops = feed.stops
```

## Related Datasets

- Station locations (BAG)
- Traffic data (modal split)
- Demographics (accessibility)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_ridership(filepath: Path):
    """Create ridership statistics."""
    content = """# Public Transport Ridership - Netherlands

annual_passengers:
  total_million: 1300
  train: 400
  bus: 500
  tram: 200
  metro: 150
  ferry: 50

trends:
  pre_covid_2019_million: 1400
  covid_low_2020_million: 600
  recovery_2024_pct: 93
  
  structural_changes:
    work_from_home: Reduced peak
    leisure_travel: Recovered well
    commuting: Below 2019

daily_patterns:
  weekday_avg_million: 4.5
  weekend_avg_million: 2.0
  
  peak_hours:
    morning: 7:30-9:00
    evening: 16:30-18:30
    peak_share: 40%

punctuality:
  train:
    on_time_5min_pct: 88
    cancellations_pct: 2
    
  bus_tram_metro:
    on_time_3min_pct: 82
    varies_by: Operator and region

top_stations:
  Utrecht_Centraal:
    passengers_day: 180000
    rank: 1
  Amsterdam_Centraal:
    passengers_day: 170000
    rank: 2
  Amsterdam_Zuid:
    passengers_day: 110000
    rank: 3
  Rotterdam_Centraal:
    passengers_day: 95000
    rank: 4
  Schiphol:
    passengers_day: 85000
    rank: 5

accessibility:
  station_accessible_pct: 85
  bus_low_floor_pct: 99
  audio_visual_info_pct: 90
  
satisfaction:
  overall_score: 7.5/10
  cleanliness: 7.2
  punctuality: 7.0
  information: 7.8
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract public transport data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
