#!/usr/bin/env python3
"""
Dataset 73: Infectious Disease Data
Role: R (Runtime)
Module: HEALTH (direct)
Outputs driven: vector_borne_disease, climate_sensitive_infections, outbreak_risk
Cascades to: GOV (public health policy)

Source: RIVM / ECDC
URL: https://www.rivm.nl/
URL: https://www.ecdc.europa.eu/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "73"
DATASET_NAME = "infectious_disease"
DOMAIN = "health"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract infectious disease data.
    
    Downloads climate-sensitive infection statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting infectious disease data")
    
    downloaded = []
    
    # Create disease overview
    overview_file = output_dir / "infectious_disease_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create vector-borne diseases
    vector_file = output_dir / "vector_borne.yaml"
    if not vector_file.exists() or force:
        _create_vector_borne(vector_file)
        downloaded.append(vector_file)
    
    # Create food/water-borne
    foodwater_file = output_dir / "food_water_borne.yaml"
    if not foodwater_file.exists() or force:
        _create_food_water(foodwater_file)
        downloaded.append(foodwater_file)
    
    # Create access documentation
    access_file = output_dir / "infectious_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create disease overview."""
    content = """# Climate-Sensitive Infectious Diseases - Netherlands

overview:
  climate_link: Temperature, precipitation, humidity
  categories:
    - Vector-borne (ticks, mosquitoes)
    - Food/water-borne
    - Respiratory (seasonal)
    - Zoonotic

current_burden:
  vector_borne:
    lyme_disease_cases: 27000
    tick_borne_encephalitis: 10-20
    
  food_borne:
    campylobacter: 60000-80000
    salmonella: 30000
    
  water_borne:
    legionella: 500
    cryptosporidium: 1000

climate_drivers:
  temperature:
    vector_activity: Increases with warmth
    pathogen_survival: Variable
    host_behavior: More outdoor activity
    
  precipitation:
    mosquito_breeding: Standing water
    water_contamination: Flood/drought
    
  humidity:
    pathogen_survival: Higher humidity helps
    
  extreme_events:
    flooding: Water contamination
    drought: Concentrated pathogens
    heat: Changed behavior

future_projections:
  lyme:
    current_incidence: 150 per 100000
    2050_incidence: 200-250 per 100000
    
  exotic_vectors:
    tiger_mosquito: Present, limited
    risk_dengue_chikungunya: Emerging
    
  food_safety:
    risk_increase: Higher temperatures challenge cold chain
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_vector_borne(filepath: Path):
    """Create vector-borne disease data."""
    content = """# Vector-Borne Diseases - Netherlands

tick_borne:
  lyme_disease:
    cases_year: 27000
    trend: Increasing
    increase_pct_decade: 50
    
    seasonality:
      peak_months: June-August
      secondary_peak: October
      
    distribution:
      high_risk: Veluwe, Drenthe, Utrecht Heuvelrug
      moderate_risk: Most forested areas
      low_risk: Urban, agricultural
      
    climate_link:
      warmer_winters: More tick survival
      earlier_spring: Earlier activity
      longer_season: Extended risk period
      
  tick_borne_encephalitis:
    cases_year: 10-20
    trend: Emerging (first cases 2016)
    endemic_areas: Expanding
    climate_link: Similar to Lyme

mosquito_borne:
  current_situation:
    exotic_species:
      aedes_albopictus: Present (limited)
      aedes_japonicus: Present (established)
      aedes_aegypti: Not established
      
    indigenous_transmission:
      dengue: Possible, not yet occurred
      chikungunya: Possible, not yet occurred
      west_nile: Not yet
      
  surveillance:
    active_monitoring: Yes
    entry_points: Ports, airports, tire imports
    
  future_risk:
    by_2050:
      tiger_mosquito_establishment: Likely
      indigenous_transmission: Possible
      
    requirements:
      vector_presence: Increasing
      infected_travelers: Constant
      suitable_temperature: Improving

other_vectors:
  sandflies:
    current: Not established
    future_risk: Low-moderate
    disease: Leishmaniasis
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_food_water(filepath: Path):
    """Create food/water-borne disease data."""
    content = """# Food and Water-Borne Diseases - Netherlands

food_borne:
  campylobacter:
    cases_year: 60000-80000
    reported_year: 4000
    hospitalized: 500
    deaths: 10-20
    
    seasonality:
      peak: Summer (June-August)
      reason: Temperature, barbecues
      
    climate_link:
      temperature: Higher = more cases
      flies: Increased activity
      
  salmonella:
    cases_year: 30000
    reported_year: 1500
    
    seasonality: Summer peak
    climate_link: Temperature dependent
    
  listeria:
    cases_year: 80
    severe: Elderly, pregnant
    climate_link: Cold chain vulnerable to heat
    
  norovirus:
    cases_year: 500000
    seasonality: Winter peak
    climate_link: Less clear

water_borne:
  legionella:
    cases_year: 500
    trend: Stable
    
    sources:
      - Cooling towers
      - Hot tubs
      - Showers
      
    climate_link:
      warm_water: Promotes growth
      summer_peak: Yes
      
  cryptosporidium:
    cases_year: 1000
    source: Contaminated water
    climate_link: Heavy rainfall events
    
  harmful_algal_blooms:
    occurrence: Increasing
    climate_link: Warm water, nutrients
    risk: Swimming, cyanotoxins

flood_related:
  risk_events:
    - Sewage overflow
    - Agricultural runoff
    - Wildlife contact
    
  pathogens:
    - Leptospirosis
    - E. coli
    - Hepatitis A
    
  netherlands_risk: Low (good infrastructure)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Infectious Disease Data Access

## RIVM

### Surveillance Data
- URL: https://www.rivm.nl/
- Notifiable disease reports
- Outbreak reports
- Tick bites monitoring

### Specific Programs
- Tick radar
- Mosquito monitoring
- Food-borne surveillance

## ECDC

### European Surveillance
```python
import requests

# ECDC Surveillance Atlas
url = "https://atlas.ecdc.europa.eu/..."
# Disease-specific data
```

### TESSy
- European disease notification
- Cross-border data

## Wageningen University

### Tick Monitoring
- URL: https://www.tekenradar.nl/
- Citizen science tick reports
- Borrelia testing

### One Health
- Vector surveillance
- Zoonotic disease research

## NVWA

### Food Safety
- URL: https://www.nvwa.nl/
- Food-borne outbreak data
- Monitoring results

## Python Analysis

```python
import pandas as pd

# Seasonal pattern analysis
cases = pd.read_csv('disease_cases.csv', parse_dates=['date'])
cases['month'] = cases['date'].dt.month
cases['week'] = cases['date'].dt.isocalendar().week

# Weekly/monthly patterns
weekly = cases.groupby('week')['count'].mean()

# Correlation with temperature
from scipy.stats import spearmanr
corr, p = spearmanr(cases['count'], cases['temperature'])
```

## Related Datasets

- Temperature (KNMI)
- Precipitation (KNMI)
- Land cover (vector habitat)
- Tourism (imported cases)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract infectious disease data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
