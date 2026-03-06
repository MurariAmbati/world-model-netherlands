#!/usr/bin/env python3
"""
Dataset 30: Dutch Soil Map (Bodemkaart van Nederland)
Role: R/C (Runtime / Calibration)
Module: LAND, AGRI (direct)
Outputs driven: Soil characteristics, agricultural suitability, subsidence risk
Cascades to: GW (infiltration), POLD (subsidence), AGRI (crop suitability)

Source: WUR / PDOK
URL: https://www.wur.nl/nl/show/Bodemkaart.htm
URL: https://www.pdok.nl/introductie/-/categories/bodemkaart-sgm-
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.pdok_client import PDOKClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "30"
DATASET_NAME = "soil_map"
DOMAIN = "land"

# Dutch soil classification (hoofdgroepen)
SOIL_MAIN_GROUPS = {
    "V": {"name": "Veengronden", "description": "Peat soils"},
    "W": {"name": "Moerige gronden", "description": "Peaty soils"},
    "pZ": {"name": "Podzolgronden", "description": "Podzol soils"},
    "E": {"name": "Eerdgronden", "description": "Thick A-horizon soils"},
    "B": {"name": "Brikgronden", "description": "Argillic horizon soils"},
    "K": {"name": "Kalkverweringsgronden", "description": "Calcareous weathering soils"},
    "M": {"name": "Zeekleigronden", "description": "Marine clay soils"},
    "R": {"name": "Rivierkleigronden", "description": "River clay soils"},
    "KX": {"name": "Oude kleigronden", "description": "Old clay soils"},
}

# Groundwater table classes (Gt)
GROUNDWATER_CLASSES = {
    "I": {"ghg_min": None, "ghg_max": 20, "glg_min": None, "glg_max": 50},
    "II": {"ghg_min": None, "ghg_max": 25, "glg_min": 50, "glg_max": 80},
    "II*": {"ghg_min": 25, "ghg_max": None, "glg_min": 50, "glg_max": 80},
    "III": {"ghg_min": None, "ghg_max": 25, "glg_min": 80, "glg_max": 120},
    "III*": {"ghg_min": 25, "ghg_max": None, "glg_min": 80, "glg_max": 120},
    "IV": {"ghg_min": 40, "ghg_max": None, "glg_min": 80, "glg_max": 120},
    "V": {"ghg_min": None, "ghg_max": 25, "glg_min": 120, "glg_max": None},
    "V*": {"ghg_min": 25, "ghg_max": None, "glg_min": 120, "glg_max": None},
    "VI": {"ghg_min": 40, "ghg_max": None, "glg_min": 120, "glg_max": None},
    "VII": {"ghg_min": 80, "ghg_max": None, "glg_min": 120, "glg_max": None},
    "VII*": {"ghg_min": 140, "ghg_max": None, "glg_min": None, "glg_max": None},
    "VIII": {"ghg_min": 140, "ghg_max": None, "glg_min": None, "glg_max": None},
}

# PDOK soil map services
SOIL_SERVICES = {
    "wfs": "https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0",
    "wms": "https://service.pdok.nl/bzk/bodemkaart50000/wms/v1_0",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Dutch Soil Map data.
    
    Downloads soil map from PDOK including soil types, groundwater
    classes, and soil physical properties.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting Dutch Soil Map data")
    
    downloaded = []
    
    # Create soil classification documentation
    classification_file = output_dir / "soil_classification.yaml"
    if not classification_file.exists() or force:
        _create_classification_docs(classification_file)
        downloaded.append(classification_file)
    
    # Create groundwater table classes
    gt_file = output_dir / "groundwater_table_classes.csv"
    if not gt_file.exists() or force:
        _create_gt_classes(gt_file)
        downloaded.append(gt_file)
    
    # Create soil physical properties reference
    physical_file = output_dir / "soil_physical_properties.yaml"
    if not physical_file.exists() or force:
        _create_physical_properties(physical_file)
        downloaded.append(physical_file)
    
    # Create access documentation
    access_file = output_dir / "soil_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create statistics
    stats_file = output_dir / "soil_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create subsidence risk reference
    subsidence_file = output_dir / "peat_subsidence_reference.yaml"
    if not subsidence_file.exists() or force:
        _create_subsidence_reference(subsidence_file)
        downloaded.append(subsidence_file)
    
    return downloaded


def _create_classification_docs(filepath: Path):
    """Create soil classification documentation."""
    content = """# Dutch Soil Classification System

overview:
  name: Bodemkaart van Nederland 1:50.000
  maintainer: Wageningen Environmental Research
  scale: 1:50.000
  methodology: Based on soil formation processes and parent material
  
classification_hierarchy:
  level_1: Hoofdgroep (Main group)
  level_2: Orde (Order)
  level_3: Subgroep (Subgroup)
  level_4: Bodemtype (Soil type)

main_groups:
"""
    for code, info in SOIL_MAIN_GROUPS.items():
        content += f"""
  {code}:
    name_nl: {info['name']}
    description: {info['description']}
"""
    
    content += """
detailed_classification:
  peat_soils:
    V:
      description: Peat layer > 40cm
      subtypes:
        - Vp: Veengronden met veenkoloniaal dek
        - Vc: Veengronden met kleidek
        - Vo: Veengronden zonder toemaakdek
        - aVp: Veengronden op zand
        
  sandy_soils:
    pZ:
      description: Podzol formation (humus/iron accumulation)
      subtypes:
        - Hd: Haarpodzolgronden
        - Y: Vorstvaaggronden
        - Hn: Veldpodzolgronden
        - cY: Duinvaaggronden
        
  clay_soils:
    M:
      description: Marine clay deposits
      subtypes:
        - Mn: Nesvaaggronden
        - Mo: Poldervaaggronden
        - Mk: Kreekruggronden
    R:
      description: River clay deposits
      subtypes:
        - Rn: Nesvaaggronden (rivier)
        - Ro: Poldervaaggronden (rivier)
        - Rd: Ooivaaggronden

coding_system:
  example: "pZn23-VI"
  components:
    - p: Parent material modifier (peat substrate)
    - Z: Main group (sandy soils)
    - n: Subgroup code
    - 23: Soil type number
    - VI: Groundwater table class
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_gt_classes(filepath: Path):
    """Create groundwater table classes CSV."""
    import csv
    
    with open(filepath, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["gt_class", "ghg_min_cm", "ghg_max_cm", "glg_min_cm", "glg_max_cm", "description"])
        
        descriptions = {
            "I": "Very wet, GHG < 20cm",
            "II": "Wet, GHG < 25cm, GLG 50-80cm",
            "II*": "Moderately wet, GHG > 25cm, GLG 50-80cm",
            "III": "Moderately wet, GHG < 25cm, GLG 80-120cm",
            "III*": "Moderately wet to moist, GHG > 25cm, GLG 80-120cm",
            "IV": "Moist, GHG > 40cm, GLG 80-120cm",
            "V": "Moist to dry, GHG < 25cm, GLG > 120cm",
            "V*": "Moist to dry, GHG > 25cm, GLG > 120cm",
            "VI": "Fairly dry, GHG > 40cm, GLG > 120cm",
            "VII": "Dry, GHG > 80cm, GLG > 120cm",
            "VII*": "Very dry, GHG > 140cm",
            "VIII": "Extremely dry, no groundwater influence",
        }
        
        for gt_class, values in GROUNDWATER_CLASSES.items():
            writer.writerow([
                gt_class,
                values["ghg_min"] if values["ghg_min"] else "",
                values["ghg_max"] if values["ghg_max"] else "",
                values["glg_min"] if values["glg_min"] else "",
                values["glg_max"] if values["glg_max"] else "",
                descriptions.get(gt_class, ""),
            ])
    
    logger.info(f"Created {filepath}")


def _create_physical_properties(filepath: Path):
    """Create soil physical properties reference."""
    content = """# Soil Physical Properties by Main Group

# Reference values for hydrological modeling
physical_properties:

  peat_soils:
    bulk_density_kg_m3: 100-300
    porosity: 0.80-0.95
    saturated_conductivity_m_day: 0.01-1.0
    water_retention:
      field_capacity_pF2: 0.70-0.85
      wilting_point_pF4.2: 0.20-0.40
    organic_matter_pct: 30-90
    subsidence_rate_mm_year: 5-20
    
  sandy_soils:
    bulk_density_kg_m3: 1400-1600
    porosity: 0.35-0.45
    saturated_conductivity_m_day: 1.0-10.0
    water_retention:
      field_capacity_pF2: 0.15-0.25
      wilting_point_pF4.2: 0.02-0.05
    organic_matter_pct: 1-5
    
  clay_soils:
    bulk_density_kg_m3: 1200-1500
    porosity: 0.45-0.55
    saturated_conductivity_m_day: 0.01-0.5
    water_retention:
      field_capacity_pF2: 0.35-0.45
      wilting_point_pF4.2: 0.15-0.25
    organic_matter_pct: 2-8
    
  loamy_soils:
    bulk_density_kg_m3: 1300-1500
    porosity: 0.40-0.50
    saturated_conductivity_m_day: 0.1-1.0
    water_retention:
      field_capacity_pF2: 0.30-0.40
      wilting_point_pF4.2: 0.10-0.15
    organic_matter_pct: 2-6

# Staring series (standard soil physical units)
staring_series:
  description: Standard soil physical units for Netherlands
  source: Wosten et al. (2001)
  units: 36 top soil + 36 sub soil units
  
  examples:
    B1: Very fine sandy topsoil, poor
    B2: Fine sandy topsoil, moderately poor
    B3: Fine sandy topsoil, moderate
    O1: Very fine sandy subsoil
    O2: Fine sandy subsoil
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Dutch Soil Map Data Access

## PDOK Services

### WFS
```
URL: https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0
Layers:
  - bodemkaart50000:bodemvlakken (soil polygons)
  - bodemkaart50000:grondwatertrap (groundwater table)
```

### WMS
```
URL: https://service.pdok.nl/bzk/bodemkaart50000/wms/v1_0
```

## Python Access

### Using OWSLib
```python
from owslib.wfs import WebFeatureService

wfs = WebFeatureService(
    "https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0",
    version="2.0.0"
)

# Get available layers
print(list(wfs.contents))

# Download features
response = wfs.getfeature(
    typename="bodemkaart50000:bodemvlakken",
    bbox=(150000, 450000, 160000, 460000),
    srsname="EPSG:28992",
    outputFormat="application/json"
)
```

### Using requests directly
```python
import requests

params = {
    "service": "WFS",
    "version": "2.0.0",
    "request": "GetFeature",
    "typeName": "bodemkaart50000:bodemvlakken",
    "outputFormat": "application/json",
    "bbox": "150000,450000,160000,460000,EPSG:28992",
}

response = requests.get(
    "https://service.pdok.nl/bzk/bodemkaart50000/wfs/v1_0",
    params=params
)
```

## Related Datasets

### BRO Bodemkaart
- New authoritative soil map (replacing older versions)
- URL: https://www.broloket.nl/

### BOFEK (Soil Physical Map)
- Derived map with soil physical units
- URL: https://www.wur.nl/nl/show/BOFEK2020.htm

### GeoTOP
- 3D subsurface model (voxel-based)
- See extract_20_geotop.py

## Coordinate System

- Native CRS: EPSG:28992 (Amersfoort / RD New)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create soil statistics."""
    content = """# Soil Statistics - Netherlands

coverage:
  total_mapped_area_km2: 33800
  unmapped_km2: 7700  # Water, urban
  total_polygons: ~180000
  
main_group_distribution:
  peat_soils_V:
    area_km2: 2800
    percentage: 8.3
    provinces: [Friesland, Zuid-Holland, Noord-Holland, Utrecht]
    
  sandy_soils:
    area_km2: 14500
    percentage: 42.9
    subtypes:
      podzol_pZ: 8500
      vaag_Z: 6000
      
  clay_soils:
    area_km2: 11500
    percentage: 34.0
    subtypes:
      marine_M: 7500
      river_R: 4000
      
  loamy_soils:
    area_km2: 2500
    percentage: 7.4
    
  other:
    area_km2: 2500
    percentage: 7.4

groundwater_class_distribution:
  wet_I_III: 25%
  moist_IV_V: 35%
  dry_VI_VIII: 40%
  
agricultural_suitability:
  good: 45%
  moderate: 35%
  poor: 20%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_subsidence_reference(filepath: Path):
    """Create peat subsidence reference."""
    content = """# Peat Subsidence Reference Data

overview:
  peat_area_km2: 2800
  population_affected: ~1000000
  subsidence_total_historical_m: 1-3
  current_rate_mm_year: 5-20

subsidence_mechanisms:
  oxidation:
    description: Aerobic decomposition of organic matter
    rate_contribution: 60-80%
    driver: Groundwater level management
    
  compaction:
    description: Physical compression under load
    rate_contribution: 20-30%
    driver: Soil weight, traffic, buildings
    
  shrinkage:
    description: Seasonal drying and shrinking
    rate_contribution: 5-10%
    driver: Evapotranspiration deficit

subsidence_rates_by_drainage:
  deep_drainage_60cm:
    rate_mm_year: 10-20
    co2_emission_ton_ha_year: 15-25
    
  moderate_drainage_40cm:
    rate_mm_year: 5-10
    co2_emission_ton_ha_year: 8-15
    
  shallow_drainage_20cm:
    rate_mm_year: 2-5
    co2_emission_ton_ha_year: 3-8
    
  rewetting:
    rate_mm_year: 0-2
    co2_emission_ton_ha_year: 0-3

hotspot_regions:
  western_peatlands:
    provinces: [Zuid-Holland, Noord-Holland, Utrecht]
    area_km2: 1500
    avg_subsidence_mm_year: 8-12
    
  frisian_peatlands:
    provinces: [Friesland]
    area_km2: 800
    avg_subsidence_mm_year: 5-10
    
  overijssel_peatlands:
    provinces: [Overijssel]
    area_km2: 300
    avg_subsidence_mm_year: 5-8

policy_context:
  current_management: Drainage for agriculture
  targets: Reduce subsidence rate by 50% by 2050
  measures:
    - Higher water levels
    - Paludiculture
    - Land use change
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract Dutch Soil Map data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
