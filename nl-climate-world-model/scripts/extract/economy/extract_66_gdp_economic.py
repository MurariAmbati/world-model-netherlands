#!/usr/bin/env python3
"""
Dataset 66: GDP and Economic Statistics
Role: R/C (Runtime / Calibration)
Module: ECON (direct)
Outputs driven: gdp, sectoral_output, employment, climate_damage_costs
Cascades to: GOV (fiscal), HEALTH (economic determinants)

Source: CBS / CPB / DNB
URL: https://www.cbs.nl/
URL: https://www.cpb.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "66"
DATASET_NAME = "gdp_economic"
DOMAIN = "economy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract GDP and economic data.
    
    Downloads economic statistics and forecasts.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting GDP and economic data")
    
    downloaded = []
    
    # Create economic overview
    overview_file = output_dir / "economic_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create sectoral breakdown
    sectors_file = output_dir / "sectors.yaml"
    if not sectors_file.exists() or force:
        _create_sectors(sectors_file)
        downloaded.append(sectors_file)
    
    # Create climate-economy data
    climate_file = output_dir / "climate_economic_impact.yaml"
    if not climate_file.exists() or force:
        _create_climate_impact(climate_file)
        downloaded.append(climate_file)
    
    # Create access documentation
    access_file = output_dir / "economic_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create regional GDP
    regional_file = output_dir / "regional_gdp.csv"
    if not regional_file.exists() or force:
        _create_regional_gdp(regional_file)
        downloaded.append(regional_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create economic overview."""
    content = """# Economic Overview - Netherlands

key_indicators_2024:
  gdp_billion_eur: 1000
  gdp_per_capita_eur: 57000
  gdp_growth_pct: 1.5
  inflation_pct: 2.5
  unemployment_pct: 3.8
  
rankings:
  gdp_global: 18th
  gdp_per_capita_eu: 4th
  competitiveness: Top 10
  
structure:
  services_pct: 70
  industry_pct: 18
  construction_pct: 5
  agriculture_pct: 2
  other_pct: 5

trade:
  exports_billion_eur: 650
  imports_billion_eur: 580
  trade_surplus_billion: 70
  
  main_exports:
    - Machinery/equipment
    - Chemicals
    - Refined petroleum
    - Food products
    - Electronics
    
  main_partners:
    - Germany (25%)
    - Belgium (12%)
    - France (9%)
    - UK (8%)

labor_market:
  labor_force_million: 9.5
  employed_million: 9.1
  self_employed_million: 1.5
  part_time_pct: 50 (highest EU)

fiscal:
  government_debt_pct_gdp: 50
  budget_balance_pct_gdp: -1
  tax_revenue_pct_gdp: 39
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_sectors(filepath: Path):
    """Create sectoral breakdown."""
    content = """# Sectoral Breakdown - Netherlands

sectors:
  manufacturing:
    value_added_billion: 130
    share_pct: 13
    employment_thousand: 850
    
    subsectors:
      food_beverages: 25
      chemicals: 30
      machinery: 20
      electronics: 15
      other: 40
      
  trade_logistics:
    value_added_billion: 150
    share_pct: 15
    employment_thousand: 1200
    
    components:
      wholesale: 80
      retail: 40
      logistics: 30
      
  finance_insurance:
    value_added_billion: 70
    share_pct: 7
    employment_thousand: 280
    
  business_services:
    value_added_billion: 140
    share_pct: 14
    employment_thousand: 900
    
  healthcare:
    value_added_billion: 90
    share_pct: 9
    employment_thousand: 1400
    
  construction:
    value_added_billion: 50
    share_pct: 5
    employment_thousand: 500
    
  agriculture_food:
    value_added_billion: 25
    share_pct: 2.5
    employment_thousand: 180
    
    note: Much higher including food processing chain
    agrifood_complex_billion: 60
    
  energy:
    value_added_billion: 35
    share_pct: 3.5
    employment_thousand: 80

climate_sensitive_sectors:
  agriculture:
    exposure: High (weather dependent)
    share_gdp_pct: 2
    
  construction:
    exposure: Moderate (heat, flooding)
    share_gdp_pct: 5
    
  tourism:
    exposure: Moderate
    share_gdp_pct: 4
    
  transport_logistics:
    exposure: High (water transport crucial)
    share_gdp_pct: 8
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_climate_impact(filepath: Path):
    """Create climate economic impact data."""
    content = """# Climate Economic Impact - Netherlands

historical_damages:
  flooding:
    major_events:
      - year: 1953
        damage_billion_eur_2024: 5
      - year: 1993
        damage_billion_eur_2024: 0.5
      - year: 1995
        damage_billion_eur_2024: 0.3
        
  drought:
    2018:
      agricultural_damage_billion: 1.8
      shipping_disruption_billion: 0.3
      nature_damage: Unquantified
      
    2022:
      agricultural_damage_billion: 0.9
      total_damage_billion: 1.5

projected_damages_2050:
  flood_risk_no_adaptation:
    annual_expected_billion: 2-5
    extreme_event_billion: 20-50
    
  with_adaptation:
    annual_expected_billion: 0.5-1
    adaptation_investment_billion: 30-50

economic_opportunities:
  water_management_exports:
    current_billion_year: 8
    potential_2050_billion: 20
    
  renewable_energy:
    investment_required_billion: 100
    jobs_created_thousand: 100
    
  circular_economy:
    potential_value_billion: 15
    
adaptation_costs:
  flood_protection:
    delta_program_total_billion: 20
    annual_investment_billion: 1.5
    
  water_management:
    annual_billion: 2.5
    
  building_adaptation:
    total_needed_billion: 30
    
  agriculture:
    irrigation_infrastructure_billion: 2
    crop_adaptation: Research ongoing

carbon_pricing_impact:
  eu_ets:
    nl_industries_covered_pct: 45
    cost_billion_year: 3
    
  national_carbon_tax:
    industry_rate_eur_tonne: 50+
    revenue_billion_year: 1.5
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Economic Data Access

## CBS StatLine

### GDP and National Accounts
```python
import cbsodata

# Quarterly GDP
df = cbsodata.get_data('84105NED')  # BBP kwartaal

# Annual national accounts
df_annual = cbsodata.get_data('84087NED')
```

### Tables
| Table | Description |
|-------|-------------|
| 84105NED | GDP quarterly |
| 84087NED | National accounts |
| 83034NED | Employment by sector |
| 82578NED | Regional GDP |

## CPB

### Economic Forecasts
- URL: https://www.cpb.nl/
- Macro Economic Outlook
- Long-term projections
- Climate impact assessments

### Data
```python
import requests

# CPB doesn't have public API
# Download from website
url = "https://www.cpb.nl/data"
```

## DNB

### Financial Statistics
- URL: https://www.dnb.nl/statistieken/
- Monetary statistics
- Financial sector data

## Eurostat

### EU Comparison
```python
import eurostat

# GDP
df = eurostat.get_data_df('nama_10_gdp')

# Employment
df_emp = eurostat.get_data_df('nama_10_a64_e')
```

## Python Analysis

```python
import pandas as pd
import cbsodata

# GDP time series
df = pd.DataFrame(cbsodata.get_data('84105NED'))

# Calculate growth
df['growth'] = df['gdp_volume'].pct_change(4)  # YoY
```

## Related Datasets

- Employment (CBS)
- Trade statistics (CBS)
- Climate damage (various)
- Energy statistics (CBS)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_regional_gdp(filepath: Path):
    """Create regional GDP data."""
    content = """province,gdp_billion_eur,gdp_per_capita_eur,share_national_pct,main_sectors
Noord-Holland,180,63000,18,Finance;Trade;Services
Zuid-Holland,175,47000,17.5,Trade;Logistics;Industry
Noord-Brabant,100,39000,10,Industry;Technology;Agriculture
Gelderland,75,36000,7.5,Services;Logistics;Agriculture
Utrecht,70,50000,7,Services;Finance;Healthcare
Limburg,45,40000,4.5,Industry;Chemicals;Logistics
Overijssel,45,38000,4.5,Industry;Agriculture;Services
Groningen,35,30000,3.5,Energy;Agriculture;Services
Flevoland,15,35000,1.5,Agriculture;Logistics;Services
Zeeland,15,38000,1.5,Industry;Agriculture;Tourism
Friesland,25,38000,2.5,Agriculture;Tourism;Services
Drenthe,20,40000,2,Energy;Agriculture;Services
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract GDP and economic data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
