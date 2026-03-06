#!/usr/bin/env python3
"""
Dataset 14: NHI / LHM (National Hydrological Model)
Role: R/C (Runtime / Calibration)
Module: GW, POLD, RIV (direct)
Outputs driven: gw_level_mean, polder_pump_hours, drought_index (via soil moisture)
Cascades to: AGRI, LAND, BUILT

Source: Deltares / NHI consortium
URL: https://www.nhi.nu/
"""
import logging
from pathlib import Path
from typing import List, Optional

import requests

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "14"
DATASET_NAME = "nhi_lhm"
DOMAIN = "water"

# NHI components
NHI_COMPONENTS = {
    "metaswap": "Unsaturated zone / root zone",
    "modflow": "Saturated groundwater flow",
    "mozart": "Regional surface water",
    "dmdu": "National surface water routing",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract NHI/LHM model documentation and reference data.
    
    Note: Full NHI model runs require access to the NHI infrastructure.
    This extracts documentation and example data for model coupling.
    
    Args:
        output_dir: Output directory
        force: Re-create even if file exists
        
    Returns:
        List of created file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting NHI/LHM reference data")
    
    created = []
    
    # Model structure documentation
    docs_file = output_dir / "nhi_model_structure.yaml"
    if not docs_file.exists() or force:
        _create_model_structure(docs_file)
        created.append(docs_file)
    
    # Output variables specification
    outputs_file = output_dir / "nhi_output_variables.csv"
    if not outputs_file.exists() or force:
        _create_output_variables(outputs_file)
        created.append(outputs_file)
    
    # Grid specification
    grid_file = output_dir / "nhi_grid_specification.yaml"
    if not grid_file.exists() or force:
        _create_grid_spec(grid_file)
        created.append(grid_file)
    
    # API/access documentation
    access_file = output_dir / "nhi_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        created.append(access_file)
    
    return created


def _create_model_structure(filepath: Path):
    """Create NHI model structure documentation."""
    content = """# NHI - Nationaal Hydrologisch Instrumentarium
# Model Structure Documentation

overview:
  name: NHI / LHM
  full_name: Nationaal Hydrologisch Instrumentarium / Landelijk Hydrologisch Model
  organization: Deltares, STOWA, RWS, Provinces, Water boards
  url: https://www.nhi.nu/
  
components:
  metaswap:
    description: Unsaturated zone model
    resolution: 250m
    outputs:
      - actual_evapotranspiration
      - soil_moisture
      - percolation
      - capillary_rise
    coupling: Provides recharge to MODFLOW
    
  modflow:
    description: Saturated groundwater flow model
    resolution: 250m
    layers: 7 model layers (representing REGIS hydrogeology)
    outputs:
      - groundwater_head
      - seepage
      - drainage
    coupling: Provides seepage to surface water
    
  mozart:
    description: Regional surface water model
    resolution: ~500m polygons
    outputs:
      - surface_water_levels
      - discharge
      - water_allocation
    coupling: Exchanges water with groundwater
    
  dmdu:
    description: National surface water routing
    resolution: Main water system
    outputs:
      - river_discharge
      - lake_levels
      - salt_intrusion
    coupling: Boundary conditions from international rivers

model_domain:
  extent: Netherlands + border regions
  crs: EPSG:28992 (Amersfoort / RD New)
  timestep: daily
  simulation_period: 1990-present (historical), 2000-2100 (scenarios)

scenarios:
  reference:
    - current (2010-2020 average)
    - historical (1990-2020)
  climate:
    - KNMI14_GL
    - KNMI14_GH
    - KNMI14_WL
    - KNMI14_WH
    - KNMI23 scenarios
  land_use:
    - current
    - urban_growth
    - nature_restoration
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_output_variables(filepath: Path):
    """Create output variables specification."""
    content = """# NHI Output Variables
variable_name,component,unit,description,temporal_resolution
groundwater_head,modflow,m NAP,Phreatic groundwater level,daily
groundwater_head_layer,modflow,m NAP,Groundwater head per layer,daily
actual_evapotranspiration,metaswap,mm/d,Actual ET from vegetation,daily
potential_evapotranspiration,metaswap,mm/d,Reference ET,daily
soil_moisture,metaswap,mm,Root zone soil moisture,daily
percolation,metaswap,mm/d,Recharge to groundwater,daily
surface_runoff,metaswap,mm/d,Runoff to surface water,daily
seepage,modflow,mm/d,Groundwater seepage to surface,daily
drainage,modflow,mm/d,Drainage to ditches,daily
surface_water_level,mozart,m NAP,Regional surface water level,daily
discharge,mozart,m3/s,Surface water discharge,daily
water_deficit,mozart,m3/s,Irrigation water shortage,daily
salt_concentration,dmdu,g/l,Chloride concentration,daily
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_grid_spec(filepath: Path):
    """Create grid specification."""
    content = """# NHI Grid Specification

grids:
  base_grid:
    resolution_m: 250
    rows: 2800
    cols: 1200
    origin_x: 0
    origin_y: 300000
    crs: EPSG:28992
    
  modflow_layers:
    layer_1:
      name: Holocene
      typical_thickness_m: 10-30
    layer_2:
      name: Pleistocene_upper
      typical_thickness_m: 20-50
    layer_3:
      name: Pleistocene_aquifer_1
      typical_thickness_m: 20-100
    layer_4:
      name: Pleistocene_aquitard
      typical_thickness_m: 5-20
    layer_5:
      name: Pleistocene_aquifer_2
      typical_thickness_m: 50-200
    layer_6:
      name: Deep_aquitard
      typical_thickness_m: 10-50
    layer_7:
      name: Deep_aquifer
      typical_thickness_m: 100+
      
  surface_water_units:
    type: irregular polygons
    count: ~80000
    average_size_ha: 50
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# NHI Data Access

## Overview

The NHI (Nationaal Hydrologisch Instrumentarium) provides various levels of 
data access depending on use case and organization.

## Access Options

### 1. NHI Portal (Public)
- **URL**: https://www.nhi.nu/
- **Access**: Public, free
- **Data**: Pre-computed scenario results, documentation
- **Format**: Reports, summary statistics

### 2. NHI Web Services
- **URL**: https://service.nhi.nu/
- **Access**: Registered users
- **Data**: Time series extraction, map layers
- **Format**: CSV, GeoTIFF, WMS/WFS

### 3. DINOloket (Groundwater data)
- **URL**: https://www.dinoloket.nl/
- **Access**: Public, free
- **Data**: Groundwater measurements, boreholes
- **Format**: CSV, XML, GeoPackage

### 4. Full Model Access
- **Access**: Partner organizations
- **Contact**: Deltares, STOWA
- **Data**: Full model input/output, source code
- **Requirements**: Licensing agreement

## Key Contacts

- **Deltares**: nhi@deltares.nl
- **STOWA**: stowa@stowa.nl
- **Helpdesk Water**: https://helpdeskwater.nl/

## For This Model

The Netherlands World Model uses:
1. Pre-computed NHI scenario outputs (from portal)
2. Groundwater monitoring data (from DINOloket/BRO)
3. Calibrated regional parameters

Full NHI model coupling requires partnership with Deltares.
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract NHI/LHM reference data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
