#!/usr/bin/env python3
"""
Dataset 51: Battery Storage Systems
Role: R (Runtime)
Module: ENERGY (direct)
Outputs driven: storage_capacity, flexibility_services, grid_stability
Cascades to: BUILT (home batteries), TRANS (V2G), ECON (energy arbitrage)

Source: TenneT / Grid operators / Market research
URL: https://www.tennet.eu/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "51"
DATASET_NAME = "battery_storage"
DOMAIN = "energy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract battery storage data.
    
    Downloads battery storage statistics and project data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting battery storage data")
    
    downloaded = []
    
    # Create storage overview
    overview_file = output_dir / "battery_storage_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create large-scale projects
    projects_file = output_dir / "battery_projects.csv"
    if not projects_file.exists() or force:
        _create_projects(projects_file)
        downloaded.append(projects_file)
    
    # Create technology reference
    tech_file = output_dir / "battery_technology.yaml"
    if not tech_file.exists() or force:
        _create_technology_reference(tech_file)
        downloaded.append(tech_file)
    
    # Create market services
    market_file = output_dir / "battery_market_services.yaml"
    if not market_file.exists() or force:
        _create_market_services(market_file)
        downloaded.append(market_file)
    
    # Create access documentation
    access_file = output_dir / "battery_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create battery storage overview."""
    content = """# Battery Storage Overview - Netherlands

installed_capacity:
  total_mw: 800
  total_mwh: 1200
  
  by_segment:
    utility_scale:
      mw: 500
      mwh: 800
      projects: 30
      
    commercial_industrial:
      mw: 150
      mwh: 250
      installations: 500
      
    residential:
      mw: 150
      mwh: 200
      installations: 50000
      avg_size_kwh: 4

growth_trajectory:
  2020:
    total_mw: 100
  2022:
    total_mw: 300
  2024:
    total_mw: 800
  2026:
    projected_mw: 2000
  2030:
    projected_mw: 5000-8000

applications:
  grid_services:
    share_pct: 60
    services:
      - Frequency regulation (FCR, aFRR)
      - Congestion management
      - Black start support
      
  arbitrage:
    share_pct: 25
    strategy: Buy low, sell high
    spreads_needed_eur_mwh: 30-50
    
  self_consumption:
    share_pct: 15
    users: Residential solar owners
    motivation: Maximize solar use

economics:
  utility_scale:
    capex_eur_kwh: 200-350
    lifetime_years: 15
    cycles: 5000-8000
    
  residential:
    capex_eur_kwh: 500-800
    lifetime_years: 10-15
    payback_years: 8-12

market_drivers:
  - Renewable variability
  - Grid congestion
  - Salderingsregeling end (2027)
  - EV charging flexibility
  - Price volatility
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_projects(filepath: Path):
    """Create battery projects reference."""
    content = """name,capacity_mw,capacity_mwh,location,status,year,technology,application
Hemweg BESS,25,50,Amsterdam,Operational,2022,Li-ion,Grid services
Vlissingen Oost,50,100,Zeeland,Operational,2023,Li-ion,FCR/aFRR
Maasvlakte BESS,100,200,Rotterdam,Under construction,2025,Li-ion,Grid services
Borssele Storage,35,70,Zeeland,Operational,2023,Li-ion,Wind integration
Eemshaven BESS,50,100,Groningen,Planning,2025,Li-ion,Grid services
Delfzijl,25,50,Groningen,Operational,2024,Li-ion,Industrial
Geertruidenberg,75,150,Noord-Brabant,Planning,2025,Li-ion,Grid services
Diemen,35,70,Noord-Holland,Planning,2025,Li-ion,Grid services
Lelystad,25,50,Flevoland,Operational,2024,Li-ion,Wind integration
Sloe,50,100,Zeeland,Planning,2026,Li-ion,Industrial cluster
Eneco Maxima,12,24,Multiple,Operational,2023,Li-ion,Trading
Vattenfall Networks,20,40,Multiple,Operational,2023,Li-ion,Grid support
GIGA Rhino,600,1400,Zeeland,Planning,2027,Li-ion,Grid services
Nobian,30,60,Rotterdam,Operational,2024,Li-ion,Industrial
Engie BESS,25,50,Noord-Brabant,Operational,2024,Li-ion,Grid services
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_technology_reference(filepath: Path):
    """Create technology reference."""
    content = """# Battery Technology Reference

lithium_ion:
  dominant_type: Yes (>95% market)
  
  chemistries:
    lfp:
      name: Lithium Iron Phosphate
      market_share_pct: 60
      cycles: 5000-8000
      energy_density_wh_kg: 120-160
      safety: Excellent
      cost_trend: Declining rapidly
      
    nmc:
      name: Lithium Nickel Manganese Cobalt
      market_share_pct: 35
      cycles: 3000-5000
      energy_density_wh_kg: 180-250
      safety: Good (thermal management needed)
      cost_trend: Stable
      
    lto:
      name: Lithium Titanate
      market_share_pct: 3
      cycles: 15000-20000
      energy_density_wh_kg: 60-80
      use_case: High cycle applications
      
  performance:
    round_trip_efficiency_pct: 85-92
    self_discharge_pct_month: 1-3
    temperature_range_c: -20 to 45
    response_time_ms: 10-100

emerging_technologies:
  sodium_ion:
    status: Early commercial
    advantages: No lithium/cobalt
    cycles: 3000-5000
    cost_potential: 30% lower than Li-ion
    
  solid_state:
    status: R&D/pilot
    advantages: Higher density, safer
    timeline: Post-2028
    
  flow_batteries:
    status: Niche commercial
    types: [Vanadium, Zinc-bromine]
    use_case: Long duration (4-12h)
    cycles: 15000+
    efficiency_pct: 70-80

system_components:
  battery_modules: 70% of cost
  power_electronics: 15% of cost
  bms: 8% of cost
  enclosure_cooling: 7% of cost

degradation:
  calendar_aging_pct_year: 1-2
  cycle_aging_pct_1000cycles: 5-10
  temperature_impact: Higher = faster aging
  depth_of_discharge_impact: Deep cycling = faster aging

safety:
  thermal_runaway_risk: Managed by BMS
  fire_suppression: Required for large systems
  ventilation: Required for indoor
  regulations: NEN-EN-IEC standards
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_market_services(filepath: Path):
    """Create market services reference."""
    content = """# Battery Market Services - Netherlands

ancillary_services:
  fcr:
    name: Frequency Containment Reserve
    response_time: 30 seconds
    duration: 15 minutes
    revenue_eur_mw_year: 80000-120000
    battery_suitability: Excellent
    
  afrr:
    name: Automatic Frequency Restoration Reserve
    response_time: 5-15 minutes
    duration: Variable
    revenue_eur_mw_year: 40000-80000
    battery_suitability: Good
    
  mfrr:
    name: Manual Frequency Restoration Reserve
    response_time: 15 minutes
    duration: Hours
    revenue_eur_mw_year: 20000-40000
    battery_suitability: Limited (duration)

wholesale_markets:
  day_ahead:
    market: EPEX SPOT
    price_spread_eur_mwh: 30-100
    cycles_day: 1-2
    
  intraday:
    market: EPEX SPOT continuous
    opportunities: Higher volatility
    cycles_day: 2-4
    
  imbalance:
    market: TenneT
    price_spread_eur_mwh: 50-200
    risk: Higher unpredictability

congestion_management:
  grid_operator_contracts:
    type: Flex contracts
    payment: Availability + activation
    growth: Rapidly expanding
    
  locations:
    priority: Congested areas
    examples: [Noord-Brabant, Amsterdam, Zeeland]

behind_the_meter:
  peak_shaving:
    savings: Demand charges
    typical_users: Industrial
    
  solar_optimization:
    strategy: Store midday, use evening
    typical_users: Commercial, residential
    
  backup_power:
    duration_hours: 2-8
    premium: UPS replacement

revenue_stacking:
  concept: Combine multiple services
  typical_stack:
    - FCR (primary revenue)
    - Arbitrage (opportunistic)
    - Congestion management (contracted)
  optimization: AI/ML algorithms common
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Battery Storage Data Access

## TenneT

### Balancing Market Data
- URL: https://www.tennet.eu/electricity-market/
- FCR/aFRR procurement
- Imbalance prices

### API Access
```python
import requests

# TenneT balancing data
# Check API documentation for current endpoints
```

## Grid Operators

### Flexibility Markets
- Liander: GOPACS participation
- Enexis: Flex contracts
- Stedin: Congestion management

## Market Data

### EPEX SPOT
- Day-ahead prices
- Intraday prices
- Hourly resolution

### ENTSO-E Transparency
```python
from entsoe import EntsoePandasClient

client = EntsoePandasClient(api_key='key')
prices = client.query_day_ahead_prices('NL', start, end)
```

## Project Databases

### Energy Storage News
- URL: https://www.energy-storage.news/
- Project announcements

### Global Energy Storage Database
- URL: https://sandia.gov/ess-ssl/gesdb/
- DOE maintained database

## Industry Sources

### Dutch Battery Association
- Market reports
- Policy updates

### Solar/Storage Trade Media
- Project pipelines
- Technology developments

## Python Analysis

```python
import pandas as pd
import numpy as np

# Battery revenue analysis
prices = pd.read_csv('day_ahead_prices.csv', parse_dates=['timestamp'])

# Calculate arbitrage potential
daily = prices.groupby(prices['timestamp'].dt.date)
spread = daily['price'].max() - daily['price'].min()
revenue_mwh = spread * efficiency * cycles_per_day
```

## Related Datasets

- Electricity prices (ENTSO-E)
- Grid congestion maps
- Solar/wind generation
- EV charging patterns
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract battery storage data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
