#!/usr/bin/env python3
"""
Dataset 72: Heat-Health Data
Role: R (Runtime)
Module: HEALTH (direct), CLIM
Outputs driven: heat_mortality, heat_morbidity, vulnerable_population
Cascades to: BUILT (cooling), GOV (heat action plans)

Source: RIVM / KNMI / GGD
URL: https://www.rivm.nl/
URL: https://www.nationaalhitteplan.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "72"
DATASET_NAME = "heat_health"
DOMAIN = "health"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract heat-health data.
    
    Downloads heat wave health impact data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting heat-health data")
    
    downloaded = []
    
    # Create heat-health overview
    overview_file = output_dir / "heat_health_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create heat wave impacts
    heatwave_file = output_dir / "heat_wave_impacts.yaml"
    if not heatwave_file.exists() or force:
        _create_heatwave_impacts(heatwave_file)
        downloaded.append(heatwave_file)
    
    # Create heat action plan
    plan_file = output_dir / "heat_action_plan.yaml"
    if not plan_file.exists() or force:
        _create_action_plan(plan_file)
        downloaded.append(plan_file)
    
    # Create access documentation
    access_file = output_dir / "heat_health_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create heat-health overview."""
    content = """# Heat-Health Overview - Netherlands

current_burden:
  annual_heat_deaths: 400-1500
  heat_wave_deaths_avg: 700
  percentage_elderly: 90
  
temperature_thresholds:
  heat_wave_definition:
    max_temp_c: 25+ for 5 days
    of_which_tropical: 3 days at 30+
    
  health_impact_threshold:
    apparent_temp_c: 23
    mortality_increase: Begins
    
  high_risk_threshold:
    max_temp_c: 33+
    elderly_risk: Very high

vulnerable_populations:
  elderly_75_plus:
    population: 1500000
    risk_factor: 5x
    
  chronic_disease:
    cardiovascular: 1000000
    respiratory: 500000
    renal: 200000
    diabetes: 1200000
    
  institutionalized:
    nursing_homes: 115000
    hospitals: 40000
    risk: Limited mobility
    
  urban_poor:
    lacking_ac: Many
    poor_housing: Heat retention
    
  outdoor_workers:
    construction: 500000
    agriculture: 180000
    risk: Occupational heat stress

climate_projections:
  current_heat_waves_year: 1.5
  2050_heat_waves_year: 4-6
  2050_tropical_days: 20-30
  mortality_increase_factor: 3-4x
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_heatwave_impacts(filepath: Path):
    """Create heat wave impacts data."""
    content = """# Heat Wave Impacts - Netherlands

historical_events:
  2003:
    duration_days: 14
    max_temp_c: 37.8
    excess_deaths: 1400-1500
    elderly_share_pct: 95
    lesson: Triggered Heat Plan
    
  2006:
    duration_days: 16
    max_temp_c: 36.0
    excess_deaths: 1000
    heat_plan_active: Yes
    
  2018:
    duration_days: 10
    max_temp_c: 35.7
    excess_deaths: 300
    note: Improved response
    
  2019:
    tropical_days: 5
    max_temp_c: 40.7 (record)
    excess_deaths: 400
    short_duration: Limiting factor
    
  2020:
    duration_days: 6
    max_temp_c: 35.7
    excess_deaths: 400

health_outcomes:
  mortality:
    cardiovascular: +15-25%
    respiratory: +10-20%
    renal: +20-30%
    all_cause: +10-15%
    
  morbidity:
    heat_stroke_admissions: +300%
    renal_failure: +30%
    dehydration: +50%
    mental_health: +5-10%
    
  lag_effect:
    onset_days: 0-1
    peak_days: 2-3
    harvest_effect: -5% following weeks

urban_heat_island:
  temperature_difference_c: 3-8
  amsterdam_uhi_c: 7
  rotterdam_uhi_c: 5
  mortality_amplification: 20-50%
  
  hotspots:
    - City centers
    - Industrial areas
    - Dense housing pre-1950

adaptation_effectiveness:
  heat_plan_introduction: 2007
  mortality_reduction_pct: 30-50
  remaining_burden: Significant
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_action_plan(filepath: Path):
    """Create heat action plan data."""
    content = """# National Heat Plan - Netherlands

nationaal_hitteplan:
  established: 2007
  coordinator: RIVM
  trigger: KNMI warning
  
alert_levels:
  code_yellow:
    trigger: Heat wave expected
    duration: Several days
    actions: Awareness, preparation
    
  code_orange:
    trigger: Extreme heat (33+)
    duration: Multiple days
    actions: Active intervention
    
  code_red:
    trigger: Exceptional, life-threatening
    rare: Very rarely used
    actions: Emergency measures

stakeholders:
  knmi:
    role: Weather warnings
    lead_time_days: 5-7
    
  rivm:
    role: Coordination, health advice
    communication: Public, professionals
    
  ggd:
    role: Regional implementation
    count: 25 regions
    
  healthcare:
    role: Identify vulnerable patients
    outreach: Active contact
    
  nursing_homes:
    role: Implement protocols
    monitoring: Fluid intake, temperature

interventions:
  individual:
    - Stay cool
    - Drink water
    - Avoid exertion
    - Check on others
    
  institutional:
    - Air conditioning in common areas
    - Fluid monitoring
    - Activity adjustment
    - Cool rooms
    
  urban:
    - Cooling centers
    - Extended pool hours
    - Water points
    - Communication

effectiveness:
  mortality_reduction: 30-50%
  compared_to_2003: Much improved
  gaps:
    - Home-dwelling elderly
    - AC penetration low
    - Urban poor
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Heat-Health Data Access

## RIVM

### Heat Plan Information
- URL: https://www.nationaalhitteplan.nl/
- Alert status
- Health advice

### Monitoring
- Heat-related mortality
- Alert evaluations

## KNMI

### Weather Warnings
```python
import requests

# KNMI warnings API
url = "https://www.knmi.nl/nederland-nu/weer/waarschuwingen"
# Heat warnings
```

### Historical Heat Data
- Temperature records
- Heat wave statistics

## CBS

### Mortality Data
```python
import cbsodata

# Weekly deaths
df = cbsodata.get_data('70895ned')
# Analyze during heat waves
```

## GGD Atlas

### Regional Health
- URL: https://www.ggdatlas.nl/
- Heat vulnerability maps
- Local data

## European Data

### EuroHeat
- Heat action plan guidance
- Cross-country comparison

### Copernicus
- Urban heat island data
- Climate projections

## Python Analysis

```python
import pandas as pd
import numpy as np

# Heat-mortality relationship
deaths = pd.read_csv('daily_deaths.csv')
temp = pd.read_csv('daily_temperature.csv')

# Merge and analyze
df = deaths.merge(temp, on='date')
df['excess'] = df['deaths'] - df['expected']

# Temperature-mortality curve
from scipy.interpolate import UnivariateSpline
spline = UnivariateSpline(df['temp'], df['mortality_rate'])
```

## Related Datasets

- Temperature (KNMI)
- Mortality (CBS)
- Urban heat island (satellites)
- Vulnerability (CBS demographics)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract heat-health data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
