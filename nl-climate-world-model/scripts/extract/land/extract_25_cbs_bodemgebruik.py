#!/usr/bin/env python3
"""
Dataset 25: CBS Bodemgebruik (Land Use Statistics)
Role: R/C (Runtime / Calibration)
Module: LAND (direct)
Outputs driven: urban_area_km2, agri_area_km2, nature_area_km2, land_use_change
Cascades to: BUILT, AGRI, ECON, GOV

Source: CBS (Statistics Netherlands)
URL: https://www.cbs.nl/nl-nl/dossier/nederland-regionaal/geografische-data/wijk-en-buurtkaart-2023
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cbs_client import CBSClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "25"
DATASET_NAME = "cbs_bodemgebruik"
DOMAIN = "land"

# CBS Bodemgebruik categories (BBG - Bestand Bodemgebruik)
LAND_USE_CATEGORIES = {
    10: "Verkeersterrein",
    20: "Bebouwd terrein",
    21: "Woonterrein",
    22: "Terrein voor detailhandel en horeca",
    23: "Terrein voor openbare voorzieningen",
    24: "Terrein voor sociaal-culturele voorzieningen",
    25: "Bedrijventerrein",
    30: "Semi-bebouwd terrein",
    31: "Stortplaats",
    32: "Wrakkenopslagplaats",
    33: "Begraafplaats",
    34: "Delfstofwinplaats",
    35: "Bouwterrein",
    36: "Semi-verhard overig terrein",
    40: "Recreatieterrein",
    41: "Park en plantsoen",
    42: "Sportterrein",
    43: "Volkstuin",
    44: "Dagrecreatief terrein",
    45: "Verblijfsrecreatief terrein",
    50: "Agrarisch terrein",
    51: "Terrein voor glastuinbouw",
    52: "Overig agrarisch terrein",
    60: "Bos en open natuurlijk terrein",
    61: "Bos",
    62: "Open droog natuurlijk terrein",
    63: "Open nat natuurlijk terrein",
    70: "Binnenwater",
    71: "IJsselmeer/Markermeer",
    72: "Afgesloten zeearm",
    73: "Rijn en Maas",
    74: "Randmeer",
    75: "Spaarbekken",
    76: "Recreatief binnenwater",
    77: "Binnenwater voor delfstofwinning",
    78: "Vloei- en/of slibveld",
    79: "Overig binnenwater",
    80: "Buitenwater",
    81: "Waddenzee, Eems, Dollard",
    82: "Oosterschelde",
    83: "Westerschelde",
    84: "Noordzee",
}


def extract(
    years: Optional[List[int]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract CBS Bodemgebruik (land use) data.
    
    Downloads land use statistics and spatial data from CBS.
    
    Args:
        years: Years to download (default: 2017, 2020, 2023)
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    years = years or [2017, 2020, 2023]
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting CBS Bodemgebruik for years: {years}")
    
    downloaded = []
    client = CBSClient()
    
    # Download national totals
    for year in years:
        totals_file = output_dir / f"cbs_bodemgebruik_nl_{year}.csv"
        
        if totals_file.exists() and not force:
            logger.info(f"Skipping {year} (already exists)")
            downloaded.append(totals_file)
            continue
        
        try:
            logger.info(f"Downloading land use totals for {year}...")
            df = client.get_land_use(year=year)
            if df is not None:
                df.to_csv(totals_file, index=False)
                downloaded.append(totals_file)
            else:
                _create_placeholder(totals_file, year)
                downloaded.append(totals_file)
        except Exception as e:
            logger.error(f"Failed to download {year}: {e}")
            _create_placeholder(totals_file, year)
            downloaded.append(totals_file)
    
    # Download municipality-level data
    gemeente_file = output_dir / "cbs_bodemgebruik_gemeente_latest.csv"
    if not gemeente_file.exists() or force:
        try:
            logger.info("Downloading municipality-level land use...")
            df = client.get_land_use(level="gemeente")
            if df is not None:
                df.to_csv(gemeente_file, index=False)
                downloaded.append(gemeente_file)
        except Exception as e:
            logger.warning(f"Failed to download gemeente data: {e}")
    
    # Create category lookup table
    categories_file = output_dir / "cbs_bodemgebruik_categories.csv"
    if not categories_file.exists() or force:
        _create_category_lookup(categories_file)
        downloaded.append(categories_file)
    
    # Create documentation
    docs_file = output_dir / "cbs_bodemgebruik_documentation.yaml"
    if not docs_file.exists() or force:
        _create_documentation(docs_file)
        downloaded.append(docs_file)
    
    return downloaded


def _create_placeholder(filepath: Path, year: int):
    """Create placeholder file."""
    content = f"""# CBS Bodemgebruik {year}
# Source: CBS StatLine
# Manual download: https://opendata.cbs.nl/#/CBS/nl/dataset/70262ned
#
category_code,category_name,area_ha,area_km2,percentage
# Data to be filled from CBS
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_category_lookup(filepath: Path):
    """Create category lookup table."""
    import csv
    
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["code", "name", "main_category", "aggregation"])
        
        for code, name in LAND_USE_CATEGORIES.items():
            main_cat = code // 10 * 10
            if code < 20:
                agg = "infrastructure"
            elif code < 30:
                agg = "built"
            elif code < 40:
                agg = "semi_built"
            elif code < 50:
                agg = "recreation"
            elif code < 60:
                agg = "agriculture"
            elif code < 70:
                agg = "nature"
            elif code < 80:
                agg = "inland_water"
            else:
                agg = "sea_water"
            
            writer.writerow([code, name, main_cat, agg])
    
    logger.info(f"Created {filepath}")


def _create_documentation(filepath: Path):
    """Create documentation file."""
    content = """# CBS Bodemgebruik Documentation

overview:
  name: Bestand Bodemgebruik (BBG)
  provider: CBS (Statistics Netherlands)
  description: Land use classification for the Netherlands
  url: https://www.cbs.nl/nl-nl/dossier/nederland-regionaal/geografische-data
  
methodology:
  source_data:
    - TOP10NL topographic map
    - BRP agricultural parcels
    - BAG building register
    - Various administrative sources
  classification: Hierarchical (2-digit codes)
  minimum_mapping_unit: varies by category
  update_frequency: Every 3 years
  
versions:
  BBG2017:
    reference_year: 2017
    release: 2019
  BBG2020:
    reference_year: 2020
    release: 2022
  BBG2023:
    reference_year: 2023
    release: 2024
    
national_totals_2020:
  total_area_km2: 41543
  breakdown:
    infrastructure: 1350
    built_area: 3100
    semi_built: 300
    recreation: 1100
    agriculture: 22500
    nature_forest: 5200
    inland_water: 3700
    sea_water: 4300
    
change_detection:
  available: yes
  periods: [1996-2000, 2000-2003, ..., 2017-2020, 2020-2023]
  key_trends:
    - Urban expansion at expense of agriculture
    - Nature restoration in some areas
    - Infrastructure growth
    
data_access:
  statline:
    url: https://opendata.cbs.nl/#/CBS/nl/dataset/70262ned
    format: CSV, JSON (API)
  spatial:
    url: https://www.pdok.nl/datasets
    layers: cbs_bbg_2020
    format: GeoPackage, WMS/WFS
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract CBS Bodemgebruik data")
    parser.add_argument("--years", nargs="+", type=int)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(years=args.years, output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
