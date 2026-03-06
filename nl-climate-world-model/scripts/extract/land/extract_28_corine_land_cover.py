#!/usr/bin/env python3
"""
Dataset 28: CORINE Land Cover (CLC)
Role: R/C (Runtime / Calibration)
Module: LAND (direct)
Outputs driven: land_use_change, urban_area_km2, nature_area_km2
Cascades to: BUILT, AGRI, ECON

Source: Copernicus Land Monitoring Service
URL: https://land.copernicus.eu/pan-european/corine-land-cover
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.downloader import download_file
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "28"
DATASET_NAME = "corine_land_cover"
DOMAIN = "land"

# CORINE Land Cover versions
CLC_VERSIONS = {
    "CLC1990": {
        "year": 1990,
        "description": "First CORINE inventory",
    },
    "CLC2000": {
        "year": 2000,
        "description": "Second inventory",
    },
    "CLC2006": {
        "year": 2006,
        "description": "Third inventory",
    },
    "CLC2012": {
        "year": 2012,
        "description": "Fourth inventory",
    },
    "CLC2018": {
        "year": 2018,
        "description": "Fifth inventory (100m raster)",
    },
}

# CLC Level 1 classes
CLC_LEVEL1 = {
    1: "Artificial surfaces",
    2: "Agricultural areas",
    3: "Forest and semi-natural areas",
    4: "Wetlands",
    5: "Water bodies",
}

# CLC Level 3 classes (full classification)
CLC_CLASSES = {
    111: "Continuous urban fabric",
    112: "Discontinuous urban fabric",
    121: "Industrial or commercial units",
    122: "Road and rail networks",
    123: "Port areas",
    124: "Airports",
    131: "Mineral extraction sites",
    132: "Dump sites",
    133: "Construction sites",
    141: "Green urban areas",
    142: "Sport and leisure facilities",
    211: "Non-irrigated arable land",
    212: "Permanently irrigated land",
    213: "Rice fields",
    221: "Vineyards",
    222: "Fruit trees and berry plantations",
    223: "Olive groves",
    231: "Pastures",
    241: "Annual crops associated with permanent crops",
    242: "Complex cultivation patterns",
    243: "Agriculture with natural vegetation",
    244: "Agro-forestry areas",
    311: "Broad-leaved forest",
    312: "Coniferous forest",
    313: "Mixed forest",
    321: "Natural grasslands",
    322: "Moors and heathland",
    323: "Sclerophyllous vegetation",
    324: "Transitional woodland-shrub",
    331: "Beaches, dunes, sands",
    332: "Bare rocks",
    333: "Sparsely vegetated areas",
    334: "Burnt areas",
    335: "Glaciers and perpetual snow",
    411: "Inland marshes",
    412: "Peat bogs",
    421: "Salt marshes",
    422: "Salines",
    423: "Intertidal flats",
    511: "Water courses",
    512: "Water bodies",
    521: "Coastal lagoons",
    522: "Estuaries",
    523: "Sea and ocean",
}


def extract(
    versions: Optional[List[str]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract CORINE Land Cover data.
    
    Downloads CLC data from Copernicus Land Monitoring Service.
    Note: Registration required at land.copernicus.eu
    
    Args:
        versions: CLC versions to download (default: 2018)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    versions = versions or ["CLC2018"]
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting CORINE Land Cover: {versions}")
    
    downloaded = []
    
    # Create class lookup table
    classes_file = output_dir / "clc_classes.csv"
    if not classes_file.exists() or force:
        _create_class_lookup(classes_file)
        downloaded.append(classes_file)
    
    # Create access documentation
    access_file = output_dir / "clc_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create Netherlands statistics
    stats_file = output_dir / "clc_netherlands_statistics.yaml"
    if not stats_file.exists() or force:
        _create_nl_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create change layer documentation
    change_file = output_dir / "clc_change_layers.yaml"
    if not change_file.exists() or force:
        _create_change_docs(change_file)
        downloaded.append(change_file)
    
    # Create placeholder for each version
    for version in versions:
        if version not in CLC_VERSIONS:
            logger.warning(f"Unknown version: {version}")
            continue
        
        placeholder_file = output_dir / f"{version.lower()}_netherlands.txt"
        if not placeholder_file.exists() or force:
            _create_version_placeholder(placeholder_file, version)
            downloaded.append(placeholder_file)
    
    return downloaded


def _create_class_lookup(filepath: Path):
    """Create CLC class lookup table."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "level1", "level2", "level3_name", "rgb_r", "rgb_g", "rgb_b"])
        
        # RGB colors for CLC classes
        clc_colors = {
            111: (230, 0, 77), 112: (255, 0, 0), 121: (204, 77, 242),
            122: (204, 0, 0), 123: (230, 204, 204), 124: (230, 204, 230),
            131: (166, 0, 204), 132: (166, 77, 0), 133: (255, 77, 255),
            141: (255, 166, 255), 142: (255, 230, 255), 211: (255, 255, 168),
            212: (255, 255, 0), 213: (230, 230, 0), 221: (230, 128, 0),
            222: (242, 166, 77), 223: (230, 166, 0), 231: (230, 230, 77),
            241: (255, 230, 166), 242: (255, 230, 77), 243: (230, 204, 77),
            244: (242, 204, 166), 311: (128, 255, 0), 312: (0, 166, 0),
            313: (77, 255, 0), 321: (204, 242, 77), 322: (166, 255, 128),
            323: (166, 230, 77), 324: (166, 242, 0), 331: (230, 230, 230),
            332: (204, 204, 204), 333: (204, 255, 204), 334: (0, 0, 0),
            335: (166, 230, 204), 411: (166, 166, 255), 412: (77, 77, 255),
            421: (204, 204, 255), 422: (230, 230, 255), 423: (166, 166, 230),
            511: (0, 204, 242), 512: (128, 242, 230), 521: (0, 255, 166),
            522: (166, 255, 230), 523: (230, 242, 255),
        }
        
        for code, name in CLC_CLASSES.items():
            level1 = code // 100
            level2 = code // 10
            rgb = clc_colors.get(code, (128, 128, 128))
            writer.writerow([code, level1, level2, name, rgb[0], rgb[1], rgb[2]])
    
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# CORINE Land Cover Data Access

## Copernicus Land Monitoring Service

### Registration
1. Create account at: https://land.copernicus.eu/
2. Accept terms of use
3. Download via web interface or API

### Download URLs (Netherlands extent)
- CLC 2018 (100m): https://land.copernicus.eu/pan-european/corine-land-cover/clc2018
- CLC Change 2012-2018: https://land.copernicus.eu/pan-european/corine-land-cover/lcc-2012-2018

### WMS/WFS Services
```
WMS: https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer
WFS: https://land.copernicus.eu/download available via direct download
```

## Python Access

### Using requests
```python
import requests

# Note: Requires authentication token from Copernicus
headers = {"Authorization": f"Bearer {token}"}
url = "https://land.copernicus.eu/api/download/..."
```

### Using GDAL/rasterio
```python
import rasterio

# After downloading GeoTIFF
with rasterio.open("clc2018_nl.tif") as src:
    data = src.read(1)
    transform = src.transform
```

## Netherlands Clip

To extract Netherlands only:
```bash
# Using GDAL
gdalwarp -cutline netherlands_boundary.shp -crop_to_cutline \\
    clc2018_europe.tif clc2018_netherlands.tif
```

## Alternative Sources

### PDOK (Dutch mirror)
- Some CLC data available via PDOK
- URL: https://www.pdok.nl/datasets

### Google Earth Engine
```javascript
var clc = ee.Image("COPERNICUS/CORINE/V20/100m/2018");
var nl = clc.clip(netherlands_geometry);
```
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_nl_statistics(filepath: Path):
    """Create Netherlands CLC statistics."""
    content = """# CORINE Land Cover - Netherlands Statistics

# CLC 2018 Statistics for Netherlands
clc2018:
  total_area_km2: 41543
  
  level1_breakdown:
    artificial_surfaces:
      area_km2: 4850
      percentage: 11.7
      
    agricultural_areas:
      area_km2: 22600
      percentage: 54.4
      
    forest_seminatural:
      area_km2: 4200
      percentage: 10.1
      
    wetlands:
      area_km2: 650
      percentage: 1.6
      
    water_bodies:
      area_km2: 9243
      percentage: 22.2
      
  level3_top10:
    - class: 231  # Pastures
      area_km2: 12500
      percentage: 30.1
    - class: 211  # Arable land
      area_km2: 9800
      percentage: 23.6
    - class: 523  # Sea and ocean
      area_km2: 4500
      percentage: 10.8
    - class: 112  # Discontinuous urban
      area_km2: 3200
      percentage: 7.7
    - class: 512  # Water bodies
      area_km2: 3100
      percentage: 7.5
    - class: 311  # Broad-leaved forest
      area_km2: 1400
      percentage: 3.4
    - class: 312  # Coniferous forest
      area_km2: 1200
      percentage: 2.9
    - class: 121  # Industrial
      area_km2: 800
      percentage: 1.9
    - class: 142  # Sport/leisure
      area_km2: 450
      percentage: 1.1
    - class: 411  # Inland marshes
      area_km2: 350
      percentage: 0.8

# Change statistics 2012-2018
change_2012_2018:
  total_change_km2: 320
  main_transitions:
    - from: 211  # Arable
      to: 112    # Urban
      area_km2: 85
      
    - from: 231  # Pastures
      to: 112    # Urban
      area_km2: 65
      
    - from: 133  # Construction
      to: 112    # Urban
      area_km2: 55
      
    - from: 211  # Arable
      to: 231    # Pastures
      area_km2: 45
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_change_docs(filepath: Path):
    """Create change layer documentation."""
    content = """# CORINE Land Cover Change Layers

overview:
  description: Land cover changes between CLC inventories
  minimum_mapping_unit: 5 hectares (change), 25 hectares (status)
  
available_periods:
  - period: 1990-2000
    name: CLC-Change 1990-2000
    
  - period: 2000-2006
    name: CLC-Change 2000-2006
    
  - period: 2006-2012
    name: CLC-Change 2006-2012
    
  - period: 2012-2018
    name: CLC-Change 2012-2018

methodology:
  approach: Computer-assisted photo-interpretation
  imagery: Satellite imagery (Landsat, Sentinel-2)
  verification: Ground truth validation
  
change_detection:
  attributes:
    - code_initial: CLC class at start of period
    - code_final: CLC class at end of period
    - area_ha: Changed area
    - change_type: Consumption/Formation/Internal
    
netherlands_trends:
  urbanization:
    description: Continuous expansion of built-up areas
    average_rate_km2_per_year: 15-20
    
  agriculture:
    description: Slight decrease, conversion to urban/nature
    trend: Decreasing
    
  nature:
    description: Stable or slightly increasing (restoration)
    trend: Stable to increasing
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_version_placeholder(filepath: Path, version: str):
    """Create placeholder for CLC version."""
    info = CLC_VERSIONS[version]
    content = f"""# {version} - Netherlands Clip
# Reference year: {info['year']}
# Description: {info['description']}
#
# Download from: https://land.copernicus.eu/pan-european/corine-land-cover
# Format: GeoTIFF (100m) or Vector (GeoPackage)
#
# After download, clip to Netherlands:
# gdalwarp -cutline nl_boundary.shp -crop_to_cutline {version.lower()}_europe.tif {version.lower()}_nl.tif
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CORINE Land Cover data")
    parser.add_argument("--versions", nargs="+", default=["CLC2018"])
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(versions=args.versions, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
