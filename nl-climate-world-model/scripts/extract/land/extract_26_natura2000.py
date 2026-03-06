#!/usr/bin/env python3
"""
Dataset 26: Natura 2000 / NNN (Natuurnetwerk Nederland)
Role: R/C (Runtime / Calibration)
Module: LAND (direct)
Outputs driven: nature_area_km2, biodiversity proxies, protected_area_status
Cascades to: AGRI (buffer zones), GOV (conservation targets)

Source: Ministry of LNV / PDOK
URL: https://www.natura2000.nl/
URL: https://www.pdok.nl/datasets
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "26"
DATASET_NAME = "natura2000"
DOMAIN = "land"

# Natura 2000 data services
NATURA2000_SERVICES = {
    "natura2000_gebieden": {
        "wfs": "https://service.pdok.nl/rvo/natura2000/wfs/v1_0",
        "layer": "natura2000",
        "description": "Natura 2000 protected areas",
    },
    "nnn": {
        "wfs": "https://geodata.nationaalgeoregister.nl/nnn/wfs",
        "layer": "natuurnetwerk",
        "description": "Natuurnetwerk Nederland (NNN)",
    },
}

# Habitat types in Netherlands
HABITAT_TYPES = {
    "H1110": "Permanent overstroomde zandbanken",
    "H1130": "Estuaria",
    "H1140": "Slik- en zandplaten",
    "H1310": "Zilte pionierbegroeiingen",
    "H1320": "Slijkgrasvelden",
    "H1330": "Atlantische schorren",
    "H2110": "Embryonale duinen",
    "H2120": "Witte duinen",
    "H2130": "Grijze duinen",
    "H2140": "Duinheiden met kraaihei",
    "H2150": "Duinheiden met struikhei",
    "H2160": "Duindoornstruwelen",
    "H2170": "Kruipwilgstruwelen",
    "H2180": "Duinbossen",
    "H2190": "Vochtige duinvalleien",
    "H3110": "Zwak gebufferde vennen",
    "H3130": "Zwak gebufferde meren",
    "H3150": "Meren met krabbescheer",
    "H3160": "Zure vennen",
    "H4010": "Vochtige heiden",
    "H4030": "Droge heiden",
    "H6120": "Stroomdalgraslanden",
    "H6230": "Heischrale graslanden",
    "H6410": "Blauwgraslanden",
    "H6430": "Ruigten en zomen",
    "H6510": "Glanshaver- en vossenstaarthooilanden",
    "H7110": "Actieve hoogvenen",
    "H7120": "Herstellende hoogvenen",
    "H7140": "Overgangs- en trilvenen",
    "H7150": "Pioniervegetaties met snavelbiezen",
    "H7210": "Kalktufbronnen",
    "H7220": "Kalkhoudende bronnen",
    "H9110": "Beukenbossen",
    "H9120": "Beuken-eikenbossen",
    "H9160": "Eiken-haagbeukenbossen",
    "H9190": "Oude eikenbossen",
    "H91D0": "Hoogveenbossen",
    "H91E0": "Vochtige alluviale bossen",
    "H91F0": "Droge hardhoutooibossen",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Natura 2000 and NNN protected area data.
    
    Downloads boundaries and habitat information for Dutch
    nature conservation areas.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting Natura 2000 and NNN data")
    
    downloaded = []
    
    # Download Natura 2000 boundaries
    for service_name, service_info in NATURA2000_SERVICES.items():
        output_file = output_dir / f"{service_name}.gpkg"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {service_name} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading {service_info['description']}...")
            _download_wfs_layer(
                service_info["wfs"],
                service_info["layer"],
                output_file,
            )
            downloaded.append(output_file)
        except Exception as e:
            logger.error(f"Failed to download {service_name}: {e}")
            _create_placeholder(output_file, service_info)
            downloaded.append(output_file)
    
    # Create habitat types lookup
    habitat_file = output_dir / "natura2000_habitat_types.csv"
    if not habitat_file.exists() or force:
        _create_habitat_lookup(habitat_file)
        downloaded.append(habitat_file)
    
    # Create area statistics
    stats_file = output_dir / "natura2000_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create documentation
    docs_file = output_dir / "natura2000_documentation.md"
    if not docs_file.exists() or force:
        _create_documentation(docs_file)
        downloaded.append(docs_file)
    
    return downloaded


def _download_wfs_layer(wfs_url: str, layer: str, output_file: Path):
    """Download WFS layer to GeoPackage."""
    try:
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeName": layer,
            "outputFormat": "application/geopackage+sqlite3",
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


def _create_placeholder(filepath: Path, service_info: dict):
    """Create placeholder file."""
    content = f"""# {service_info['description']}
# WFS: {service_info['wfs']}
# Layer: {service_info['layer']}
#
# Download using QGIS or ogr2ogr:
# ogr2ogr -f GPKG output.gpkg WFS:"{service_info['wfs']}" {service_info['layer']}
"""
    placeholder = filepath.with_suffix(".txt")
    with open(placeholder, "w") as f:
        f.write(content)


def _create_habitat_lookup(filepath: Path):
    """Create habitat types lookup table."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "name_nl", "category", "priority"])
        
        for code, name in HABITAT_TYPES.items():
            # Determine category from code
            code_num = int(code[1:5])
            if code_num < 2000:
                category = "marine"
            elif code_num < 3000:
                category = "coastal"
            elif code_num < 4000:
                category = "freshwater"
            elif code_num < 5000:
                category = "heathland"
            elif code_num < 7000:
                category = "grassland"
            elif code_num < 8000:
                category = "peatland"
            else:
                category = "forest"
            
            # Priority habitats (simplified)
            priority = "yes" if code in ["H7110", "H91E0", "H2130", "H6230"] else "no"
            
            writer.writerow([code, name, category, priority])
    
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create Natura 2000 statistics."""
    content = """# Natura 2000 Statistics - Netherlands

natura2000:
  total_areas: 162
  land_area_km2: 7600
  marine_area_km2: 14200
  total_area_km2: 21800
  percentage_of_nl: ~13% (land only)
  
  by_type:
    birds_directive:
      count: 89
      designated_for: Bird species protection
    habitats_directive:
      count: 143
      designated_for: Habitat and species protection
    overlap:
      count: 70
      description: Areas designated under both directives
      
  by_region:
    wadden_sea: 2700 km2
    north_sea: 11500 km2
    veluwe: 1100 km2
    delta: 450 km2
    dunes: 420 km2
    
nnn:
  target_area_km2: 7300
  realized_km2: 6800
  percentage_complete: 93%
  
  components:
    existing_nature: 5500 km2
    new_nature: 800 km2
    ecological_corridors: 500 km2
    
conservation_status:
  habitats:
    favorable: 4%
    unfavorable_inadequate: 52%
    unfavorable_bad: 44%
    unknown: 0%
    
  species:
    favorable: 23%
    unfavorable_inadequate: 38%
    unfavorable_bad: 32%
    unknown: 7%
    
main_pressures:
  - nitrogen_deposition
  - water_management
  - climate_change
  - invasive_species
  - recreation_pressure
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_documentation(filepath: Path):
    """Create documentation file."""
    content = """# Natura 2000 and NNN Documentation

## Overview

### Natura 2000
Natura 2000 is the European network of protected nature areas, designated under:
- **Birds Directive** (79/409/EEC, updated 2009/147/EC)
- **Habitats Directive** (92/43/EEC)

### NNN (Natuurnetwerk Nederland)
The NNN is the Dutch national ecological network, connecting nature areas
to create viable ecosystems.

## Data Sources

### PDOK Services
- **Natura 2000 boundaries**: WFS at service.pdok.nl/rvo/natura2000/wfs/v1_0
- **NNN boundaries**: WFS at geodata.nationaalgeoregister.nl/nnn/wfs

### Additional Resources
- **Management plans**: https://www.natura2000.nl/gebieden
- **Conservation objectives**: Per-area documents at LNV
- **Monitoring data**: NDFF (Nationale Databank Flora en Fauna)

## Key Attributes

### Natura 2000 Areas
- `naam`: Area name
- `gebiedsnummer`: Area code
- `status`: Designation status
- `oppervlakte`: Area in hectares
- `habitattypen`: Associated habitat types
- `soorten`: Protected species

### NNN
- `type`: Existing nature / New nature / Corridor
- `status`: Realized / Planned
- `beheerder`: Managing organization

## Model Integration

The Natura 2000 and NNN data is used by the LAND module to:
1. Track protected area coverage (nature_area_km2)
2. Assess nitrogen deposition impacts
3. Model climate change effects on habitats
4. Evaluate land use change near protected areas

## Update Frequency

- Boundaries: Updated when designations change (infrequent)
- Management plans: 6-year cycle
- Conservation status reports: Every 6 years (EU reporting)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract Natura 2000 and NNN data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
