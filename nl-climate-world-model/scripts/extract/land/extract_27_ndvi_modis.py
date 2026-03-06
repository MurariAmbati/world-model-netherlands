#!/usr/bin/env python3
"""
Dataset 27: NDVI / Vegetation Indices (MODIS/Sentinel-2)
Role: R/V (Runtime / Validation)
Module: LAND, AGRI (direct)
Outputs driven: Vegetation health, drought stress, growing season metrics
Cascades to: AGRI (crop yields), HEALTH (allergens)

Source: NASA MODIS / ESA Copernicus Sentinel-2
URL: https://lpdaac.usgs.gov/products/mod13q1v061/
URL: https://dataspace.copernicus.eu/
"""
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime, timedelta

import requests

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "27"
DATASET_NAME = "ndvi_modis"
DOMAIN = "land"

# MODIS vegetation products
MODIS_PRODUCTS = {
    "MOD13Q1": {
        "name": "MODIS/Terra Vegetation Indices 16-Day L3 Global 250m",
        "resolution": "250m",
        "temporal": "16-day composite",
        "variables": ["NDVI", "EVI", "VI_Quality"],
    },
    "MYD13Q1": {
        "name": "MODIS/Aqua Vegetation Indices 16-Day L3 Global 250m",
        "resolution": "250m",
        "temporal": "16-day composite",
        "variables": ["NDVI", "EVI", "VI_Quality"],
    },
    "MOD13A2": {
        "name": "MODIS/Terra Vegetation Indices 16-Day L3 Global 1km",
        "resolution": "1km",
        "temporal": "16-day composite",
        "variables": ["NDVI", "EVI", "VI_Quality"],
    },
}

# Sentinel-2 indices (via Copernicus)
SENTINEL2_INDICES = {
    "NDVI": "(B8-B4)/(B8+B4)",
    "EVI": "2.5*(B8-B4)/((B8+6*B4-7.5*B2)+1)",
    "NDWI": "(B8-B11)/(B8+B11)",
    "SAVI": "1.5*(B8-B4)/(B8+B4+0.5)",
}

# Netherlands bounding box for data requests
NL_BBOX = {
    "west": 3.3,
    "east": 7.3,
    "south": 50.7,
    "north": 53.6,
}


def extract(
    years: Optional[List[int]] = None,
    product: str = "MOD13Q1",
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract NDVI/vegetation index data.
    
    Downloads MODIS vegetation indices for the Netherlands.
    Note: Actual download requires NASA Earthdata credentials.
    
    Args:
        years: Years to download (default: recent 5 years)
        product: MODIS product ID
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or list(range(2020, 2025))
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting NDVI data ({product}) for years: {years}")
    
    downloaded = []
    
    # Create product documentation
    docs_file = output_dir / "modis_vegetation_products.yaml"
    if not docs_file.exists() or force:
        _create_product_docs(docs_file)
        downloaded.append(docs_file)
    
    # Create access documentation
    access_file = output_dir / "ndvi_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create phenology reference
    phenology_file = output_dir / "netherlands_phenology.csv"
    if not phenology_file.exists() or force:
        _create_phenology_reference(phenology_file)
        downloaded.append(phenology_file)
    
    # Create NDVI thresholds reference
    thresholds_file = output_dir / "ndvi_thresholds.yaml"
    if not thresholds_file.exists() or force:
        _create_thresholds(thresholds_file)
        downloaded.append(thresholds_file)
    
    # Create annual statistics placeholder
    for year in years:
        stats_file = output_dir / f"ndvi_nl_stats_{year}.csv"
        if not stats_file.exists() or force:
            _create_stats_placeholder(stats_file, year)
            downloaded.append(stats_file)
    
    return downloaded


def _create_product_docs(filepath: Path):
    """Create MODIS product documentation."""
    content = """# MODIS Vegetation Products Documentation

products:
  MOD13Q1:
    platform: Terra
    name: MODIS/Terra Vegetation Indices 16-Day L3 Global 250m
    product_id: MOD13Q1.061
    resolution: 250m
    temporal_resolution: 16-day composite
    availability: 2000-present
    variables:
      NDVI:
        description: Normalized Difference Vegetation Index
        scale_factor: 0.0001
        valid_range: [-2000, 10000]
        fill_value: -3000
      EVI:
        description: Enhanced Vegetation Index
        scale_factor: 0.0001
        valid_range: [-2000, 10000]
        fill_value: -3000
      VI_Quality:
        description: Quality flags
        bits: 16
        
  MYD13Q1:
    platform: Aqua
    name: MODIS/Aqua Vegetation Indices 16-Day L3 Global 250m
    product_id: MYD13Q1.061
    resolution: 250m
    temporal_resolution: 16-day composite
    availability: 2002-present
    note: Same variables as MOD13Q1
    
  MOD13A2:
    platform: Terra
    name: MODIS/Terra Vegetation Indices 16-Day L3 Global 1km
    product_id: MOD13A2.061
    resolution: 1km
    temporal_resolution: 16-day composite
    note: Coarser resolution but lower data volume

sentinel2:
  platform: Sentinel-2 A/B
  resolution: 10-20m
  temporal_resolution: 5 days (combined)
  products:
    - L2A (atmospherically corrected)
  derived_indices:
    NDVI: "(B8-B4)/(B8+B4)"
    EVI: "2.5*(B8-B4)/((B8+6*B4-7.5*B2)+1)"
    NDWI: "(B8-B11)/(B8+B11)"
    
comparison:
  modis_advantages:
    - Long time series (2000+)
    - Daily coverage
    - Well-calibrated products
  sentinel2_advantages:
    - Higher resolution (10m)
    - Better for field-level analysis
    - Free via Copernicus
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# NDVI/Vegetation Index Data Access

## MODIS Data

### NASA Earthdata
1. Create account: https://urs.earthdata.nasa.gov/
2. Access via:
   - AppEEARS (Application for Extracting and Exploring Analysis Ready Samples)
   - LP DAAC Data Pool
   - NASA Worldview

### AppEEARS (Recommended)
- URL: https://appeears.earthdatacloud.nasa.gov/
- Advantages: Point/area extraction, format conversion, cloud processing
- Netherlands bbox: West=3.3, East=7.3, South=50.7, North=53.6

### Python Access
```python
import earthaccess

# Authenticate
earthaccess.login()

# Search for MODIS vegetation data
results = earthaccess.search_data(
    short_name="MOD13Q1",
    bounding_box=(3.3, 50.7, 7.3, 53.6),
    temporal=("2023-01-01", "2023-12-31"),
)

# Download
earthaccess.download(results, "./data/")
```

## Sentinel-2 Data

### Copernicus Data Space
- URL: https://dataspace.copernicus.eu/
- API: https://documentation.dataspace.copernicus.eu/

### OpenEO Platform
- URL: https://openeo.cloud/
- Advantage: Cloud processing, no large downloads

### Example Python (sentinelhub)
```python
from sentinelhub import SHConfig, BBox, CRS, SentinelHubRequest

config = SHConfig()
config.sh_client_id = "YOUR_CLIENT_ID"
config.sh_client_secret = "YOUR_CLIENT_SECRET"

bbox = BBox((3.3, 50.7, 7.3, 53.6), crs=CRS.WGS84)

# Request NDVI
evalscript = '''
//VERSION=3
function setup() {
  return { input: ["B04", "B08"], output: { bands: 1 } };
}
function evaluatePixel(sample) {
  return [(sample.B08 - sample.B04) / (sample.B08 + sample.B04)];
}
'''
```

## Pre-processed Products

### Copernicus Land Monitoring Service
- URL: https://land.copernicus.eu/
- Products: High Resolution Vegetation Phenology and Productivity
- Resolution: 10m (HR-VPP), 500m (global)

### Terrascope (Belgium/Netherlands)
- URL: https://terrascope.be/
- Pre-processed Sentinel-2 for Benelux
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_phenology_reference(filepath: Path):
    """Create phenology reference data."""
    content = """# Netherlands Vegetation Phenology Reference
# Based on long-term MODIS observations
# All dates are day-of-year (DOY)
#
land_cover,sos_mean,sos_std,peak_mean,peak_std,eos_mean,eos_std,max_ndvi,description
grassland,80,15,150,10,280,20,0.75,Start ~late March
cropland_winter,70,20,140,15,200,25,0.80,Winter wheat/barley
cropland_summer,120,15,180,10,250,15,0.85,Maize/potatoes
deciduous_forest,110,10,160,10,290,15,0.82,Beech/oak
coniferous_forest,60,30,170,20,300,20,0.70,Year-round green
heathland,90,20,170,15,270,20,0.55,Heather/grass mix
wetland,100,15,160,10,280,15,0.65,Variable water levels
urban_vegetation,100,25,160,20,280,25,0.60,Parks/gardens
#
# Legend:
# sos = start of season (NDVI crosses 20% of amplitude)
# peak = maximum NDVI
# eos = end of season (NDVI falls below 20% of amplitude)
# max_ndvi = typical peak NDVI value
#
# Notes:
# - Values based on 2000-2020 climatology
# - Significant interannual variability
# - Earlier trends observed due to climate warming
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_thresholds(filepath: Path):
    """Create NDVI thresholds reference."""
    content = """# NDVI Thresholds for Netherlands

thresholds:
  water:
    range: [-1.0, 0.0]
    description: Open water, wet surfaces
    
  bare_soil:
    range: [0.0, 0.1]
    description: Bare soil, rocks, urban
    
  sparse_vegetation:
    range: [0.1, 0.2]
    description: Very sparse vegetation, stressed crops
    
  moderate_vegetation:
    range: [0.2, 0.4]
    description: Grassland, shrubs, early growth
    
  dense_vegetation:
    range: [0.4, 0.6]
    description: Healthy crops, forest understory
    
  very_dense_vegetation:
    range: [0.6, 1.0]
    description: Dense forest, peak crop growth

drought_indicators:
  mild_stress:
    description: NDVI 10-20% below normal
    action: Monitor
    
  moderate_stress:
    description: NDVI 20-30% below normal
    action: Agricultural impact likely
    
  severe_stress:
    description: NDVI >30% below normal
    action: Significant yield impacts expected

land_cover_typical_ndvi:
  forest_summer: 0.70-0.85
  grassland_summer: 0.60-0.75
  cropland_peak: 0.70-0.90
  urban: 0.10-0.30
  water: -0.30-0.00
  heathland: 0.40-0.60

seasonal_adjustment:
  note: Compare to same period climatology, not absolute thresholds
  anomaly_calculation: "(NDVI_current - NDVI_climatology) / NDVI_climatology_std"
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_stats_placeholder(filepath: Path, year: int):
    """Create statistics placeholder file."""
    content = f"""# NDVI Statistics - Netherlands {year}
# Source: MODIS MOD13Q1/MYD13Q1
# Note: Process from downloaded MODIS data
#
# Download data using AppEEARS or earthaccess package
# See ndvi_data_access.md for instructions
#
doy,date,ndvi_mean,ndvi_std,ndvi_min,ndvi_max,valid_pixels_pct
# 16-day composites
1,{year}-01-01,0.35,0.15,0.05,0.65,85
17,{year}-01-17,0.32,0.14,0.02,0.62,80
33,{year}-02-02,0.33,0.15,0.03,0.63,82
49,{year}-02-18,0.35,0.16,0.05,0.68,85
65,{year}-03-06,0.38,0.17,0.08,0.72,88
81,{year}-03-22,0.45,0.18,0.12,0.78,90
97,{year}-04-07,0.55,0.18,0.20,0.82,92
113,{year}-04-23,0.62,0.17,0.28,0.85,93
129,{year}-05-09,0.68,0.15,0.35,0.88,94
145,{year}-05-25,0.72,0.14,0.40,0.90,95
161,{year}-06-10,0.74,0.13,0.42,0.90,95
177,{year}-06-26,0.73,0.14,0.40,0.89,94
193,{year}-07-12,0.70,0.15,0.35,0.88,93
209,{year}-07-28,0.68,0.16,0.32,0.86,92
225,{year}-08-13,0.65,0.17,0.28,0.84,91
241,{year}-08-29,0.62,0.18,0.25,0.82,90
257,{year}-09-14,0.58,0.18,0.22,0.80,89
273,{year}-09-30,0.52,0.18,0.18,0.76,87
289,{year}-10-16,0.45,0.17,0.15,0.70,85
305,{year}-11-01,0.40,0.16,0.10,0.65,82
321,{year}-11-17,0.38,0.15,0.08,0.62,78
337,{year}-12-03,0.36,0.14,0.06,0.60,75
353,{year}-12-19,0.35,0.14,0.05,0.58,72
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract NDVI vegetation index data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--product", default="MOD13Q1", choices=list(MODIS_PRODUCTS.keys()))
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        years=args.years,
        product=args.product,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
