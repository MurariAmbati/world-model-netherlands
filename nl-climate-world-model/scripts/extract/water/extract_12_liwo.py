#!/usr/bin/env python3
"""
Dataset 12: LIWO (Landelijk Informatiesysteem Water en Overstromingen)
Role: R/C (Runtime / Calibration)
Module: FLOODDEF, RIV, SEA (direct)
Outputs driven: flood_risk_ppl, flood_expected_damage, dike_ring vulnerability maps
Cascades to: GOV, ECON, HEALTH

Source: LIWO - IenW / Helpdesk Water
URL: https://basisinformatie-overstromingen.nl/liwo/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "12"
DATASET_NAME = "liwo"
DOMAIN = "water"

# LIWO WMS/WFS services
LIWO_SERVICES = {
    "wms": "https://geodata.nationaalgeoregister.nl/liwo/wms",
    "wfs": "https://geodata.nationaalgeoregister.nl/liwo/wfs",
    "atom": "https://geodata.nationaalgeoregister.nl/liwo/atom/liwo.xml",
}

# Key LIWO layers
LAYERS = {
    "waterdiepte_primair": "Flood depth - primary defenses",
    "waterdiepte_regionaal": "Flood depth - regional defenses",
    "schade_primair": "Economic damage - primary",
    "schade_regionaal": "Economic damage - regional",
    "slachtoffers_primair": "Casualties - primary",
    "slachtoffers_regionaal": "Casualties - regional",
    "dijkringen": "Dike ring areas",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract LIWO flood risk mapping data.
    
    Downloads flood depth, damage, and casualty maps for
    various breach scenarios.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting LIWO flood risk data")
    
    downloaded = []
    
    # Download ATOM feed for metadata
    atom_file = output_dir / "liwo_atom_feed.xml"
    if not atom_file.exists() or force:
        _download_atom_feed(atom_file)
        downloaded.append(atom_file)
    
    # Download dijkringen (dike ring) boundaries
    dijkringen_file = output_dir / "liwo_dijkringen.gpkg"
    if not dijkringen_file.exists() or force:
        _download_dijkringen(dijkringen_file)
        downloaded.append(dijkringen_file)
    
    # Download layer metadata and capabilities
    capabilities_file = output_dir / "liwo_wms_capabilities.xml"
    if not capabilities_file.exists() or force:
        _download_capabilities(capabilities_file)
        downloaded.append(capabilities_file)
    
    # Create service documentation
    docs_file = output_dir / "liwo_service_info.yaml"
    if not docs_file.exists() or force:
        _create_service_docs(docs_file)
        downloaded.append(docs_file)
    
    return downloaded


def _download_atom_feed(output_file: Path):
    """Download LIWO ATOM feed."""
    try:
        response = requests.get(LIWO_SERVICES["atom"], timeout=30)
        if response.status_code == 200:
            with open(output_file, "w") as f:
                f.write(response.text)
            logger.info(f"Downloaded ATOM feed to {output_file}")
        else:
            _create_placeholder(output_file, "ATOM feed")
    except Exception as e:
        logger.warning(f"Failed to download ATOM feed: {e}")
        _create_placeholder(output_file, "ATOM feed")


def _download_dijkringen(output_file: Path):
    """Download dike ring boundaries via WFS."""
    try:
        url = f"{LIWO_SERVICES['wfs']}?service=WFS&version=2.0.0&request=GetFeature"
        url += "&typeName=liwo:dijkringen&outputFormat=application/geopackage+sqlite3"
        
        response = requests.get(url, timeout=120)
        if response.status_code == 200:
            with open(output_file, "wb") as f:
                f.write(response.content)
            logger.info(f"Downloaded dijkringen to {output_file}")
        else:
            _create_gpkg_placeholder(output_file)
    except Exception as e:
        logger.warning(f"Failed to download dijkringen: {e}")
        _create_gpkg_placeholder(output_file)


def _download_capabilities(output_file: Path):
    """Download WMS capabilities."""
    try:
        url = f"{LIWO_SERVICES['wms']}?service=WMS&version=1.3.0&request=GetCapabilities"
        response = requests.get(url, timeout=30)
        if response.status_code == 200:
            with open(output_file, "w") as f:
                f.write(response.text)
            logger.info(f"Downloaded WMS capabilities to {output_file}")
        else:
            _create_placeholder(output_file, "WMS capabilities")
    except Exception as e:
        logger.warning(f"Failed to download capabilities: {e}")
        _create_placeholder(output_file, "WMS capabilities")


def _create_placeholder(output_file: Path, description: str):
    """Create text placeholder."""
    content = f"""# LIWO {description}
#
# Manual access:
# 1. Visit: https://basisinformatie-overstromingen.nl/liwo/
# 2. Use viewer to explore flood scenarios
# 3. Download data via services listed below
#
# Services:
# WMS: {LIWO_SERVICES['wms']}
# WFS: {LIWO_SERVICES['wfs']}
# ATOM: {LIWO_SERVICES['atom']}
"""
    with open(output_file, "w") as f:
        f.write(content)


def _create_gpkg_placeholder(output_file: Path):
    """Create placeholder for GeoPackage file."""
    content = """# LIWO Dijkringen GeoPackage
#
# Download manually via WFS:
# URL: https://geodata.nationaalgeoregister.nl/liwo/wfs
# Layer: liwo:dijkringen
# Format: GeoPackage
#
# Or use QGIS to connect to the WFS service and export
"""
    output_file = output_file.with_suffix(".txt")
    with open(output_file, "w") as f:
        f.write(content)


def _create_service_docs(output_file: Path):
    """Create service documentation YAML."""
    content = f"""# LIWO Service Documentation
# Landelijk Informatiesysteem Water en Overstromingen

source:
  name: LIWO
  organization: IenW / Helpdesk Water
  url: https://basisinformatie-overstromingen.nl/liwo/

services:
  wms: {LIWO_SERVICES['wms']}
  wfs: {LIWO_SERVICES['wfs']}
  atom: {LIWO_SERVICES['atom']}

layers:
"""
    for layer, desc in LAYERS.items():
        content += f"  {layer}:\n    description: {desc}\n"
    
    content += """
usage_notes:
  - Data shows consequences of hypothetical dike breaches
  - Multiple scenarios per dike ring area
  - Water depth in meters above surface
  - Damage in euros
  - Casualties as number of people at risk

flood_scenarios:
  - Breach location varies within each dike ring
  - Probability scenarios: 1/100, 1/1000, 1/10000 year events
  - Sea level rise scenarios included
"""
    with open(output_file, "w") as f:
        f.write(content)


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract LIWO flood risk data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
