#!/usr/bin/env python3
"""
Dataset 24: DIVA-GIS Coastline / Global Administrative Areas
Role: R/C (Runtime / Calibration)
Module: SEA, FLOODDEF (direct)
Outputs driven: Coastal exposure analysis, administrative boundaries
Cascades to: GOV, ECON

Source: DIVA-GIS / GADM
URL: https://www.diva-gis.org/
URL: https://gadm.org/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.downloader import download_file
from ..utils.paths import get_raw_path, ensure_dir
from ..utils.validators import validate_download

logger = logging.getLogger(__name__)

DATASET_ID = "24"
DATASET_NAME = "diva_gis_coastline"
DOMAIN = "water"

# GADM Netherlands administrative boundaries
GADM_DOWNLOADS = {
    "gadm_nl_0": {
        "url": "https://geodata.ucdavis.edu/gadm/gadm4.1/gpkg/gadm41_NLD.gpkg",
        "description": "GADM Netherlands - all levels (GeoPackage)",
    },
    "gadm_nl_shp": {
        "url": "https://geodata.ucdavis.edu/gadm/gadm4.1/shp/gadm41_NLD_shp.zip",
        "description": "GADM Netherlands - Shapefile format",
    },
}

# Natural Earth coastline data
NATURAL_EARTH = {
    "coastline_10m": {
        "url": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_coastline.zip",
        "description": "Natural Earth 10m coastline",
    },
    "land_10m": {
        "url": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_land.zip",
        "description": "Natural Earth 10m land polygons",
    },
    "ocean_10m": {
        "url": "https://naciscdn.org/naturalearth/10m/physical/ne_10m_ocean.zip",
        "description": "Natural Earth 10m ocean polygons",
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract coastline and administrative boundary data.
    
    Downloads GADM administrative boundaries and Natural Earth
    coastline data for coastal exposure analysis.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting coastline and administrative boundary data")
    
    downloaded = []
    
    # Download GADM Netherlands
    for key, info in GADM_DOWNLOADS.items():
        filename = info["url"].split("/")[-1]
        output_file = output_dir / filename
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {key} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading {info['description']}...")
            download_file(info["url"], output_file)
            
            if validate_download(output_file, min_size_bytes=10000):
                downloaded.append(output_file)
        except Exception as e:
            logger.error(f"Failed to download {key}: {e}")
            _create_placeholder(output_file, info)
            downloaded.append(output_file)
    
    # Download Natural Earth data
    for key, info in NATURAL_EARTH.items():
        filename = info["url"].split("/")[-1]
        output_file = output_dir / filename
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {key} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading {info['description']}...")
            download_file(info["url"], output_file)
            
            if validate_download(output_file, min_size_bytes=1000):
                downloaded.append(output_file)
        except Exception as e:
            logger.error(f"Failed to download {key}: {e}")
            _create_placeholder(output_file, info)
    
    # Create Dutch coastline documentation
    docs_file = output_dir / "dutch_coastline_info.yaml"
    if not docs_file.exists() or force:
        _create_coastline_docs(docs_file)
        downloaded.append(docs_file)
    
    # Create administrative levels documentation
    admin_file = output_dir / "nl_administrative_levels.yaml"
    if not admin_file.exists() or force:
        _create_admin_docs(admin_file)
        downloaded.append(admin_file)
    
    return downloaded


def _create_placeholder(filepath: Path, info: dict):
    """Create placeholder file."""
    content = f"""# Download placeholder
# URL: {info['url']}
# Description: {info['description']}
#
# Manual download required if automatic download failed.
"""
    placeholder = filepath.with_suffix(".txt")
    with open(placeholder, "w") as f:
        f.write(content)


def _create_coastline_docs(filepath: Path):
    """Create Dutch coastline documentation."""
    content = """# Dutch Coastline Information

overview:
  total_coastline_km: 451
  north_sea_coast_km: 350
  wadden_islands_km: 160
  zeeland_delta_km: 280
  
coastal_types:
  sandy_coast:
    length_km: 250
    regions: [Noord-Holland, Zuid-Holland]
    defense: Dune reinforcement, sand nourishment
    
  dike_coast:
    length_km: 180
    regions: [Zeeland, Friesland, Groningen]
    defense: Primary sea dikes
    
  barrier_islands:
    count: 5
    names: [Texel, Vlieland, Terschelling, Ameland, Schiermonnikoog]
    defense: Natural dunes + local reinforcement
    
  delta_coast:
    length_km: 280
    structures: [Oosterscheldekering, Maeslantkering, Haringvlietdam]
    defense: Delta Works
    
sea_level_exposure:
  below_sea_level_km2: 8500
  below_storm_surge_km2: 17000
  population_below_sea_level: 4000000
  
data_sources:
  coastline_geometry:
    - PDOK TOP10NL
    - Natural Earth 10m
    - OpenStreetMap coastline
    
  administrative:
    - GADM (global)
    - CBS Gebiedsindelingen
    - Kadaster administrative boundaries
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_admin_docs(filepath: Path):
    """Create administrative levels documentation."""
    content = """# Netherlands Administrative Levels

gadm_levels:
  level_0:
    name: Country
    count: 1
    example: Netherlands
    
  level_1:
    name: Province (Provincie)
    count: 12
    examples:
      - Drenthe
      - Flevoland
      - Friesland
      - Gelderland
      - Groningen
      - Limburg
      - Noord-Brabant
      - Noord-Holland
      - Overijssel
      - Utrecht
      - Zeeland
      - Zuid-Holland
      
  level_2:
    name: Municipality (Gemeente)
    count: 342  # As of 2024, changes annually
    examples:
      - Amsterdam
      - Rotterdam
      - Den Haag
      - Utrecht
      
cbs_classifications:
  corop_regions:
    count: 40
    description: Regional economic units
    
  labour_regions:
    count: 35
    description: Labour market regions
    
  ggd_regions:
    count: 25
    description: Public health regions
    
  veiligheidsregios:
    count: 25
    description: Safety regions (emergency management)
    
  waterschappen:
    count: 21
    description: Water boards (water management)

data_sources:
  gadm: https://gadm.org/download_country.html
  cbs: https://www.cbs.nl/nl-nl/dossier/nederland-regionaal/geografische-data
  pdok: https://www.pdok.nl/datasets
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract coastline and admin boundary data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
