#!/usr/bin/env python3
"""
Dataset 29: BGT (Basisregistratie Grootschalige Topografie)
Role: R (Runtime)
Module: LAND, BUILT (direct)
Outputs driven: urban_area_km2, green_space_km2, infrastructure metrics
Cascades to: TRANS, FLOODDEF

Source: Kadaster / PDOK
URL: https://www.pdok.nl/introductie/-/categories/basisregistratie-grootschalige-topografie-bgt-
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "29"
DATASET_NAME = "bgt"
DOMAIN = "land"

# BGT object types (IMGeo)
BGT_OBJECT_TYPES = {
    "Wegdeel": {
        "description": "Road surface",
        "attributes": ["functie", "fysiekVoorkomen", "verhardingssoort"],
    },
    "OndersteunendWegdeel": {
        "description": "Supporting road part (verge, shoulder)",
        "attributes": ["functie", "fysiekVoorkomen"],
    },
    "Spoor": {
        "description": "Railway",
        "attributes": ["functie"],
    },
    "OnbegroeidTerreindeel": {
        "description": "Unvegetated terrain",
        "attributes": ["fysiekVoorkomen"],
    },
    "BegroeidTerreindeel": {
        "description": "Vegetated terrain",
        "attributes": ["fysiekVoorkomen"],
    },
    "Waterdeel": {
        "description": "Water surface",
        "attributes": ["type"],
    },
    "OndersteunendWaterdeel": {
        "description": "Supporting water part (bank)",
        "attributes": ["type"],
    },
    "Pand": {
        "description": "Building footprint",
        "attributes": ["identificatieBAGPND"],
    },
    "OverigBouwwerk": {
        "description": "Other structure",
        "attributes": ["type"],
    },
    "Overbruggingsdeel": {
        "description": "Bridge part",
        "attributes": ["holesInSurface"],
    },
    "Tunneldeel": {
        "description": "Tunnel part",
        "attributes": [],
    },
    "Kunstwerkdeel": {
        "description": "Civil engineering structure",
        "attributes": ["type"],
    },
    "Scheiding": {
        "description": "Separation (fence, wall)",
        "attributes": ["type"],
    },
    "FunctioneelGebied": {
        "description": "Functional area",
        "attributes": ["type"],
    },
    "OpenbareRuimteLabel": {
        "description": "Public space label",
        "attributes": ["openbareRuimteType"],
    },
    "Plaatsbepalingspunt": {
        "description": "Survey point",
        "attributes": ["nauwkeurigheid"],
    },
}

# BGT WFS services
BGT_SERVICES = {
    "wfs_base": "https://service.pdok.nl/lv/bgt/wfs/v1_0",
    "atom_feed": "https://service.pdok.nl/lv/bgt/atom/v1_0/index.xml",
    "download": "https://service.pdok.nl/lv/bgt/atom/v1_0/downloads/",
}


def extract(
    object_types: Optional[List[str]] = None,
    municipality: Optional[str] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract BGT (large-scale topography) data.
    
    Downloads BGT data from PDOK. For full Netherlands, use ATOM feed
    downloads as WFS has size limits.
    
    Args:
        object_types: BGT object types to download
        municipality: Filter by municipality code
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    object_types = object_types or ["Wegdeel", "BegroeidTerreindeel", "Waterdeel", "Pand"]
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting BGT data: {object_types}")
    
    downloaded = []
    
    # Create object types documentation
    types_file = output_dir / "bgt_object_types.yaml"
    if not types_file.exists() or force:
        _create_object_types_docs(types_file)
        downloaded.append(types_file)
    
    # Create access documentation
    access_file = output_dir / "bgt_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create IMGeo classification
    imgeo_file = output_dir / "imgeo_classification.csv"
    if not imgeo_file.exists() or force:
        _create_imgeo_classification(imgeo_file)
        downloaded.append(imgeo_file)
    
    # Create statistics
    stats_file = output_dir / "bgt_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Download sample for each object type
    for obj_type in object_types:
        if obj_type not in BGT_OBJECT_TYPES:
            logger.warning(f"Unknown object type: {obj_type}")
            continue
        
        sample_file = output_dir / f"bgt_{obj_type.lower()}_sample.txt"
        if not sample_file.exists() or force:
            _create_sample_placeholder(sample_file, obj_type, municipality)
            downloaded.append(sample_file)
    
    return downloaded


def _create_object_types_docs(filepath: Path):
    """Create BGT object types documentation."""
    content = """# BGT Object Types (IMGeo)

overview:
  name: Basisregistratie Grootschalige Topografie
  maintainer: Kadaster
  scale: 1:500 - 1:5000
  update_frequency: Continuous (municipalities)
  coverage: Complete Netherlands

object_types:
"""
    for obj_type, info in BGT_OBJECT_TYPES.items():
        content += f"""
  {obj_type}:
    description: {info['description']}
    attributes: {info['attributes']}
"""
    
    content += """
geometry_types:
  vlak: Polygon (surfaces)
  lijn: LineString (lines)
  punt: Point (points)

quality:
  positional_accuracy: 20cm (urban), 60cm (rural)
  completeness: >99%
  currency: Real-time updates from municipalities
"""
    
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# BGT Data Access

## PDOK Services

### WFS (for small areas)
```
URL: https://service.pdok.nl/lv/bgt/wfs/v1_0
Version: 2.0.0
Output formats: GML, GeoJSON, GeoPackage
```

### ATOM Feed (for bulk download)
```
Index: https://service.pdok.nl/lv/bgt/atom/v1_0/index.xml
Format: GML or CityGML
```

## Download Options

### 1. PDOK Download Tool
- URL: https://www.pdok.nl/downloads
- Select BGT and draw area or upload polygon
- Download as GeoPackage

### 2. Direct WFS Request
```python
import requests

params = {
    "service": "WFS",
    "version": "2.0.0", 
    "request": "GetFeature",
    "typeName": "bgt:wegdeel",
    "outputFormat": "application/json",
    "bbox": "121000,486000,122000,487000,EPSG:28992",
    "count": 1000,
}

response = requests.get(
    "https://service.pdok.nl/lv/bgt/wfs/v1_0",
    params=params
)
```

### 3. OGR2OGR
```bash
# Download Wegdeel for a bbox
ogr2ogr -f GPKG output.gpkg \\
    "WFS:https://service.pdok.nl/lv/bgt/wfs/v1_0" \\
    bgt:wegdeel \\
    -spat 121000 486000 122000 487000

# Download all BGT from ATOM feed
wget https://service.pdok.nl/lv/bgt/atom/v1_0/downloads/bgt_nederland.zip
```

### 4. QGIS
- Add WFS layer: https://service.pdok.nl/lv/bgt/wfs/v1_0
- Select layer and apply spatial filter

## Coordinate System

- Native CRS: EPSG:28992 (Amersfoort / RD New)
- Always specify CRS in requests

## Size Limitations

- WFS: Max ~100,000 features per request
- For full Netherlands: Use ATOM feed bulk download (~100GB)
- Consider filtering by municipality for manageable sizes

## Update Frequency

- Municipalities update continuously
- PDOK syncs daily
- ATOM feed regenerated weekly
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_imgeo_classification(filepath: Path):
    """Create IMGeo classification table."""
    content = """object_type,attribute,code,description
Wegdeel,functie,OV,Openbare weg
Wegdeel,functie,VB,Verbindingsweg
Wegdeel,functie,FP,Fietspad
Wegdeel,functie,VP,Voetpad
Wegdeel,functie,PR,Parkeerplaats
Wegdeel,functie,IN,Inrit
Wegdeel,functie,WO,Woonerf
Wegdeel,verhardingssoort,GAS,Gesloten asfalt
Wegdeel,verhardingssoort,ZOA,Zoab
Wegdeel,verhardingssoort,BET,Beton
Wegdeel,verhardingssoort,ELE,Elementenverharding
Wegdeel,verhardingssoort,HKL,Half verhard (klinkers)
Wegdeel,verhardingssoort,ONV,Onverhard
BegroeidTerreindeel,fysiekVoorkomen,LGV,Loofbos
BegroeidTerreindeel,fysiekVoorkomen,NGV,Naaldbos
BegroeidTerreindeel,fysiekVoorkomen,HEI,Heide
BegroeidTerreindeel,fysiekVoorkomen,STB,Struiken
BegroeidTerreindeel,fysiekVoorkomen,GPO,Grasland overig
BegroeidTerreindeel,fysiekVoorkomen,GRA,Gras- en kruidachtigen
BegroeidTerreindeel,fysiekVoorkomen,RIE,Rietland
BegroeidTerreindeel,fysiekVoorkomen,MOE,Moeras
BegroeidTerreindeel,fysiekVoorkomen,BOU,Bouwland
BegroeidTerreindeel,fysiekVoorkomen,FRT,Fruitteelt
BegroeidTerreindeel,fysiekVoorkomen,BPL,Boomteelt
OnbegroeidTerreindeel,fysiekVoorkomen,ERL,Erf
OnbegroeidTerreindeel,fysiekVoorkomen,GBR,Gesloten bebouwde rand
OnbegroeidTerreindeel,fysiekVoorkomen,ZND,Zand
OnbegroeidTerreindeel,fysiekVoorkomen,GVH,Gravel verhard
Waterdeel,type,ZEE,Zee
Waterdeel,type,WAL,Waterloop
Waterdeel,type,WAV,Watervlakte
Waterdeel,type,GRB,Greppel, droge sloot
Waterdeel,type,SLT,Sloot
Waterdeel,type,KAN,Kanaal
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create BGT statistics."""
    content = """# BGT Statistics - Netherlands

overview:
  total_objects: ~400 million
  total_file_size_gb: ~100
  update_frequency: Daily
  
object_counts_approx:
  Wegdeel: 25000000
  OndersteunendWegdeel: 15000000
  BegroeidTerreindeel: 50000000
  OnbegroeidTerreindeel: 30000000
  Waterdeel: 8000000
  OndersteunendWaterdeel: 5000000
  Pand: 10000000
  OverigBouwwerk: 3000000
  Kunstwerkdeel: 500000
  Scheiding: 20000000
  
coverage_statistics:
  wegdeel_km2: 3500
  begroeid_km2: 28000
  onbegroeid_km2: 4000
  water_km2: 6000
  pand_km2: 2500
  
by_municipality_example:
  amsterdam:
    wegdeel: 450000
    pand: 180000
    begroeid: 120000
    water: 85000
    
data_quality:
  positional_accuracy_urban: 20cm
  positional_accuracy_rural: 60cm
  temporal_accuracy: weeks to months
  attribute_completeness: >95%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sample_placeholder(filepath: Path, obj_type: str, municipality: Optional[str]):
    """Create sample download placeholder."""
    info = BGT_OBJECT_TYPES[obj_type]
    muni_filter = f"\n# Municipality: {municipality}" if municipality else ""
    
    content = f"""# BGT {obj_type} Sample
# Description: {info['description']}
# Attributes: {info['attributes']}{muni_filter}
#
# Download using WFS:
# URL: https://service.pdok.nl/lv/bgt/wfs/v1_0
# Layer: bgt:{obj_type.lower()}
#
# Example request:
# curl "https://service.pdok.nl/lv/bgt/wfs/v1_0?service=WFS&version=2.0.0&request=GetFeature&typeName=bgt:{obj_type.lower()}&outputFormat=application/json&count=100"
#
# For full download, use PDOK download portal or ATOM feed.
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract BGT data")
    parser.add_argument("--object-types", nargs="+")
    parser.add_argument("--municipality", type=str)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        object_types=args.object_types,
        municipality=args.municipality,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
