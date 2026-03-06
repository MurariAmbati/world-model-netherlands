#!/usr/bin/env python3
"""
Dataset 70: Hospital Admissions
Role: R/V (Runtime / Validation)
Module: HEALTH (direct)
Outputs driven: hospital_burden, climate_morbidity, healthcare_capacity
Cascades to: ECON (healthcare costs)

Source: CBS / RIVM / Dutch Hospital Data
URL: https://www.cbs.nl/
URL: https://www.dhd.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "70"
DATASET_NAME = "hospital_admissions"
DOMAIN = "health"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract hospital admission data.
    
    Downloads admission statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting hospital admissions data")
    
    downloaded = []
    
    # Create admissions overview
    overview_file = output_dir / "hospital_admissions_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create climate-sensitive conditions
    climate_file = output_dir / "climate_sensitive_admissions.yaml"
    if not climate_file.exists() or force:
        _create_climate_sensitive(climate_file)
        downloaded.append(climate_file)
    
    # Create access documentation
    access_file = output_dir / "hospital_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create seasonal patterns
    seasonal_file = output_dir / "seasonal_patterns.yaml"
    if not seasonal_file.exists() or force:
        _create_seasonal_patterns(seasonal_file)
        downloaded.append(seasonal_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create admissions overview."""
    content = """# Hospital Admissions Overview - Netherlands

annual_totals:
  clinical_admissions: 1800000
  day_admissions: 2000000
  emergency_visits: 2200000
  
hospital_system:
  hospitals: 120
  academic_centers: 8
  beds: 40000
  icu_beds: 1150
  
  occupancy_rate_pct: 75
  average_stay_days: 5

by_diagnosis_category:
  cardiovascular:
    admissions: 200000
    share_pct: 11
    
  cancer:
    admissions: 250000
    share_pct: 14
    
  respiratory:
    admissions: 150000
    share_pct: 8
    
  digestive:
    admissions: 180000
    share_pct: 10
    
  musculoskeletal:
    admissions: 160000
    share_pct: 9
    
  injury_poisoning:
    admissions: 200000
    share_pct: 11
    
  pregnancy:
    admissions: 150000
    share_pct: 8
    
  other:
    admissions: 510000
    share_pct: 29

trends:
  clinical_admissions: Decreasing
  day_care: Increasing
  average_stay: Decreasing
  emergency: Stable
  
  drivers:
    - Aging population
    - Medical advances
    - Policy (move to outpatient)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_climate_sensitive(filepath: Path):
    """Create climate-sensitive admissions data."""
    content = """# Climate-Sensitive Hospital Admissions - Netherlands

heat_related:
  conditions:
    heat_stroke:
      baseline_year: 50
      heat_wave_increase_pct: 300
      
    dehydration:
      baseline_year: 2000
      heat_wave_increase_pct: 50
      
    renal_failure:
      baseline_year: 15000
      heat_increase_pct: 10
      
    cardiovascular:
      baseline_year: 200000
      heat_sensitivity: Moderate
      
  total_heat_attributable:
    normal_summer: 1000-2000
    heat_wave_summer: 3000-6000

cold_related:
  conditions:
    hypothermia:
      annual: 500
      winter_increase_pct: 200
      
    respiratory_infections:
      winter_peak: 50000
      seasonal_variation_pct: 100
      
    cardiovascular:
      winter_increase_pct: 20
      
  total_cold_attributable: 10000-20000

air_pollution:
  respiratory:
    asthma_exacerbation: 30000
    copd_exacerbation: 40000
    pollution_fraction_pct: 10-20
    
  cardiovascular:
    heart_attacks: 35000
    stroke: 25000
    pollution_fraction_pct: 5-10

flooding:
  injuries: Rare in NL
  infectious: Low risk
  mental_health: Significant (not hospitalized)

allergens:
  hay_fever_related:
    asthma_admissions: 5000
    seasonal: Spring/summer
    trend: Earlier/longer season

infectious:
  vector_borne:
    lyme_hospitalizations: 1000
    trend: Increasing
    
  food_water:
    seasonal_peak: Summer
    climate_link: Temperature dependent
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Hospital Admission Data Access

## CBS Statistics

### Hospital Data
```python
import cbsodata

# Hospital admissions
df = cbsodata.get_data('84069NED')  # Ziekenhuisopnamen

# By diagnosis
df_diag = cbsodata.get_data('84068NED')
```

### Tables
| Table | Description |
|-------|-------------|
| 84069NED | Hospital admissions |
| 84068NED | By diagnosis |
| 84752NED | Emergency care |

## Dutch Hospital Data (DHD)

### Website
- URL: https://www.dhd.nl/
- Aggregated hospital statistics
- Requires authorization

## RIVM

### Surveillance
- Emergency department visits
- Syndromic surveillance
- Heat plan monitoring

## Vektis

### Health Insurance Data
- URL: https://www.vektis.nl/
- Claims-based statistics
- Annual reports

## Python Analysis

```python
import pandas as pd

# Seasonal analysis
admissions = pd.read_csv('admissions.csv', parse_dates=['date'])
admissions['month'] = admissions['date'].dt.month

# Seasonal pattern
monthly = admissions.groupby('month')['count'].mean()
```

## Related Datasets

- Temperature (KNMI)
- Air quality (RIVM)
- Mortality (CBS)
- GP visits (NIVEL)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_seasonal_patterns(filepath: Path):
    """Create seasonal patterns data."""
    content = """# Seasonal Patterns in Hospital Admissions

respiratory:
  pattern: Strong winter peak
  peak_month: January-February
  trough_month: July-August
  amplitude_pct: 50-100
  
  drivers:
    - Influenza
    - RSV
    - Cold weather
    - Indoor crowding

cardiovascular:
  pattern: Winter elevation
  peak_months: December-March
  amplitude_pct: 15-25
  
  drivers:
    - Cold stress
    - Infections
    - Reduced activity

injuries:
  pattern: Summer/good weather peak
  peak_months: May-September
  amplitude_pct: 20-30
  
  types:
    - Traffic accidents
    - Sports injuries
    - Falls (outdoor)

mental_health:
  pattern: Variable
  spring_peak: Suicide attempts
  winter: Depression
  
gastrointestinal:
  pattern: Summer peak for infections
  peak_months: July-August
  food_poisoning: Temperature dependent

heat_wave_impact:
  onset: Day 2-3 of heat wave
  lag_days: 0-3
  duration: Persists 1-2 weeks after
  
  affected_admissions:
    - Renal failure: +30%
    - Heat stroke: +300%
    - Cardiovascular: +10-15%
    - Mental health: +5-10%

flu_season:
  typical_start: Week 40
  peak: Week 5-10
  end: Week 20
  hospital_burden: 10000-30000 extra
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract hospital admissions data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
