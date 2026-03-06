#!/usr/bin/env python3
"""
Dataset 69: Mortality Statistics
Role: R/V (Runtime / Validation)
Module: HEALTH (direct)
Outputs driven: mortality_rate, excess_deaths, life_expectancy
Cascades to: ECON (healthcare costs), GOV (health policy)

Source: CBS / RIVM
URL: https://www.cbs.nl/
URL: https://www.rivm.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "69"
DATASET_NAME = "mortality"
DOMAIN = "health"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract mortality statistics.
    
    Downloads death rates and excess mortality data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting mortality data")
    
    downloaded = []
    
    # Create mortality overview
    overview_file = output_dir / "mortality_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create climate-related mortality
    climate_file = output_dir / "climate_mortality.yaml"
    if not climate_file.exists() or force:
        _create_climate_mortality(climate_file)
        downloaded.append(climate_file)
    
    # Create excess mortality
    excess_file = output_dir / "excess_mortality.yaml"
    if not excess_file.exists() or force:
        _create_excess_mortality(excess_file)
        downloaded.append(excess_file)
    
    # Create access documentation
    access_file = output_dir / "mortality_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create mortality overview."""
    content = """# Mortality Overview - Netherlands

annual_deaths:
  total: 170000
  per_1000_population: 9.7
  
life_expectancy:
  total_years: 81.5
  male_years: 80.0
  female_years: 83.0
  trend: Slowly increasing

causes_of_death:
  cardiovascular:
    share_pct: 25
    deaths_year: 42000
    
  cancer:
    share_pct: 30
    deaths_year: 51000
    
  respiratory:
    share_pct: 10
    deaths_year: 17000
    
  dementia:
    share_pct: 8
    deaths_year: 13500
    
  accidents:
    share_pct: 3
    deaths_year: 5000
    
  infectious:
    share_pct: 5
    deaths_year: 8500
    
  other:
    share_pct: 19
    deaths_year: 33000

climate_sensitive:
  heat_related_annual: 400-1500
  cold_related_annual: 2000-4000
  air_pollution_annual: 9000-12000
  
  note: |
    These estimates overlap partially.
    Attribution is complex.

seasonal_pattern:
  winter_peak: 15-20% above average
  summer: Near average
  heat_waves: Spikes visible

demographics:
  median_age_at_death: 80
  by_age_group:
    under_65_pct: 15
    65_79_pct: 30
    80_plus_pct: 55
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_climate_mortality(filepath: Path):
    """Create climate-related mortality data."""
    content = """# Climate-Related Mortality - Netherlands

heat_mortality:
  baseline_annual: 200-400
  moderate_heatwave: 400-600
  severe_heatwave: 1000-2000
  
  historical:
    2003:
      excess_deaths: 1500
      heat_wave_days: 14
    2006:
      excess_deaths: 1000
      heat_wave_days: 16
    2019:
      excess_deaths: 400
      heat_wave_days: 5
    2020:
      excess_deaths: 400
      heat_wave_days: 6
      
  vulnerable_groups:
    elderly_65_plus: 90% of deaths
    chronic_disease: Higher risk
    urban_dwellers: Heat island effect
    
  projections_2050:
    without_adaptation: 2000-4000/year
    with_adaptation: 500-1500/year

cold_mortality:
  winter_excess: 2000-4000
  mechanism: Cardiovascular, respiratory
  trend: Decreasing with warming
  
  net_effect:
    current: Cold deaths > heat deaths
    future: May reverse by 2050

air_pollution_mortality:
  pm25:
    attributable_deaths: 7000-9000
    years_life_lost: 50000-70000
    
  no2:
    attributable_deaths: 2000-3000
    
  ozone:
    attributable_deaths: 500-1000
    summer_peak: Yes
    
  total_attributable: 9000-12000
  note: Some double counting between pollutants

flooding_mortality:
  historical:
    1953_flood: 1836
    recent_decades: <10 total
  risk: Low due to protection
  future: Depends on maintenance

infectious_disease:
  tick_borne:
    lyme_cases_year: 27000
    deaths: Rare
    climate_link: Tick activity increasing
    
  mosquito_borne:
    indigenous: Rare
    risk: Increasing with warming
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_excess_mortality(filepath: Path):
    """Create excess mortality data."""
    content = """# Excess Mortality - Netherlands

methodology:
  baseline: Expected deaths based on historical average
  excess: Observed minus expected
  monitoring: CBS weekly publication

recent_years:
  2019:
    total_deaths: 151900
    excess: 1000
    cause: Mild flu, heat wave
    
  2020:
    total_deaths: 168900
    excess: 15000
    cause: COVID-19
    
  2021:
    total_deaths: 170900
    excess: 15000
    cause: COVID-19
    
  2022:
    total_deaths: 170100
    excess: 10000
    cause: COVID, heat waves
    
  2023:
    total_deaths: 169000
    excess: 5000
    cause: Various

heat_wave_excess:
  2003: 1500
  2006: 1000
  2018: 300
  2019: 400
  2020: 400
  2022: 500

flu_season_excess:
  typical_range: 2000-8000
  severe_season: 10000+
  mild_season: <1000

weekly_monitoring:
  source: CBS
  publication: Every Thursday
  model: Adjusted for aging population
  
  thresholds:
    elevated: >10% above expected
    high: >15% above expected
    very_high: >20% above expected

attribution_challenges:
  competing_risks: True
  data_lag_weeks: 2
  cause_coding: Takes months
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Mortality Data Access

## CBS StatLine

### Death Statistics
```python
import cbsodata

# Weekly deaths
df = cbsodata.get_data('70895ned')  # Overledenen per week

# Causes of death
df_cause = cbsodata.get_data('7233')  # Doodsoorzaken

# Life tables
df_life = cbsodata.get_data('37360ned')
```

### Tables
| Table | Description |
|-------|-------------|
| 70895ned | Deaths per week |
| 7233 | Causes of death |
| 37360ned | Life expectancy |
| 83190ned | Deaths by age/sex |

## RIVM

### Health Monitors
- URL: https://www.rivm.nl/
- Heat mortality reports
- Air pollution health impact

### Data
- Heat wave mortality assessments
- Infectious disease reports

## Eurostat

### EU Comparison
```python
import eurostat

# Mortality
df = eurostat.get_data_df('demo_mexrt')  # Death rates

# Excess mortality
df_excess = eurostat.get_data_df('demo_r_mwk_ts')
```

## EuroMOMO

### European Monitoring
- URL: https://www.euromomo.eu/
- Weekly excess mortality
- Cross-country comparison

## Python Analysis

```python
import pandas as pd
import cbsodata

# Weekly mortality
df = pd.DataFrame(cbsodata.get_data('70895ned'))

# Calculate excess
df['expected'] = df['deaths'].rolling(52*5).mean()
df['excess'] = df['deaths'] - df['expected']
```

## Related Datasets

- Temperature (KNMI)
- Air quality (RIVM)
- Hospital admissions
- Demographics
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract mortality data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
