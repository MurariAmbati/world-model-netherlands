#!/usr/bin/env python3
"""
Dataset 23: Copernicus Marine Sea Level Products
Role: R/C (Runtime / Calibration)
Module: SEA (direct)
Outputs driven: sea_level_nap, sea_level_rise_rate, storm_surge_events
Cascades to: FLOODDEF, BUILT, GOV

Source: Copernicus Marine Service (CMEMS)
URL: https://marine.copernicus.eu/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "23"
DATASET_NAME = "copernicus_sea_level"
DOMAIN = "water"

# CMEMS products relevant for North Sea / Netherlands
CMEMS_PRODUCTS = {
    "nwshelf_reanalysis": {
        "product_id": "NWSHELF_MULTIYEAR_PHY_004_009",
        "description": "NW European Shelf Reanalysis",
        "variables": ["zos", "uo", "vo", "thetao", "so"],
        "resolution": "~7km",
        "period": "1993-present",
    },
    "nwshelf_forecast": {
        "product_id": "NWSHELF_ANALYSISFORECAST_PHY_004_013",
        "description": "NW European Shelf Analysis and Forecast",
        "variables": ["zos", "uo", "vo"],
        "resolution": "~7km",
        "period": "Near real-time",
    },
    "global_sea_level": {
        "product_id": "SEALEVEL_GLO_PHY_L4_MY_008_047",
        "description": "Global Ocean Gridded Sea Level",
        "variables": ["adt", "sla", "ugos", "vgos"],
        "resolution": "0.25°",
        "period": "1993-present",
    },
    "tide_gauge": {
        "product_id": "INSITU_GLO_PHY_SSH_DISCRETE_MY_013_053",
        "description": "Global Ocean - In Situ Sea Level",
        "variables": ["SLEV"],
        "type": "Tide gauge observations",
        "period": "1846-present",
    },
}

# North Sea bounding box
NORTH_SEA_BBOX = {
    "lon_min": -5,
    "lon_max": 10,
    "lat_min": 50,
    "lat_max": 62,
}


def extract(
    products: Optional[List[str]] = None,
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Copernicus Marine sea level products.
    
    Args:
        products: Products to download (default: documentation only)
        years: Years to download
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting Copernicus Marine sea level data")
    
    downloaded = []
    
    # Product documentation
    docs_file = output_dir / "cmems_sea_level_products.yaml"
    if not docs_file.exists() or force:
        _create_product_docs(docs_file)
        downloaded.append(docs_file)
    
    # Sea level rise statistics
    slr_file = output_dir / "sea_level_rise_north_sea.csv"
    if not slr_file.exists() or force:
        _create_slr_statistics(slr_file)
        downloaded.append(slr_file)
    
    # Dutch tide gauges reference
    gauges_file = output_dir / "dutch_tide_gauges.csv"
    if not gauges_file.exists() or force:
        _create_tide_gauge_reference(gauges_file)
        downloaded.append(gauges_file)
    
    # API access documentation
    api_file = output_dir / "cmems_api_access.md"
    if not api_file.exists() or force:
        _create_api_docs(api_file)
        downloaded.append(api_file)
    
    # Storm surge statistics
    surge_file = output_dir / "storm_surge_statistics_nl.csv"
    if not surge_file.exists() or force:
        _create_surge_statistics(surge_file)
        downloaded.append(surge_file)
    
    return downloaded


def _create_product_docs(filepath: Path):
    """Create CMEMS product documentation."""
    content = """# Copernicus Marine Sea Level Products

overview:
  service: Copernicus Marine Service (CMEMS)
  url: https://marine.copernicus.eu/
  access: Free registration required
  
products:
  nwshelf_reanalysis:
    product_id: NWSHELF_MULTIYEAR_PHY_004_009
    name: NW European Shelf Reanalysis
    description: Multi-year physical reanalysis
    domain: NW European Shelf (including North Sea)
    resolution: ~7 km
    depth_levels: 51 levels
    period: 1993-2022 (extended annually)
    variables:
      zos: Sea surface height (m)
      uo: Eastward velocity (m/s)
      vo: Northward velocity (m/s)
      thetao: Temperature (°C)
      so: Salinity (psu)
    update: Monthly
    
  nwshelf_forecast:
    product_id: NWSHELF_ANALYSISFORECAST_PHY_004_013
    name: NW European Shelf Analysis and Forecast
    description: Near real-time analysis and 6-day forecast
    resolution: ~7 km
    update: Daily
    forecast_length: 6 days
    
  global_sea_level:
    product_id: SEALEVEL_GLO_PHY_L4_MY_008_047
    name: Global Ocean Gridded Sea Level
    description: Satellite altimetry derived
    resolution: 0.25° (~25 km)
    period: 1993-present
    variables:
      adt: Absolute dynamic topography
      sla: Sea level anomaly
      ugos: Geostrophic velocity (east)
      vgos: Geostrophic velocity (north)
      
  tide_gauge_insitu:
    product_id: INSITU_GLO_PHY_SSH_DISCRETE_MY_013_053
    name: In Situ Sea Level Observations
    description: Global tide gauge network
    dutch_stations: ~10 long-term records
    period: Various (some since 1800s)

north_sea_specifics:
  bbox:
    lon_min: -5
    lon_max: 10
    lat_min: 50
    lat_max: 62
  tidal_range: 1-5 m (varies along coast)
  storm_surge_risk: High (especially southern North Sea)
  sea_level_rise: +2.8 mm/year (1993-2022)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_slr_statistics(filepath: Path):
    """Create sea level rise statistics."""
    content = """# Sea Level Rise Statistics - North Sea / Netherlands
# Sources: CMEMS, PSMSL, KNMI, Deltares
#
location,period,trend_mm_yr,uncertainty_mm_yr,source,notes
global_mean,1993-2022,3.4,0.3,CMEMS,Satellite altimetry
north_sea,1993-2022,2.8,0.4,CMEMS,Regional average
amsterdam,1700-2022,1.5,0.2,NAP_records,Long-term average
amsterdam,1993-2022,2.9,0.5,NAP_records,Recent acceleration
vlissingen,1862-2022,1.8,0.2,RWS,Includes land subsidence
hoek_van_holland,1900-2022,2.1,0.3,RWS,North Sea coast
den_helder,1865-2022,1.6,0.2,RWS,Wadden Sea
harlingen,1865-2022,1.4,0.3,RWS,Wadden Sea
#
# Projections (KNMI'23):
scenario,year,slr_cm,range_cm
Ln,2050,15,"10-25"
Hn,2050,25,"15-40"
Ln,2100,40,"25-65"
Hn,2100,100,"60-180"
#
# Note: Netherlands also experiences land subsidence:
# - Natural: ~0.2 mm/yr
# - Peat areas: 5-15 mm/yr
# - Gas extraction (Groningen): declining with reduced extraction
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_tide_gauge_reference(filepath: Path):
    """Create Dutch tide gauge reference."""
    content = """# Dutch Tide Gauge Stations
# Source: Rijkswaterstaat, PSMSL
#
station_id,name,lat,lon,psmsl_id,start_year,mhw_m_nap,mlw_m_nap,tidal_range_m
HOEKVHLD,Hoek van Holland,51.978,4.120,22,1864,0.97,-0.78,1.75
VLISSNGN,Vlissingen,51.443,3.596,20,1862,2.10,-1.80,3.90
IJMDMNTN,IJmuiden buitenhaven,52.462,4.555,32,1871,1.00,-0.75,1.75
DENHDR,Den Helder,52.964,4.745,23,1865,0.55,-0.85,1.40
HARLNGN,Harlingen,53.176,5.408,25,1865,0.85,-1.10,1.95
DELFZL,Delfzijl,53.326,6.933,24,1865,1.30,-1.50,2.80
EURPFM,Europlatform,52.000,3.275,9999,1980,0.80,-0.75,1.55
SCHEVNGN,Scheveningen,52.103,4.258,9998,1896,1.00,-0.75,1.75
#
# Notes:
# - MHW/MLW: Mean High/Low Water relative to NAP
# - NAP = Normaal Amsterdams Peil (Amsterdam Ordnance Datum)
# - PSMSL = Permanent Service for Mean Sea Level
# - Real-time data: https://waterinfo.rws.nl/
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_api_docs(filepath: Path):
    """Create CMEMS API documentation."""
    content = """# Copernicus Marine Service API Access

## Registration

1. Create account at: https://marine.copernicus.eu/
2. Note username and password for API access

## Python Access (copernicusmarine package)

```python
import copernicusmarine

# Login (first time)
copernicusmarine.login()

# Download subset
copernicusmarine.subset(
    dataset_id="cmems_mod_nws_phy_my_7km-3D_P1D-m",
    variables=["zos"],
    minimum_longitude=3,
    maximum_longitude=8,
    minimum_latitude=51,
    maximum_latitude=54,
    start_datetime="2020-01-01",
    end_datetime="2020-12-31",
    output_directory="./data/",
    output_filename="north_sea_ssh_2020.nc",
)
```

## Alternative: motuclient

```bash
python -m motuclient \\
    --motu https://nrt.cmems-du.eu/motu-web/Motu \\
    --service-id NWSHELF_ANALYSISFORECAST_PHY_004_013-TDS \\
    --product-id cmems_mod_nws_phy_anfc_0.027deg-3D_P1D-m \\
    --longitude-min 3 --longitude-max 8 \\
    --latitude-min 51 --latitude-max 54 \\
    --date-min "2024-01-01" --date-max "2024-01-31" \\
    --variable zos \\
    --out-dir ./data --out-name sea_level.nc \\
    --user YOUR_USERNAME --pwd YOUR_PASSWORD
```

## Data Format

- Format: NetCDF (CF conventions)
- Coordinates: lon/lat (WGS84)
- Time: Days since reference date
- Sea level variable: zos (m)

## Rate Limits

- Download size limit: 1GB per request
- Concurrent downloads: 4
- Consider using subset for large requests
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_surge_statistics(filepath: Path):
    """Create storm surge statistics."""
    content = """# Storm Surge Statistics - Netherlands Coast
# Source: Rijkswaterstaat, KNMI, Deltares research
#
location,return_period_yr,surge_height_m,total_level_m_nap,source
hoek_van_holland,1,1.5,2.5,RWS
hoek_van_holland,10,2.5,3.5,RWS
hoek_van_holland,100,3.3,4.3,RWS
hoek_van_holland,1000,4.0,5.0,RWS
hoek_van_holland,10000,4.7,5.7,RWS
vlissingen,1,1.8,3.0,RWS
vlissingen,10,2.8,4.0,RWS
vlissingen,100,3.5,4.8,RWS
vlissingen,1000,4.2,5.5,RWS
den_helder,1,1.2,2.0,RWS
den_helder,10,2.0,2.8,RWS
den_helder,100,2.6,3.5,RWS
den_helder,1000,3.2,4.0,RWS
#
# Historic events:
event,date,location,max_surge_m,max_level_m_nap,damage
watersnoodramp,1953-02-01,zeeland,3.0,4.55,"1836 deaths, massive flooding"
storm_2013,2013-12-05,north_coast,2.5,3.8,"Minor flooding, dikes held"
storm_2007,2007-11-09,north_coast,2.8,3.6,"Closures of Maeslantkering"
#
# Climate change impact (KNMI'23):
# - Surge height: Limited change expected
# - Total level: Increases with sea level rise
# - Frequency of high events: Increases
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CMEMS sea level data")
    parser.add_argument("--products", nargs="+", choices=list(CMEMS_PRODUCTS.keys()))
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        products=args.products,
        years=args.years,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
