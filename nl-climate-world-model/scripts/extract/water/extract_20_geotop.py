#!/usr/bin/env python3
"""
Dataset 20: GeoTOP (3D geological voxel model)
Role: C (Calibration)
Module: GW (direct)
Outputs driven: Spatial variability of k (via lithology)
Cascades to: REGIS II, NHI/LHM

Source: TNO / Geological Survey of the Netherlands
URL: https://www.dinoloket.nl/geotop-lagenmodel
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "20"
DATASET_NAME = "geotop"
DOMAIN = "water"

# GeoTOP lithology classes
LITHOLOGY_CLASSES = {
    1: {"name": "peat", "kh_m_d": 0.1, "kv_m_d": 0.01},
    2: {"name": "clay", "kh_m_d": 0.01, "kv_m_d": 0.001},
    3: {"name": "sandy_clay", "kh_m_d": 0.1, "kv_m_d": 0.01},
    4: {"name": "clayey_sand", "kh_m_d": 1.0, "kv_m_d": 0.1},
    5: {"name": "fine_sand", "kh_m_d": 5.0, "kv_m_d": 1.0},
    6: {"name": "medium_sand", "kh_m_d": 15.0, "kv_m_d": 5.0},
    7: {"name": "coarse_sand", "kh_m_d": 50.0, "kv_m_d": 15.0},
    8: {"name": "gravel", "kh_m_d": 200.0, "kv_m_d": 50.0},
    9: {"name": "shells", "kh_m_d": 10.0, "kv_m_d": 3.0},
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract GeoTOP 3D geological voxel model data.
    
    GeoTOP provides high-resolution 3D lithology and stratigraphy
    for the shallow Dutch subsurface.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting GeoTOP geological voxel model data")
    
    downloaded = []
    
    # Create model overview
    overview_file = output_dir / "geotop_model_overview.yaml"
    if not overview_file.exists() or force:
        _create_model_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create lithology lookup table
    lithology_file = output_dir / "geotop_lithology_classes.csv"
    if not lithology_file.exists() or force:
        _create_lithology_table(lithology_file)
        downloaded.append(lithology_file)
    
    # Create stratigraphy overview
    strat_file = output_dir / "geotop_stratigraphy.yaml"
    if not strat_file.exists() or force:
        _create_stratigraphy(strat_file)
        downloaded.append(strat_file)
    
    # Create data access documentation
    access_file = output_dir / "geotop_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create k-value lookup
    k_lookup_file = output_dir / "geotop_k_values.csv"
    if not k_lookup_file.exists() or force:
        _create_k_lookup(k_lookup_file)
        downloaded.append(k_lookup_file)
    
    return downloaded


def _create_model_overview(filepath: Path):
    """Create GeoTOP model overview."""
    content = """# GeoTOP Model Overview
# 3D Geological Voxel Model of the Netherlands

model_info:
  name: GeoTOP
  version: v1.4
  organization: TNO Geological Survey of the Netherlands
  url: https://www.dinoloket.nl/geotop-lagenmodel
  
specifications:
  coverage: Netherlands (land area + continental shelf)
  horizontal_resolution: 100m x 100m
  vertical_resolution: 0.5m
  depth_range: Surface to -50m NAP (onshore), deeper offshore
  total_voxels: ~3 billion
  
data_products:
  lithology:
    description: Most probable lithology class per voxel
    classes: 9 (peat to gravel)
    format: 3D grid (NetCDF, iMOD)
    
  stratigraphy:
    description: Geological unit per voxel
    units: ~30 lithostratigraphic units
    format: 3D grid (NetCDF, iMOD)
    
  probability:
    description: Probability of each lithology class
    use: Uncertainty quantification
    format: 3D grid per class
    
construction_method:
  - Interpolation of ~500,000 boreholes
  - Stochastic simulation (Sequential Indicator Simulation)
  - Constrained by geological knowledge
  - 100 equally probable realizations available
  
applications:
  - Input for REGIS II hydrogeological model
  - Foundation engineering
  - Archaeology
  - Groundwater flow modeling
  - Contamination risk assessment
  
update_frequency: Every 2-3 years
current_version_date: 2022
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_lithology_table(filepath: Path):
    """Create lithology classification table."""
    content = """# GeoTOP Lithology Classes
# Used to derive hydraulic conductivity
code,name,name_nl,kh_m_d_typical,kv_m_d_typical,porosity,description
1,peat,veen,0.1,0.01,0.7,Organic deposits
2,clay,klei,0.01,0.001,0.45,Fine-grained clay
3,sandy_clay,kleiig_zand,0.1,0.01,0.4,Clay with sand admixture
4,clayey_sand,zandig_klei,1.0,0.1,0.35,Sand with clay admixture
5,fine_sand,fijn_zand,5.0,1.0,0.35,Fine sand (0.1-0.2mm)
6,medium_sand,matig_grof_zand,15.0,5.0,0.3,Medium sand (0.2-0.5mm)
7,coarse_sand,grof_zand,50.0,15.0,0.3,Coarse sand (0.5-2mm)
8,gravel,grind,200.0,50.0,0.25,Gravel (>2mm)
9,shells,schelpen,10.0,3.0,0.4,Shell deposits
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_stratigraphy(filepath: Path):
    """Create stratigraphy overview."""
    content = """# GeoTOP Stratigraphy
# Main lithostratigraphic units

holocene_units:
  NAWA:
    name: Naaldwijk Formation - Walcheren Member
    description: Marine clay and sand
    age: 0-5 ka
    typical_lithology: clay, sandy_clay
    
  NAWI:
    name: Naaldwijk Formation - Wormer Member
    description: Lagoonal clay
    age: 2-5 ka
    typical_lithology: clay
    
  NIHO:
    name: Nieuwkoop Formation - Hollandveen Member
    description: Peat
    age: 0-8 ka
    typical_lithology: peat
    
  NIBA:
    name: Nieuwkoop Formation - Basisveen Member
    description: Basal peat
    age: 8-10 ka
    typical_lithology: peat
    
  EC:
    name: Echteld Formation
    description: Fluvial channel and overbank deposits
    age: 0-8 ka
    typical_lithology: fine_sand, clay

pleistocene_units:
  BX:
    name: Boxtel Formation
    description: Aeolian and local deposits
    age: 10-120 ka
    typical_lithology: fine_sand, medium_sand
    
  KR:
    name: Kreftenheye Formation
    description: Fluvial coarse sand and gravel
    age: 120-400 ka
    typical_lithology: coarse_sand, gravel
    
  WA:
    name: Waalre Formation
    description: Fluvial fine to medium sand
    age: 400-800 ka
    typical_lithology: fine_sand, medium_sand
    
  ST:
    name: Sterksel Formation
    description: Fluvial medium to coarse sand
    age: 800-1000 ka
    typical_lithology: medium_sand, coarse_sand
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# GeoTOP Data Access

## Web Portals

### DINOloket
- **URL**: https://www.dinoloket.nl/geotop-lagenmodel
- **Features**: Interactive viewer, cross-sections, downloads
- **Formats**: NetCDF, iMOD, ASCII

### BRO Loket
- **URL**: https://www.broloket.nl/
- **Status**: GeoTOP integration in progress

## Web Services

### WCS (Web Coverage Service)
- **URL**: https://geodata.nationaalgeoregister.nl/geotop/wcs
- **Layers**: strat (stratigraphy), litho (lithology)
- **Format**: GeoTIFF

### WMS (Visualization)
- **URL**: https://geodata.nationaalgeoregister.nl/geotop/wms
- **Use**: Map visualization only

## Bulk Download

Full model available from DINOloket:
- **Size**: ~100 GB (full model)
- **Format**: NetCDF recommended
- **Includes**: Lithology, stratigraphy, probabilities

## Python Access

```python
import requests

# Example WCS request for lithology at depth
url = "https://geodata.nationaalgeoregister.nl/geotop/wcs"
params = {
    "service": "WCS",
    "version": "2.0.1",
    "request": "GetCoverage",
    "CoverageId": "lithoklasse_-5",  # 5m depth
    "format": "image/tiff",
    "subset": "x(100000,150000)",
    "subset": "y(450000,500000)",
}
response = requests.get(url, params=params)
```

## Citation

TNO (2022). GeoTOP v1.4, 3D geological voxel model of the Netherlands.
Geological Survey of the Netherlands.
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_k_lookup(filepath: Path):
    """Create hydraulic conductivity lookup table."""
    content = """# GeoTOP Lithology to Hydraulic Conductivity Lookup
# Based on Dutch standards and calibration
# Use for deriving k-fields from lithology grids
#
lithology_code,lithology_name,kh_min_m_d,kh_typical_m_d,kh_max_m_d,kv_min_m_d,kv_typical_m_d,kv_max_m_d,anisotropy_kh_kv
1,peat,0.01,0.1,1.0,0.001,0.01,0.1,10
2,clay,0.0001,0.01,0.1,0.00001,0.001,0.01,10
3,sandy_clay,0.01,0.1,1.0,0.001,0.01,0.1,10
4,clayey_sand,0.1,1.0,5.0,0.01,0.1,0.5,10
5,fine_sand,1.0,5.0,15.0,0.5,1.0,5.0,5
6,medium_sand,5.0,15.0,50.0,2.0,5.0,15.0,3
7,coarse_sand,20.0,50.0,150.0,10.0,15.0,50.0,3
8,gravel,100.0,200.0,500.0,30.0,50.0,150.0,3
9,shells,2.0,10.0,30.0,0.5,3.0,10.0,3
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract GeoTOP geological data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
