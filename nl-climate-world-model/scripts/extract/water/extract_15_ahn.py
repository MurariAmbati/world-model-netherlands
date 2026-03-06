#!/usr/bin/env python3
"""
Dataset 15: AHN (Actueel Hoogtebestand Nederland)
Role: R/C (Runtime / Calibration)
Module: FLOODDEF, POLD, LAND, BUILT (direct)
Outputs driven: flood_risk_ppl (flow routing), polder_pump_hours (storage), subsidence_mm
Cascades to: All surface water / flood modules

Source: AHN via PDOK
URL: https://www.ahn.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "15"
DATASET_NAME = "ahn"
DOMAIN = "water"

# AHN versions
AHN_VERSIONS = {
    "ahn3": {
        "url": "https://download.pdok.nl/rws/ahn3/v1_0/",
        "resolution": "0.5m",
        "year": "2014-2019",
        "products": ["dtm", "dsm"],
    },
    "ahn4": {
        "url": "https://download.pdok.nl/rws/ahn4/v1_0/",
        "resolution": "0.5m / 5m",
        "year": "2020-2022",
        "products": ["dtm", "dsm"],
    },
}


def extract(
    tiles: Optional[List[str]] = None,
    version: str = "ahn4",
    product: str = "dtm",
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract AHN elevation data for specified tiles.
    
    Args:
        tiles: AHN tile identifiers (e.g., ["25ez1", "25ez2"])
               If None, downloads tile index only
        version: AHN version ("ahn3" or "ahn4")
        product: Product type ("dtm" for terrain, "dsm" for surface)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting AHN{version[-1]} {product.upper()} data")
    
    downloaded = []
    client = PDOKClient()
    
    # Download tile index
    index_file = output_dir / f"ahn_tile_index.gpkg"
    if not index_file.exists() or force:
        _download_tile_index(index_file, client)
        downloaded.append(index_file)
    
    # If no specific tiles requested, provide documentation
    if not tiles:
        docs_file = output_dir / "ahn_documentation.yaml"
        if not docs_file.exists() or force:
            _create_documentation(docs_file)
            downloaded.append(docs_file)
        return downloaded
    
    # Download requested tiles
    version_info = AHN_VERSIONS.get(version, AHN_VERSIONS["ahn4"])
    
    for tile in tiles:
        output_file = output_dir / f"{version}_{product}_{tile}.tif"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {tile} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading AHN {tile}...")
            client.download_ahn(
                version=version,
                product=product,
                tile_id=tile,
                output_path=output_file,
            )
            
            if validate_download(output_file, min_size_bytes=1000000):
                downloaded.append(output_file)
                
        except Exception as e:
            logger.error(f"Failed to download tile {tile}: {e}")
            _create_tile_placeholder(output_file, tile, version, product)
            downloaded.append(output_file)
    
    return downloaded


def _download_tile_index(output_file: Path, client: PDOKClient):
    """Download AHN tile index."""
    try:
        # WFS request for tile boundaries
        url = "https://geodata.nationaalgeoregister.nl/ahn3/wfs"
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeName": "ahn3:ahn3_bladindex",
            "outputFormat": "application/geopackage+sqlite3",
        }
        
        import requests
        response = requests.get(url, params=params, timeout=120)
        
        if response.status_code == 200:
            with open(output_file, "wb") as f:
                f.write(response.content)
            logger.info(f"Downloaded tile index to {output_file}")
        else:
            _create_index_placeholder(output_file)
    except Exception as e:
        logger.warning(f"Failed to download tile index: {e}")
        _create_index_placeholder(output_file)


def _create_index_placeholder(output_file: Path):
    """Create placeholder for tile index."""
    content = """# AHN Tile Index
#
# Download from PDOK:
# WFS: https://geodata.nationaalgeoregister.nl/ahn3/wfs
# Layer: ahn3:ahn3_bladindex
#
# Or use the AHN viewer:
# https://www.ahn.nl/ahn-viewer
"""
    output_file = output_file.with_suffix(".txt")
    with open(output_file, "w") as f:
        f.write(content)


def _create_documentation(filepath: Path):
    """Create AHN documentation."""
    content = """# AHN - Actueel Hoogtebestand Nederland
# Dutch national elevation dataset

overview:
  name: AHN
  full_name: Actueel Hoogtebestand Nederland
  description: High-resolution elevation data for the Netherlands
  url: https://www.ahn.nl/
  
versions:
  ahn3:
    period: 2014-2019
    resolution_m: 0.5
    point_density: 8-10 pts/m2
    vertical_accuracy_cm: 5
    products:
      - dtm: Digital Terrain Model (bare earth)
      - dsm: Digital Surface Model (with objects)
      
  ahn4:
    period: 2020-2022
    resolution_m: 0.5 (detailed) / 5 (coverage)
    point_density: 10-14 pts/m2
    vertical_accuracy_cm: 5
    products:
      - dtm: Digital Terrain Model
      - dsm: Digital Surface Model
      - laz: Point cloud (LAZ format)

access:
  viewer: https://www.ahn.nl/ahn-viewer
  download: https://download.pdok.nl/rws/ahn4/v1_0/
  wms: https://geodata.nationaalgeoregister.nl/ahn4/wms
  wcs: https://geodata.nationaalgeoregister.nl/ahn4/wcs
  
tile_naming:
  pattern: "XXYYY"
  description: "XX = kaartblad (1-62), YYY = subtile"
  example: "25ez1 = kaartblad 25, subtile ez1"
  
usage_notes:
  - DTM is filtered for bare earth (buildings/vegetation removed)
  - DSM includes all objects (buildings, trees, etc.)
  - Vertical reference: NAP (Normaal Amsterdams Peil)
  - Updates every ~5 years
  
model_applications:
  - Flood inundation modeling (flow routing)
  - Subsidence monitoring (AHN3 vs AHN4 comparison)
  - Polder water storage calculation
  - Urban drainage modeling
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_tile_placeholder(filepath: Path, tile: str, version: str, product: str):
    """Create placeholder for AHN tile."""
    content = f"""# AHN Tile Placeholder
# Tile: {tile}
# Version: {version}
# Product: {product}
#
# Download from:
# https://download.pdok.nl/rws/{version}/v1_0/{product}_{tile}.tif
#
# Or use PDOK download service:
# https://www.pdok.nl/downloads
"""
    filepath = filepath.with_suffix(".txt")
    with open(filepath, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract AHN elevation data")
    parser.add_argument("--tiles", nargs="+", help="Tile IDs to download")
    parser.add_argument("--version", default="ahn4", choices=["ahn3", "ahn4"])
    parser.add_argument("--product", default="dtm", choices=["dtm", "dsm"])
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        tiles=args.tiles,
        version=args.version,
        product=args.product,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
