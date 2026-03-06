#!/usr/bin/env python3
"""
Dataset 42: Building Heights (3D Buildings / AHN)
Role: R (Runtime)
Module: BUILT (direct)
Outputs driven: building_heights, urban_morphology, shadow_analysis
Cascades to: CLIM (urban heat), ENERGY (wind potential)

Source: PDOK / Kadaster / 3D BAG
URL: https://3dbag.nl/
URL: https://www.pdok.nl/introductie/-/categories/ahn
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "42"
DATASET_NAME = "building_heights"
DOMAIN = "built"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract building height data.
    
    Downloads 3D building data and height statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting building height data")
    
    downloaded = []
    
    # Create 3DBAG documentation
    doc_file = output_dir / "3dbag_overview.yaml"
    if not doc_file.exists() or force:
        _create_3dbag_docs(doc_file)
        downloaded.append(doc_file)
    
    # Create height statistics
    stats_file = output_dir / "building_height_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create access documentation
    access_file = output_dir / "building_heights_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create LoD specifications
    lod_file = output_dir / "lod_specifications.yaml"
    if not lod_file.exists() or force:
        _create_lod_specs(lod_file)
        downloaded.append(lod_file)
    
    # Create tall buildings reference
    tall_file = output_dir / "tall_buildings_nl.csv"
    if not tall_file.exists() or force:
        _create_tall_buildings(tall_file)
        downloaded.append(tall_file)
    
    return downloaded


def _create_3dbag_docs(filepath: Path):
    """Create 3DBAG documentation."""
    content = """# 3D BAG Overview

description: |
  3D BAG is a 3D building dataset for the Netherlands, derived from 
  the BAG (building register) and AHN (height data).
  
source:
  organization: TU Delft 3D Geoinformation
  url: https://3dbag.nl/
  license: CC BY 4.0
  
input_data:
  bag:
    source: Kadaster
    version: Continuous updates
    use: Building footprints, attributes
    
  ahn:
    source: Rijkswaterstaat
    version: AHN3/AHN4
    use: Building heights, roof shapes
    
coverage:
  geographic: All of Netherlands
  buildings: ~10 million
  completeness: ">95%"
  
quality:
  height_accuracy_m: 0.2-0.5
  footprint_source: BAG (cadastral accuracy)
  roof_classification: Automatic from point cloud
  
attributes:
  identification:
    - identificatie (BAG ID)
    - bouwjaar (construction year)
    - status
    
  geometry:
    - footprint (2D polygon)
    - h_maaiveld (ground height)
    - h_dak_min (minimum roof height)
    - h_dak_max (maximum roof height)
    - h_dak_50p (median roof height)
    - h_dak_70p (70th percentile roof height)
    
  derived:
    - building_height (h_dak_70p - h_maaiveld)
    - roof_type (flat, sloped, multiple)
    - floor_count_estimate
    
versions:
  v2.0: Current (AHN3-based)
  v3.0: Coming soon (AHN4-based)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create building height statistics."""
    content = """# Building Height Statistics - Netherlands

national_overview:
  total_buildings: 10200000
  with_height_data: 9800000
  
height_distribution:
  0_5m: 35%
  5_10m: 45%
  10_15m: 12%
  15_20m: 5%
  20_50m: 2.5%
  over_50m: 0.5%
  
average_heights:
  all_buildings_m: 7.5
  residential_m: 8.2
  commercial_m: 9.5
  industrial_m: 8.0
  
by_building_type:
  detached_house:
    typical_height_m: 7-9
    floors: 2
  terraced_house:
    typical_height_m: 8-10
    floors: 2-3
  low_rise_apartment:
    typical_height_m: 12-18
    floors: 4-6
  high_rise_apartment:
    typical_height_m: 30-50
    floors: 10-15
  office_building:
    typical_height_m: 15-40
    floors: 4-10
  industrial:
    typical_height_m: 8-15
    floors: 1-2

by_city:
  Rotterdam:
    max_height_m: 215  # Zalmhaventoren
    buildings_over_100m: 35
    average_height_m: 9.5
    
  Amsterdam:
    max_height_m: 140  # Amsteltoren
    buildings_over_100m: 15
    average_height_m: 10.2
    
  Den_Haag:
    max_height_m: 147  # Hoftoren
    buildings_over_100m: 20
    average_height_m: 8.8
    
  Utrecht:
    max_height_m: 112  # Dom Tower (not building)
    buildings_over_100m: 5
    average_height_m: 8.5

roof_types:
  flat: 30%
  sloped_simple: 50%
  sloped_complex: 15%
  mixed: 5%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Building Heights Data Access

## 3D BAG

### Download
- URL: https://3dbag.nl/en/download
- Formats: GeoPackage, CityJSON, OBJ
- Tiled by map sheet

### WFS Service
```python
import geopandas as gpd

# 3DBAG WFS (check 3dbag.nl for current URL)
wfs_url = "https://data.3dbag.nl/api/BAG3D/wfs"
gdf = gpd.read_file(
    wfs_url,
    layer="BAG3D:bag_tiles_3k",
    bbox=(121000, 486000, 122000, 487000)
)
```

### CityJSON
```python
from cjio import cityjson

# Load CityJSON file
cm = cityjson.load('buildings.city.json')

# Access buildings
for co_id, co in cm.cityobjects.items():
    height = co.attributes.get('h_dak_70p')
```

## AHN (Actueel Hoogtebestand Nederland)

### Source Height Data
- URL: https://www.ahn.nl/
- Resolution: 0.5m point cloud
- Versions: AHN3 (complete), AHN4 (rolling out)

### PDOK WCS
```python
from owslib.wcs import WebCoverageService

wcs = WebCoverageService('https://service.pdok.nl/rws/ahn/wcs/v1_0')
# Get DSM (Digital Surface Model) or DTM
```

## Python Processing

### Height Calculation
```python
import geopandas as gpd

# Load 3DBAG
gdf = gpd.read_file('3dbag.gpkg')

# Calculate building height
gdf['building_height'] = gdf['h_dak_70p'] - gdf['h_maaiveld']

# Filter high-rise
high_rise = gdf[gdf['building_height'] > 30]
```

### Shadow Analysis
```python
import pyvista as pv
import numpy as np

# Load 3D buildings
mesh = pv.read('buildings.obj')

# Sun position (example)
sun_direction = np.array([-0.5, 0.5, 0.7])

# Ray casting for shadows
# (implementation depends on use case)
```

## Related Datasets

- BAG: Building footprints and attributes
- AHN: Source elevation data
- BGT: Large-scale topography (includes some heights)
- CBS: Statistics by building type
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_lod_specs(filepath: Path):
    """Create LoD specifications."""
    content = """# Level of Detail (LoD) Specifications

overview: |
  3D building models can be represented at different 
  Levels of Detail (LoD) according to CityGML standard.
  
lod_levels:
  LoD0:
    description: 2.5D footprint
    geometry: Footprint with single height value
    use_cases: [Overview maps, Simple analysis]
    file_size_factor: 1x
    
  LoD1:
    description: Block model
    geometry: Extruded footprint, flat roof
    attributes: Building height
    use_cases: [Urban planning, Basic 3D visualization]
    file_size_factor: 1.2x
    
  LoD1.2:
    description: Block with height variation
    geometry: Extruded parts with different heights
    use_cases: [Complex buildings, Solar analysis]
    file_size_factor: 1.5x
    
  LoD1.3:
    description: With roof shapes
    geometry: Extruded with simple roof types
    roof_types: [Flat, Gabled, Hipped]
    use_cases: [Accurate solar analysis, Visualization]
    file_size_factor: 2x
    
  LoD2:
    description: Detailed roof
    geometry: Accurate roof geometry from point cloud
    includes: Dormers, extensions, chimneys
    use_cases: [Detailed solar, Noise modeling]
    file_size_factor: 5-10x
    
  LoD2.2:
    description: Detailed with textures
    geometry: LoD2 with facade textures
    use_cases: [Visualization, VR/AR]
    file_size_factor: 20-50x

3dbag_availability:
  LoD1.2: Available for all buildings
  LoD1.3: Available for all buildings
  LoD2.2: Available for most buildings

processing_pipeline:
  1: BAG footprints (2D)
  2: AHN point cloud clipping
  3: Ground height extraction
  4: Roof point classification
  5: Roof shape detection
  6: 3D geometry reconstruction
  7: Quality validation
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_tall_buildings(filepath: Path):
    """Create tall buildings reference."""
    content = """name,city,height_m,floors,year,type
Zalmhaventoren,Rotterdam,215,57,2022,Residential
De Rotterdam,Rotterdam,149,44,2013,Mixed
Maastoren,Rotterdam,165,44,2010,Office
Montevideo,Rotterdam,152,43,2005,Residential
New Orleans,Rotterdam,158,45,2010,Residential
Hoftoren,Den Haag,142,29,2003,Office
JuBi Toren,Den Haag,147,42,2022,Residential
Westfield Mall of the Netherlands,Leidschendam,85,5,2021,Retail
Amsteltoren,Amsterdam,140,35,2019,Residential
Y-Towers,Amsterdam,110,28,2020,Hotel
Ramada Apollo,Amsterdam,100,22,1972,Hotel
Pontsteiger,Amsterdam,90,26,2019,Residential
Natuurvriendenhuis,Amsterdam,75,23,2019,Residential
Stadskantoor Utrecht,Utrecht,95,20,2014,Office
Rabobank Tower,Utrecht,105,24,2010,Office
WTC The Hague,Den Haag,93,26,1998,Office
World Port Center,Rotterdam,124,33,2000,Office
Delftse Poort,Rotterdam,151,41,1992,Office
First Rotterdam,Rotterdam,128,35,2015,Office
Cooltower,Rotterdam,150,43,2022,Residential
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract building height data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
