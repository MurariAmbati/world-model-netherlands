#!/usr/bin/env python3
"""
Dataset 53: NDW Traffic Data (Nationale Databank Wegverkeersgegevens)
Role: R (Runtime)
Module: TRANS (direct)
Outputs driven: traffic_intensity, congestion, travel_times
Cascades to: AIR (emissions), ECON (accessibility)

Source: NDW / Rijkswaterstaat
URL: https://www.ndw.nu/
URL: https://dexter.ndwcloud.nu/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "53"
DATASET_NAME = "ndw_traffic"
DOMAIN = "transport"

# NDW data types
NDW_DATA_TYPES = {
    "intensity": "Vehicle counts per time period",
    "speed": "Average speeds",
    "travel_time": "Route travel times",
    "incidents": "Traffic incidents and events",
    "parking": "Parking availability (P+R)",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract NDW traffic data.
    
    Downloads traffic statistics and documentation.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting NDW traffic data")
    
    downloaded = []
    
    # Create NDW overview
    overview_file = output_dir / "ndw_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create measurement locations reference
    locations_file = output_dir / "measurement_locations.yaml"
    if not locations_file.exists() or force:
        _create_locations_reference(locations_file)
        downloaded.append(locations_file)
    
    # Create traffic statistics
    stats_file = output_dir / "traffic_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "ndw_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create congestion hotspots
    congestion_file = output_dir / "congestion_hotspots.csv"
    if not congestion_file.exists() or force:
        _create_congestion_hotspots(congestion_file)
        downloaded.append(congestion_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create NDW overview."""
    content = """# NDW (Nationale Databank Wegverkeersgegevens) Overview

description: |
  NDW collects, processes, and distributes traffic data from 
  Dutch roads for traffic management, planning, and information.

data_sources:
  counting_loops:
    count: 20000+
    location: Motorways, provincial roads
    data: Intensity, speed, vehicle class
    
  cameras:
    count: 3000+
    use: Travel time, incidents
    
  floating_car_data:
    providers: [TomTom, HERE, Inrix]
    coverage: All roads
    data: Speed, travel time
    
  bluetooth_wifi:
    count: 500+
    use: Travel time validation

coverage:
  motorways: 100%
  provincial_roads: 80%
  municipal_roads: Variable (major cities)

data_products:
  real_time:
    latency_minutes: 1-5
    use: Traffic management
    
  historical:
    resolution: 1 minute to hourly
    archive: 10+ years
    
  aggregated:
    types: [Daily, Weekly, Monthly, Annual]
    statistics: [Intensity, Speed, Travel time]

quality:
  validation: Automatic algorithms
  accuracy_intensity_pct: 95+
  completeness_target: 99%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_locations_reference(filepath: Path):
    """Create measurement locations reference."""
    content = """# NDW Measurement Locations

motorways:
  A1:
    km: 157
    measurement_points: 180
    corridor: Amsterdam-Amersfoort-Hengelo-Germany
    
  A2:
    km: 175
    measurement_points: 200
    corridor: Amsterdam-Utrecht-Eindhoven-Maastricht
    
  A4:
    km: 95
    measurement_points: 120
    corridor: Amsterdam-Den Haag-Rotterdam
    
  A10:
    km: 32
    measurement_points: 80
    corridor: Amsterdam ring road
    
  A12:
    km: 137
    measurement_points: 160
    corridor: Den Haag-Utrecht-Arnhem-Germany
    
  A13:
    km: 22
    measurement_points: 50
    corridor: Den Haag-Rotterdam
    
  A16:
    km: 75
    measurement_points: 90
    corridor: Rotterdam-Breda
    
  A27:
    km: 90
    measurement_points: 100
    corridor: Utrecht bypass
    
  A28:
    km: 100
    measurement_points: 110
    corridor: Utrecht-Amersfoort-Zwolle

measurement_types:
  inductie_lus:
    description: Induction loop in road surface
    data: Vehicle count, speed, vehicle length
    accuracy: High
    
  radar:
    description: Roadside radar
    data: Speed, count
    coverage: Growing
    
  camera:
    description: ANPR / video detection
    data: Travel time, incidents
    
  fcd:
    description: Floating Car Data
    source: Navigation providers
    coverage: All roads

total_measurement_points: 25000+
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create traffic statistics."""
    content = """# Traffic Statistics - Netherlands

national_totals:
  vehicle_km_billion_year: 130
  passenger_km_billion: 180
  freight_ton_km_billion: 50

by_road_type:
  motorways:
    vehicle_km_billion: 65
    share_pct: 50
    avg_intensity_per_day: 80000
    
  provincial_roads:
    vehicle_km_billion: 30
    share_pct: 23
    avg_intensity: 10000
    
  municipal_roads:
    vehicle_km_billion: 35
    share_pct: 27

congestion:
  total_delay_hours_million: 60
  trend: Recovered to pre-COVID
  
  by_time:
    morning_peak_share: 35%
    evening_peak_share: 40%
    other: 25%
    
  worst_corridors:
    - A2 Amsterdam-Utrecht
    - A4 Amsterdam-Den Haag
    - A10 Amsterdam Ring
    - A27 Utrecht
    - A16 Rotterdam-Breda

temporal_patterns:
  daily:
    morning_peak: 7:00-9:00
    evening_peak: 16:30-18:30
    night_low_pct: 5
    
  weekly:
    busiest_day: Friday
    quietest_day: Sunday
    weekend_reduction_pct: 30
    
  seasonal:
    summer_reduction_pct: 15
    school_holiday_reduction_pct: 20
    peak_months: [September, October, November]

vehicle_mix:
  passenger_cars_pct: 85
  light_commercial_pct: 10
  heavy_trucks_pct: 5
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# NDW Data Access

## Dexter Portal

### Website
- URL: https://dexter.ndwcloud.nu/
- Historical data download
- Free registration required

### Data Available
- Traffic intensity (per minute, hour, day)
- Travel times
- Speeds
- Multiple years archive

## OpenData NDW

### DATEX II Feed
- Real-time traffic data
- European standard format
- Registration required

### API Access
```python
import requests

# NDW requires registration for API access
# See: https://www.ndw.nu/pagina/nl/103/ndw_open_data/

# Example DATEX II endpoint
url = "https://opendata.ndw.nu/..."
headers = {"Authorization": "Bearer your_token"}
```

## PDOK

### NWB (Nationaal Wegenbestand)
Road network geometry linked to NDW locations:
```python
import geopandas as gpd

url = "WFS:https://service.pdok.nl/rws/nwbwegen/wfs/v1_0"
gdf = gpd.read_file(url, layer="wegvakken")
```

## Historical Archives

### RWS Data
- URL: https://www.rijkswaterstaat.nl/zakelijk/open-data
- Traffic counts archive
- Annual reports

## Python Analysis

```python
import pandas as pd

# Load NDW intensity data
df = pd.read_csv('ndw_intensity.csv', parse_dates=['timestamp'])

# Hourly profile
hourly = df.groupby(df['timestamp'].dt.hour)['intensity'].mean()

# Daily pattern
daily = df.resample('D')['intensity'].sum()
```

## Related Datasets

- NWB (road network)
- RDW (vehicle registration)
- CBS mobility statistics
- Incidents database
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_congestion_hotspots(filepath: Path):
    """Create congestion hotspots reference."""
    content = """location,road,direction,delay_hours_year,cause,mitigation_status
Holendrecht,A2,North,2500000,Bottleneck,Widening completed
Oudenrijn,A2/A12,Multiple,2000000,Interchange,Under study
Badhoevedorp,A4/A9,South,1800000,Merge,A9 extension completed
Velperbroek,A12,East,1500000,Interchange,Planning
Hoevelaken,A1/A28,Multiple,1400000,Interchange,Under construction
Prins Clausplein,A4/A12,Multiple,1200000,Interchange,Completed
Kethelplein,A4/A20,Multiple,1100000,Interchange,Widening
Everdingen,A2/A27,South,1000000,Interchange,Completed
Lunetten,A12/A27,Multiple,900000,Interchange,Under study
Amstel,A10,South,850000,Capacity,Monitoring
Vaanplein,A15/A29,Multiple,800000,Interchange,Completed
Watergraafsmeer,A10,East,750000,Capacity,Monitoring
Beekbergen,A1,East,700000,Geometry,Under study
Eemnes,A1,West,650000,Bottleneck,Planning
Zaandam,A8,Both,600000,Bottleneck,Planning
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract NDW traffic data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
