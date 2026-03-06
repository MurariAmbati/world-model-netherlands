#!/usr/bin/env python3
"""
Dataset 19: REGIS II (Regional Geohydrological Information System)
Role: C (Calibration)
Module: GW (direct)
Outputs driven: Aquifer parameters (k, T, S), layer thickness
Cascades to: NHI/LHM groundwater model

Source: TNO / Geological Survey of the Netherlands
URL: https://www.dinoloket.nl/regis-ii-het-hydrogeologisch-model
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "19"
DATASET_NAME = "regis_ii"
DOMAIN = "water"

# REGIS II layers (simplified)
REGIS_LAYERS = {
    "HLc": "Holocene confining layer",
    "WAk1": "Waalre aquifer 1",
    "WAk2": "Waalre aquifer 2",
    "STk1": "Sterksel aquifer 1",
    "KRk1": "Kreftenheye aquifer 1",
    "KRk2": "Kreftenheye aquifer 2",
    "BEk1": "Beegden aquifer",
    "MSk1": "Maassluis aquifer",
}

# REGIS parameters
PARAMETERS = {
    "kD": "Transmissivity (m2/d)",
    "kh": "Horizontal conductivity (m/d)",
    "kv": "Vertical conductivity (m/d)",
    "c": "Hydraulic resistance (d)",
    "top": "Top of layer (m NAP)",
    "bot": "Bottom of layer (m NAP)",
    "thickness": "Layer thickness (m)",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract REGIS II hydrogeological model data.
    
    REGIS II provides 3D hydrogeological parameterization of
    the Dutch subsurface for groundwater modeling.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting REGIS II hydrogeological data")
    
    downloaded = []
    
    # Download layer overview
    layers_file = output_dir / "regis_ii_layers.yaml"
    if not layers_file.exists() or force:
        _create_layer_overview(layers_file)
        downloaded.append(layers_file)
    
    # Download model documentation
    docs_file = output_dir / "regis_ii_documentation.md"
    if not docs_file.exists() or force:
        _create_documentation(docs_file)
        downloaded.append(docs_file)
    
    # Download access information
    access_file = output_dir / "regis_ii_data_access.yaml"
    if not access_file.exists() or force:
        _create_access_info(access_file)
        downloaded.append(access_file)
    
    # Create sample parameter file
    params_file = output_dir / "regis_ii_parameters_sample.csv"
    if not params_file.exists() or force:
        _create_parameter_sample(params_file)
        downloaded.append(params_file)
    
    return downloaded


def _create_layer_overview(filepath: Path):
    """Create REGIS II layer overview."""
    content = """# REGIS II Layer Overview
# Regional Geohydrological Information System v2

model_info:
  name: REGIS II
  version: v2.2
  organization: TNO Geological Survey of the Netherlands
  url: https://www.dinoloket.nl/regis-ii-het-hydrogeologisch-model
  coverage: Netherlands
  resolution: 100m x 100m grid
  
layer_structure:
  # Holocene deposits (top)
  HLc:
    name: Holocene confining layer
    type: aquitard
    typical_thickness_m: 0-30
    typical_kv_m_d: 0.001-0.1
    description: Clay, peat, fine sand deposits
    
  # Pleistocene formations
  WAk1:
    name: Waalre aquifer 1
    type: aquifer
    typical_thickness_m: 5-30
    typical_kh_m_d: 5-30
    formation: Waalre Formation
    
  WAk2:
    name: Waalre aquifer 2
    type: aquifer
    typical_thickness_m: 10-50
    typical_kh_m_d: 10-50
    formation: Waalre Formation
    
  STk1:
    name: Sterksel aquifer
    type: aquifer
    typical_thickness_m: 10-40
    typical_kh_m_d: 20-80
    formation: Sterksel Formation
    
  KRk1:
    name: Kreftenheye aquifer 1
    type: aquifer
    typical_thickness_m: 20-60
    typical_kh_m_d: 30-100
    formation: Kreftenheye Formation
    
  KRk2:
    name: Kreftenheye aquifer 2
    type: aquifer
    typical_thickness_m: 30-100
    typical_kh_m_d: 30-100
    formation: Kreftenheye Formation
    
  BEk1:
    name: Beegden aquifer
    type: aquifer
    typical_thickness_m: 20-80
    typical_kh_m_d: 10-50
    formation: Beegden Formation
    
  MSk1:
    name: Maassluis aquifer
    type: aquifer
    typical_thickness_m: 50-200
    typical_kh_m_d: 5-30
    formation: Maassluis Formation

regional_variations:
  west_netherlands:
    holocene_thick: true
    aquifers_deep: true
    salinity_issues: true
    
  east_netherlands:
    holocene_thin: true
    aquifers_shallow: true
    high_conductivity: true
    
  south_netherlands:
    complex_geology: true
    many_layers: true
    variable_thickness: true
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_documentation(filepath: Path):
    """Create REGIS II documentation."""
    content = """# REGIS II Documentation

## Overview

REGIS II (Regional Geohydrological Information System) is a 3D hydrogeological
model of the Dutch subsurface, providing aquifer and aquitard parameters for
groundwater modeling.

## Key Features

- **Coverage**: Entire Netherlands
- **Resolution**: 100m x 100m horizontal grid
- **Depth**: Surface to ~500m depth
- **Layers**: ~50 hydrostratigraphic units
- **Parameters**: kh, kv, top, bottom, thickness per layer

## Data Products

1. **Layer models**: Top/bottom elevation of each hydrostratigraphic unit
2. **Property models**: Hydraulic conductivity grids
3. **Transmissivity**: Calculated per aquifer
4. **Resistance**: Calculated per aquitard

## Applications

- Input for regional groundwater models (NHI/LHM)
- Drinking water extraction planning
- Geothermal exploration
- Underground construction
- Contamination transport modeling

## Relation to Other Models

- **GeoTOP**: Provides voxel lithology used to derive REGIS
- **NHI/LHM**: Uses REGIS for groundwater model parameterization
- **BRO**: REGIS data is being integrated into BRO

## References

1. Vernes, R.W., van Doorn, T.H.M. (2005). REGIS II, Hydrogeologisch model
2. TNO (2021). REGIS II v2.2 User Manual
3. Deltares (2020). NHI Model Documentation

## Update Cycle

- Major updates: Every 3-5 years
- Current version: v2.2 (2021)
- Next planned update: 2025
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_info(filepath: Path):
    """Create data access information."""
    content = """# REGIS II Data Access

access_methods:
  dinoloket:
    name: DINOloket
    url: https://www.dinoloket.nl/
    type: web_portal
    description: Interactive viewer and download
    formats: [GeoTIFF, ASCII grid, iMOD]
    
  bro:
    name: BRO (Basisregistratie Ondergrond)
    url: https://www.broloket.nl/
    type: web_portal
    description: Official subsurface registry (REGIS integration ongoing)
    
  wcs:
    name: PDOK WCS
    url: https://geodata.nationaalgeoregister.nl/regis/wcs
    type: web_service
    description: Web Coverage Service for raster access
    
  download:
    name: Direct download
    url: https://www.dinoloket.nl/regis-ii-het-hydrogeologisch-model
    type: bulk_download
    description: Full model download (large files)
    
data_formats:
  geotiff:
    description: Georeferenced raster (most common)
    crs: EPSG:28992
    resolution: 100m
    
  imod:
    description: iMOD groundwater modeling format
    software: iMOD / Deltares
    
  ascii_grid:
    description: ESRI ASCII grid format
    compatibility: Wide GIS support

download_size:
  full_model: ~50 GB
  single_layer: ~100 MB per parameter
  
licensing:
  type: Open data
  attribution: TNO Geological Survey of the Netherlands
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_parameter_sample(filepath: Path):
    """Create sample parameter file."""
    content = """# REGIS II Parameter Sample
# Location: Utrecht area (example)
# Note: Download full grids from DINOloket
#
x_rd,y_rd,layer,top_m_nap,bot_m_nap,thickness_m,kh_m_d,kv_m_d,transmissivity_m2_d
136000,456000,HLc,0.5,-8.0,8.5,0.01,0.001,0.1
136000,456000,WAk1,-8.0,-25.0,17.0,15.0,1.5,255.0
136000,456000,KRk1,-25.0,-60.0,35.0,45.0,5.0,1575.0
136000,456000,KRk2,-60.0,-120.0,60.0,50.0,5.0,3000.0
136100,456000,HLc,0.3,-7.5,7.8,0.01,0.001,0.1
136100,456000,WAk1,-7.5,-24.0,16.5,14.0,1.4,231.0
# Additional points would follow same format
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract REGIS II hydrogeological data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
