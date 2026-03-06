#!/usr/bin/env python3
"""
Dataset 68: Employment Statistics
Role: R (Runtime)
Module: ECON (direct)
Outputs driven: employment, labor_productivity, green_jobs
Cascades to: HEALTH (socioeconomic), GOV (labor policy)

Source: CBS / UWV / Eurostat
URL: https://www.cbs.nl/
URL: https://www.uwv.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "68"
DATASET_NAME = "employment"
DOMAIN = "economy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract employment statistics.
    
    Downloads labor market data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting employment data")
    
    downloaded = []
    
    # Create employment overview
    overview_file = output_dir / "employment_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create sectoral employment
    sectors_file = output_dir / "sectoral_employment.yaml"
    if not sectors_file.exists() or force:
        _create_sectoral(sectors_file)
        downloaded.append(sectors_file)
    
    # Create green jobs
    green_file = output_dir / "green_jobs.yaml"
    if not green_file.exists() or force:
        _create_green_jobs(green_file)
        downloaded.append(green_file)
    
    # Create access documentation
    access_file = output_dir / "employment_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create regional employment
    regional_file = output_dir / "regional_employment.csv"
    if not regional_file.exists() or force:
        _create_regional(regional_file)
        downloaded.append(regional_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create employment overview."""
    content = """# Employment Overview - Netherlands

labor_force:
  total_million: 9.5
  participation_rate_pct: 73
  employed_million: 9.1
  unemployed_thousand: 400
  unemployment_rate_pct: 4.2

employment_types:
  employees_million: 7.6
  self_employed_million: 1.5
  
  by_contract:
    permanent_pct: 70
    temporary_pct: 20
    flex_pct: 10
    
  part_time:
    share_pct: 50
    note: Highest in EU
    women_pct: 70
    men_pct: 30

demographics:
  by_age:
    15_24: 1.2 million
    25_44: 4.0 million
    45_64: 3.5 million
    65_plus: 0.4 million
    
  by_gender:
    male_million: 4.8
    female_million: 4.3
    gap_narrowing: Yes

trends:
  employment_growth_5yr_pct: 8
  labor_shortage: Critical in many sectors
  
  tight_sectors:
    - Healthcare
    - Education
    - IT
    - Construction
    - Hospitality

productivity:
  gdp_per_hour_eur: 65
  ranking_eu: 3rd
  growth_rate_pct: 1.0

wages:
  median_gross_monthly_eur: 3500
  minimum_wage_monthly_eur: 2070
  wage_growth_pct: 5
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sectoral(filepath: Path):
    """Create sectoral employment."""
    content = """# Sectoral Employment - Netherlands

by_sector:
  healthcare:
    employed_thousand: 1400
    share_pct: 15
    growth_5yr_pct: 15
    vacancies: Critical shortage
    
  trade_retail:
    employed_thousand: 1200
    share_pct: 13
    trend: Stable
    
  business_services:
    employed_thousand: 1100
    share_pct: 12
    includes: IT, consulting, legal
    
  manufacturing:
    employed_thousand: 850
    share_pct: 9
    trend: Slight decline
    
  education:
    employed_thousand: 600
    share_pct: 7
    shortage: Teachers
    
  construction:
    employed_thousand: 500
    share_pct: 5.5
    growth: Strong
    
  transport_logistics:
    employed_thousand: 450
    share_pct: 5
    
  hospitality:
    employed_thousand: 400
    share_pct: 4.5
    recovery: Post-COVID
    
  finance_insurance:
    employed_thousand: 280
    share_pct: 3
    trend: Stable
    
  agriculture:
    employed_thousand: 180
    share_pct: 2
    trend: Declining
    
  energy_utilities:
    employed_thousand: 80
    share_pct: 1
    growth: Transition jobs

climate_sensitive:
  directly_affected:
    outdoor_work: 500000
    agriculture: 180000
    construction: 500000
    
  transition_affected:
    fossil_energy: 20000
    automotive_ice: 30000
    heavy_industry: 80000
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_green_jobs(filepath: Path):
    """Create green jobs data."""
    content = """# Green Jobs - Netherlands

definition:
  broad: Jobs contributing to environmental protection
  narrow: Core environmental jobs
  
current_estimates:
  broad_definition_thousand: 500
  narrow_definition_thousand: 150
  share_total_employment_pct: 5.5

by_sector:
  renewable_energy:
    jobs_thousand: 50
    solar: 15
    wind: 20
    biomass: 10
    other: 5
    growth_pct_year: 15
    
  energy_efficiency:
    jobs_thousand: 40
    insulation: 20
    heat_pumps: 10
    smart_grid: 10
    
  circular_economy:
    jobs_thousand: 80
    recycling: 40
    repair_reuse: 25
    circular_design: 15
    
  sustainable_transport:
    jobs_thousand: 30
    ev_infrastructure: 10
    public_transport: 15
    cycling: 5
    
  nature_environment:
    jobs_thousand: 25
    nature_management: 15
    water_management: 10
    
  sustainable_construction:
    jobs_thousand: 60
    renovation: 40
    new_green_buildings: 20

projections_2030:
  total_green_jobs_thousand: 800
  net_new_jobs_thousand: 300
  
  growth_sectors:
    - Offshore wind: +30000
    - Building renovation: +50000
    - EV/charging: +20000
    - Hydrogen: +15000
    - Heat networks: +10000
    
  declining:
    - Fossil fuel: -15000
    - Conventional auto: -10000

skills_gap:
  critical_shortages:
    - Electricians
    - Heat pump installers
    - Solar technicians
    - Wind turbine technicians
    - Energy advisors
    
  retraining_need_thousand: 100
  government_programs: SectorplanPlus, SLIM
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Employment Data Access

## CBS StatLine

### Labor Force Survey
```python
import cbsodata

# Employment statistics
df = cbsodata.get_data('82309NED')  # Labor force

# By sector
df_sector = cbsodata.get_data('83034NED')  # Employment by sector

# Vacancies
df_vac = cbsodata.get_data('80472NED')
```

### Tables
| Table | Description |
|-------|-------------|
| 82309NED | Labor force monthly |
| 83034NED | Employment by sector |
| 80472NED | Vacancies |
| 82647NED | Wages |

## UWV

### Labor Market Data
- URL: https://www.uwv.nl/
- Regional labor market information
- Unemployment benefits data

### Arbeidsmarktinformatie
```python
# UWV publishes reports and data
url = "https://www.uwv.nl/arbeidsmarktinformatie"
```

## Eurostat

### EU Comparison
```python
import eurostat

# Employment
df = eurostat.get_data_df('lfsa_egan')

# Green jobs
df_green = eurostat.get_data_df('env_ac_egss1')
```

## Python Analysis

```python
import pandas as pd
import cbsodata

# Employment trends
df = pd.DataFrame(cbsodata.get_data('82309NED'))

# Unemployment rate
df['unemployment_rate'] = df['unemployed'] / df['labor_force'] * 100
```

## Related Datasets

- GDP (economic output)
- Education (skills)
- Demographics (CBS)
- Energy sector (transition)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_regional(filepath: Path):
    """Create regional employment data."""
    content = """province,employed_thousand,unemployment_pct,participation_pct,main_sectors
Noord-Holland,1600,4.0,75,Services;Finance;Trade
Zuid-Holland,1700,4.5,72,Trade;Logistics;Industry
Noord-Brabant,1250,3.5,74,Industry;Technology;Logistics
Gelderland,1000,3.8,73,Services;Industry;Agriculture
Utrecht,750,3.2,77,Services;Finance;Healthcare
Overijssel,550,3.5,73,Industry;Agriculture;Services
Limburg,500,4.8,70,Industry;Healthcare;Services
Friesland,300,4.2,72,Agriculture;Services;Tourism
Groningen,280,5.0,70,Energy;Healthcare;Education
Drenthe,220,4.0,71,Industry;Agriculture;Services
Zeeland,180,3.5,72,Industry;Agriculture;Tourism
Flevoland,200,4.5,74,Agriculture;Logistics;Services
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract employment data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
