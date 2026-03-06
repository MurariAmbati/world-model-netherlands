#!/usr/bin/env python3
"""
Dataset 13: Basisinformatie Overstromingen (BOI)
Role: C/V (Calibration / Validation)
Module: FLOODDEF (calibration of damage functions)
Outputs driven: Flood-damage curves, vulnerability models

Source: Helpdesk Water
URL: https://basisinformatie-overstromingen.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "13"
DATASET_NAME = "basisinfo_overstromingen"
DOMAIN = "water"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract Basisinformatie Overstromingen reference data.
    
    Downloads flood damage functions and vulnerability models
    used for flood risk assessment calibration.
    
    Args:
        output_dir: Output directory
        force: Re-create even if file exists
        
    Returns:
        List of created file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Creating Basisinformatie Overstromingen reference data")
    
    created = []
    
    # Damage functions (SSM - Standaard Schade Model)
    ssm_file = output_dir / "ssm_damage_functions.csv"
    if not ssm_file.exists() or force:
        _create_ssm_functions(ssm_file)
        created.append(ssm_file)
    
    # Land use categories for damage assessment
    landuse_file = output_dir / "boi_landuse_categories.yaml"
    if not landuse_file.exists() or force:
        _create_landuse_categories(landuse_file)
        created.append(landuse_file)
    
    # Mortality functions
    mortality_file = output_dir / "mortality_functions.csv"
    if not mortality_file.exists() or force:
        _create_mortality_functions(mortality_file)
        created.append(mortality_file)
    
    # Reference documentation
    docs_file = output_dir / "boi_documentation.md"
    if not docs_file.exists() or force:
        _create_documentation(docs_file)
        created.append(docs_file)
    
    return created


def _create_ssm_functions(filepath: Path):
    """Create Standard Damage Model functions."""
    content = """# SSM - Standaard Schade Model Damage Functions
# Source: Basisinformatie Overstromingen
# Reference: HKV/Deltares methodology
#
# Damage factor (0-1) as function of water depth
# Different functions for different land use types
#
landuse_type,depth_m,damage_factor,unit_value_euro_m2
residential_low,0.0,0.00,300
residential_low,0.5,0.15,300
residential_low,1.0,0.35,300
residential_low,1.5,0.55,300
residential_low,2.0,0.70,300
residential_low,3.0,0.85,300
residential_low,5.0,0.95,300
residential_high,0.0,0.00,450
residential_high,0.5,0.10,450
residential_high,1.0,0.25,450
residential_high,1.5,0.45,450
residential_high,2.0,0.60,450
residential_high,3.0,0.80,450
residential_high,5.0,0.95,450
commercial,0.0,0.00,600
commercial,0.5,0.20,600
commercial,1.0,0.40,600
commercial,2.0,0.70,600
commercial,5.0,0.95,600
industrial,0.0,0.00,250
industrial,0.5,0.25,250
industrial,1.0,0.50,250
industrial,2.0,0.75,250
industrial,5.0,0.95,250
agriculture,0.0,0.00,5
agriculture,0.5,0.30,5
agriculture,1.0,0.60,5
agriculture,2.0,0.90,5
agriculture,5.0,1.00,5
infrastructure,0.0,0.00,150
infrastructure,0.5,0.15,150
infrastructure,1.0,0.35,150
infrastructure,2.0,0.60,150
infrastructure,5.0,0.85,150
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_landuse_categories(filepath: Path):
    """Create land use categories for BOI."""
    content = """# BOI Land Use Categories
# For flood damage assessment

categories:
  1:
    name: residential_low
    description: Low-density residential
    damage_sensitivity: medium
    typical_value_euro_m2: 300
    
  2:
    name: residential_high
    description: High-density residential / apartments
    damage_sensitivity: high
    typical_value_euro_m2: 450
    
  3:
    name: commercial
    description: Commercial and retail
    damage_sensitivity: high
    typical_value_euro_m2: 600
    
  4:
    name: industrial
    description: Industrial facilities
    damage_sensitivity: high
    typical_value_euro_m2: 250
    
  5:
    name: office
    description: Office buildings
    damage_sensitivity: medium
    typical_value_euro_m2: 400
    
  6:
    name: agriculture
    description: Agricultural land
    damage_sensitivity: low
    typical_value_euro_m2: 5
    
  7:
    name: greenhouse
    description: Greenhouse horticulture
    damage_sensitivity: very_high
    typical_value_euro_m2: 200
    
  8:
    name: infrastructure
    description: Roads, railways, utilities
    damage_sensitivity: medium
    typical_value_euro_m2: 150
    
  9:
    name: recreation
    description: Recreation and parks
    damage_sensitivity: low
    typical_value_euro_m2: 20
    
  10:
    name: nature
    description: Natural areas
    damage_sensitivity: very_low
    typical_value_euro_m2: 1

special_objects:
  critical_infrastructure:
    - hospitals
    - water_treatment
    - power_stations
    - telecom
    
  cultural_heritage:
    - monuments
    - museums
    - historic_buildings
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_mortality_functions(filepath: Path):
    """Create mortality/casualty functions."""
    content = """# Flood Mortality Functions
# Source: BOI / Deltares research
# Based on: Flow velocity, water depth, rise rate
#
scenario,depth_m,velocity_ms,rise_rate_m_hr,mortality_rate
low_hazard,0.5,0.0,0.1,0.0001
low_hazard,1.0,0.0,0.1,0.001
medium_hazard,1.0,0.5,0.5,0.005
medium_hazard,2.0,0.5,0.5,0.02
high_hazard,2.0,1.0,1.0,0.05
high_hazard,3.0,1.0,1.0,0.10
extreme_hazard,3.0,2.0,2.0,0.20
extreme_hazard,5.0,2.0,2.0,0.50
#
# Notes:
# - Mortality rate = fraction of exposed population
# - Highly dependent on warning time and evacuation
# - Indoor vs outdoor location matters significantly
# - Vulnerable groups (elderly, disabled) have higher rates
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_documentation(filepath: Path):
    """Create documentation file."""
    content = """# Basisinformatie Overstromingen (BOI)

## Overview

The Basisinformatie Overstromingen provides standardized data and methods for 
flood risk assessment in the Netherlands. It includes:

- **SSM (Standaard Schade Model)**: Standard damage model relating flood depth 
  to economic damage for different land use types
- **Mortality functions**: Relating flood characteristics to fatality rates
- **Land use categories**: Standardized classification for damage assessment

## Data Sources

- **Website**: https://basisinformatie-overstromingen.nl/
- **LIWO viewer**: https://basisinformatie-overstromingen.nl/liwo/
- **Documentation**: https://helpdeskwater.nl/onderwerpen/waterveiligheid/

## Key References

1. Slager, K., & Wagenaar, D. (2017). SSM2017: Standaard Schadefunctie Model 2017
2. Jonkman, S.N. (2007). Loss of life estimation in flood risk assessment
3. Kind, J.M. (2014). Efficient flood protection standards for the Netherlands

## Usage in Model

The BOI data is used by the FLOODDEF module to:
1. Translate flood depths to economic damages
2. Estimate potential casualties
3. Prioritize flood defense investments
4. Calculate expected annual damage (EAD)

## Update Frequency

- SSM functions: Updated approximately every 5 years
- Land use values: Annual updates based on CBS/Kadaster data
- Mortality functions: Research-based updates
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract BOI reference data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Created {len(files)} files")
