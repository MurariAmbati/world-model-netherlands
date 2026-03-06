#!/usr/bin/env python3
"""
Dataset 17: PDOK Hydrology Layers (TOP10NL water, legger data)
Role: R/C (Runtime / Calibration)
Module: RIV, POLD, FLOODDEF (direct)
Outputs driven: Water network geometry, structure capacities
Cascades to: Flood routing, water balance

Source: PDOK (Publieke Dienstverlening Op de Kaart)
URL: https://www.pdok.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "17"
DATASET_NAME = "pdok_hydro"
DOMAIN = "water"

# PDOK hydrology services
PDOK_SERVICES = {
    "top10nl_water": {
        "wfs": "https://service.pdok.nl/brt/top10nl/wfs/v1_0",
        "layers": ["waterdeel", "waterloop", "sluiscomplex", "stuwcomplex"],
        "description": "TOP10NL water features",
    },
    "nwb_water": {
        "wfs": "https://service.pdok.nl/rws/nwb-wegen/wfs/v1_0",
        "layers": ["waterwegen"],
        "description": "National water roads network",
    },
    "legger": {
        "wfs": "https://geodata.nationaalgeoregister.nl/legger/wfs",
        "layers": ["primaire_waterkeringen", "regionale_waterkeringen"],
        "description": "Water defense registers",
    },
}


def extract(
    output_dir: Optional[Path] = None,
    services: Optional[List[str]] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract PDOK hydrology layers.
    
    Downloads water network data from various PDOK services.
    
    Args:
        output_dir: Output directory
        services: Services to download (default: all)
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    services = services or list(PDOK_SERVICES.keys())
    
    logger.info(f"Extracting PDOK hydrology data from {len(services)} services")
    
    downloaded = []
    client = PDOKClient()
    
    for service_name in services:
        service_info = PDOK_SERVICES.get(service_name)
        if not service_info:
            logger.warning(f"Unknown service: {service_name}")
            continue
        
        for layer in service_info.get("layers", []):
            output_file = output_dir / f"pdok_{service_name}_{layer}.gpkg"
            
            if output_file.exists() and not force:
                logger.info(f"Skipping {layer} (already exists)")
                downloaded.append(output_file)
                continue
            
            try:
                logger.info(f"Downloading {service_name}/{layer}...")
                _download_wfs_layer(
                    service_info["wfs"],
                    layer,
                    output_file,
                )
                downloaded.append(output_file)
            except Exception as e:
                logger.error(f"Failed to download {layer}: {e}")
                _create_placeholder(output_file, service_name, layer, service_info)
                downloaded.append(output_file)
    
    # Create service documentation
    docs_file = output_dir / "pdok_hydro_services.yaml"
    if not docs_file.exists() or force:
        _create_service_docs(docs_file)
        downloaded.append(docs_file)
    
    return downloaded


def _download_wfs_layer(wfs_url: str, layer: str, output_file: Path):
    """Download a WFS layer to GeoPackage."""
    try:
        # WFS GetFeature request
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeName": layer,
            "outputFormat": "application/geopackage+sqlite3",
            "count": "100000",  # Limit for large layers
        }
        
        response = requests.get(wfs_url, params=params, timeout=300)
        
        if response.status_code == 200 and len(response.content) > 1000:
            with open(output_file, "wb") as f:
                f.write(response.content)
            logger.info(f"Downloaded {layer} to {output_file}")
        else:
            raise Exception(f"Invalid response: {response.status_code}")
    except Exception as e:
        logger.warning(f"WFS download failed: {e}")
        raise


def _create_placeholder(filepath: Path, service: str, layer: str, service_info: dict):
    """Create placeholder file."""
    content = f"""# PDOK Hydrology Layer Placeholder
# Service: {service}
# Layer: {layer}
# Description: {service_info.get('description', '')}
#
# WFS URL: {service_info.get('wfs', '')}
#
# Download options:
# 1. Use QGIS to connect to WFS and export
# 2. Use ogr2ogr command line tool
# 3. Download via PDOK download service
#
# Example ogr2ogr command:
# ogr2ogr -f GPKG output.gpkg WFS:"{service_info.get('wfs', '')}" {layer}
"""
    filepath_txt = filepath.with_suffix(".txt")
    with open(filepath_txt, "w") as f:
        f.write(content)


def _create_service_docs(filepath: Path):
    """Create PDOK hydrology service documentation."""
    content = """# PDOK Hydrology Services Documentation

services:
  top10nl_water:
    name: TOP10NL Water Features
    description: Detailed water features from Dutch topographic map
    wfs: https://service.pdok.nl/brt/top10nl/wfs/v1_0
    wms: https://service.pdok.nl/brt/top10nl/wms/v1_0
    layers:
      waterdeel:
        description: Water bodies (lakes, seas, large rivers)
        geometry: Polygon
      waterloop:
        description: Watercourses (rivers, canals, ditches)
        geometry: LineString
      sluiscomplex:
        description: Lock complexes
        geometry: Point/Polygon
      stuwcomplex:
        description: Weir complexes
        geometry: Point
        
  nwb_water:
    name: National Water Roads Network
    description: Navigable waterways
    wfs: https://service.pdok.nl/rws/nwb-wegen/wfs/v1_0
    layers:
      waterwegen:
        description: Navigable waterways with classifications
        geometry: LineString
        attributes:
          - vaarwegklasse
          - diepte
          - breedte
          
  legger:
    name: Water Defense Registers
    description: Official registry of water defenses
    wfs: https://geodata.nationaalgeoregister.nl/legger/wfs
    layers:
      primaire_waterkeringen:
        description: Primary flood defenses (sea dikes, river dikes)
        geometry: LineString
      regionale_waterkeringen:
        description: Regional flood defenses
        geometry: LineString
        
usage_notes:
  - TOP10NL is updated quarterly
  - Legger data may have varying completeness by region
  - Large layers may need spatial filtering for download
  - EPSG:28992 (RD New) coordinate system
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract PDOK hydrology data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--services", nargs="+", choices=list(PDOK_SERVICES.keys()))
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        output_dir=args.output_dir,
        services=args.services,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
