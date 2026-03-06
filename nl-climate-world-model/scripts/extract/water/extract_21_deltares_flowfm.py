#!/usr/bin/env python3
"""
Dataset 21: Deltares D-FlowFM / 3Di Model Outputs
Role: R/C (Runtime / Calibration)
Module: RIV, FLOODDEF, SEA (direct)
Outputs driven: Flood inundation patterns, storm surge propagation
Cascades to: ECON, HEALTH, GOV

Source: Deltares / 3Di Water Management
URL: https://www.deltares.nl/en/software/d-flow-flexible-mesh
URL: https://3diwatermanagement.com/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "21"
DATASET_NAME = "deltares_flowfm"
DOMAIN = "water"

# D-Flow FM model components
DFLOWFM_COMPONENTS = {
    "zunordzee": "North Sea storm surge model",
    "rijn_maas": "Rhine-Meuse delta model",
    "waddenzee": "Wadden Sea model",
    "ijsselmeer": "IJsselmeer/Markermeer model",
    "zeedelta": "Zeeland Delta model",
}

# 3Di model applications
THREEDI_APPLICATIONS = {
    "urban_flooding": "Urban pluvial flood modeling",
    "polder_management": "Polder water level management",
    "climate_scenarios": "Climate scenario impact assessment",
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Deltares D-FlowFM / 3Di model documentation and sample outputs.
    
    Note: Full model access requires Deltares partnership or 3Di subscription.
    This creates documentation and reference files for model coupling.
    
    Args:
        output_dir: Output directory
        force: Re-create even if file exists
        
    Returns:
        List of created file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting Deltares D-FlowFM / 3Di reference data")
    
    created = []
    
    # Model overview
    overview_file = output_dir / "dflowfm_model_overview.yaml"
    if not overview_file.exists() or force:
        _create_model_overview(overview_file)
        created.append(overview_file)
    
    # Output variables specification
    outputs_file = output_dir / "dflowfm_output_variables.csv"
    if not outputs_file.exists() or force:
        _create_output_variables(outputs_file)
        created.append(outputs_file)
    
    # 3Di documentation
    threedi_file = output_dir / "threedi_documentation.yaml"
    if not threedi_file.exists() or force:
        _create_threedi_docs(threedi_file)
        created.append(threedi_file)
    
    # Model coupling interface
    interface_file = output_dir / "model_coupling_interface.yaml"
    if not interface_file.exists() or force:
        _create_coupling_interface(interface_file)
        created.append(interface_file)
    
    # Sample boundary conditions
    bc_file = output_dir / "sample_boundary_conditions.csv"
    if not bc_file.exists() or force:
        _create_sample_bc(bc_file)
        created.append(bc_file)
    
    return created


def _create_model_overview(filepath: Path):
    """Create D-FlowFM model overview."""
    content = """# D-Flow Flexible Mesh Model Overview

model_info:
  name: D-Flow FM
  developer: Deltares
  url: https://www.deltares.nl/en/software/d-flow-flexible-mesh
  description: Unstructured mesh hydrodynamic modeling suite
  
capabilities:
  - 1D/2D/3D hydrodynamic modeling
  - Storm surge modeling
  - River flood modeling
  - Tidal propagation
  - Salt intrusion
  - Sediment transport
  
dutch_models:
  zunordzee:
    name: North Sea Storm Surge Model
    domain: North Sea + Dutch coast
    resolution: 200m-5km (variable)
    purpose: Storm surge forecasting, sea level scenarios
    outputs: [water_level, currents, wave_height]
    
  rijn_maas:
    name: Rhine-Meuse Delta Model
    domain: Dutch river delta
    resolution: 50-500m
    purpose: River flood forecasting, delta management
    outputs: [water_level, discharge, salinity]
    
  waddenzee:
    name: Wadden Sea Model
    domain: Dutch Wadden Sea
    resolution: 100-1000m
    purpose: Tidal dynamics, morphology
    outputs: [water_level, currents, sediment]
    
  ijsselmeer:
    name: IJsselmeer Model
    domain: IJsselmeer, Markermeer
    resolution: 100-500m
    purpose: Lake management, flood control
    outputs: [water_level, wave_height]

software_requirements:
  - D-Flow FM (Deltares)
  - Delft-FEWS (operational forecasting)
  - Python/MATLAB for post-processing
  
data_formats:
  input: [NetCDF, tim, bc, pli]
  output: [NetCDF (UGRID), his, map]
  grid: [Network files, unstructured mesh]
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_output_variables(filepath: Path):
    """Create output variables specification."""
    content = """# D-Flow FM Output Variables
variable_name,standard_name,unit,description,typical_output_type
waterlevel,sea_surface_height,m NAP,Water level relative to NAP,map/his
velocity_x,eastward_sea_water_velocity,m/s,Eastward velocity component,map
velocity_y,northward_sea_water_velocity,m/s,Northward velocity component,map
velocity_magnitude,sea_water_speed,m/s,Current speed,map/his
discharge,water_volume_transport,m3/s,Volume flux through cross-section,his
salinity,sea_water_salinity,ppt,Salinity,map/his
temperature,sea_water_temperature,degC,Water temperature,map
wave_height,sea_surface_wave_significant_height,m,Significant wave height,map
wave_period,sea_surface_wave_period,s,Wave period,map
bed_level,altitude,m NAP,Bed elevation,map
water_depth,sea_floor_depth_below_sea_surface,m,Water depth,map
shear_stress,bed_shear_stress,N/m2,Bottom shear stress,map
flooding_depth,inundation_depth,m,Flooding depth (2D),map
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_threedi_docs(filepath: Path):
    """Create 3Di documentation."""
    content = """# 3Di Water Management Documentation

overview:
  name: 3Di
  developer: Nelen & Schuurmans / Deltares
  url: https://3diwatermanagement.com/
  description: Cloud-based hydrodynamic modeling platform
  
capabilities:
  - Urban flood modeling
  - Polder water management
  - Climate scenario analysis
  - Real-time flood forecasting
  - Interactive what-if scenarios
  
model_components:
  surface_flow:
    description: 2D overland flow (subgrid)
    resolution: 0.5m subgrid, 10-50m computational
    
  sewer_system:
    description: 1D sewer network
    elements: [pipes, manholes, weirs, pumps]
    
  open_water:
    description: 1D channel network
    elements: [channels, culverts, weirs, pumps]
    
  groundwater:
    description: Coupled groundwater module
    type: Single-layer phreatic
    
applications_nl:
  - Amsterdam rainwater management
  - Rotterdam climate adaptation
  - Water board operational management
  - Flood risk assessments
  
api_access:
  url: https://api.3di.live/
  authentication: API key required
  endpoints:
    - /simulations: Run simulations
    - /results: Download results
    - /scenarios: Manage scenarios
    
output_formats:
  - NetCDF (gridded results)
  - GeoTIFF (flood maps)
  - CSV (time series)
  - GeoJSON (vectors)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_coupling_interface(filepath: Path):
    """Create model coupling interface specification."""
    content = """# Model Coupling Interface
# For connecting NL Climate World Model with D-FlowFM / 3Di

coupling_approach:
  type: loose_coupling
  exchange_frequency: hourly to daily
  data_format: NetCDF (CF conventions)
  
inputs_from_world_model:
  climate_forcing:
    - precipitation (from CLIM module)
    - evaporation (from CLIM module)
    - wind_speed (from CLIM module)
    - sea_level_rise (from SEA module scenarios)
    
  boundary_conditions:
    - upstream_discharge (Rhine at Lobith, Meuse at Maassbracht)
    - downstream_water_level (North Sea)
    
outputs_to_world_model:
  flood_indicators:
    - flood_extent_km2
    - max_water_depth
    - flood_duration_hours
    - affected_population
    - economic_damage_estimate
    
  water_system_state:
    - polder_water_levels
    - pump_operation_hours
    - discharge_to_sea
    - salt_intrusion_extent
    
file_exchange:
  input_template: "forcing_{date}_{variable}.nc"
  output_template: "results_{model}_{date}.nc"
  exchange_directory: "/data/exchange/hydrodynamics/"
  
preprocessing_required:
  - Spatial interpolation to model grid
  - Temporal disaggregation (daily to hourly)
  - Unit conversions
  
postprocessing_required:
  - Aggregation to indicator values
  - Spatial statistics (max, mean per region)
  - Time series extraction
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sample_bc(filepath: Path):
    """Create sample boundary conditions."""
    content = """# Sample Boundary Conditions for D-FlowFM
# These are example values - actual data from RWS Waterinfo
datetime,rhine_lobith_m3s,meuse_maassbracht_m3s,north_sea_msl_m,wind_speed_ms,wind_direction_deg
2024-01-01 00:00,2200,250,0.15,8.5,270
2024-01-01 06:00,2180,245,0.22,9.0,275
2024-01-01 12:00,2150,240,0.18,8.0,265
2024-01-01 18:00,2200,252,0.12,7.5,260
2024-01-02 00:00,2350,280,0.20,10.0,280
2024-01-02 06:00,2500,310,0.35,12.5,285
2024-01-02 12:00,2650,340,0.42,14.0,290
2024-01-02 18:00,2800,365,0.38,13.0,285
# Notes:
# - Rhine discharge: typical range 1000-10000 m3/s
# - Meuse discharge: typical range 50-2000 m3/s
# - Sea level: tidal + surge, range -1.5 to +4 m NAP
# - Wind: speed in m/s, direction in degrees from North
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract D-FlowFM/3Di reference data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
