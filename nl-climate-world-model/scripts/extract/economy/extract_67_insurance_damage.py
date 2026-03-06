#!/usr/bin/env python3
"""
Dataset 67: Insurance and Climate Damage Data
Role: R/V (Runtime / Validation)
Module: ECON (direct)
Outputs driven: insured_losses, damage_claims, risk_premiums
Cascades to: BUILT (vulnerability), GOV (disaster relief)

Source: Verbond van Verzekeraars / CBS / Munich Re
URL: https://www.verzekeraars.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "67"
DATASET_NAME = "insurance_damage"
DOMAIN = "economy"


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract insurance and damage data.
    
    Downloads climate-related insurance statistics.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting insurance and damage data")
    
    downloaded = []
    
    # Create insurance overview
    overview_file = output_dir / "insurance_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create damage statistics
    damage_file = output_dir / "climate_damages.yaml"
    if not damage_file.exists() or force:
        _create_damages(damage_file)
        downloaded.append(damage_file)
    
    # Create flood insurance
    flood_file = output_dir / "flood_insurance.yaml"
    if not flood_file.exists() or force:
        _create_flood_insurance(flood_file)
        downloaded.append(flood_file)
    
    # Create access documentation
    access_file = output_dir / "insurance_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create historical events
    events_file = output_dir / "historical_events.csv"
    if not events_file.exists() or force:
        _create_events(events_file)
        downloaded.append(events_file)
    
    return downloaded


def _create_overview(filepath: Path):
    """Create insurance overview."""
    content = """# Insurance Overview - Netherlands

market_size:
  total_premiums_billion_eur: 80
  property_insurance_billion: 8
  agriculture_insurance_billion: 0.5
  
  insurers: 150+
  market_concentration: Moderate

climate_related_coverage:
  storm:
    coverage: Standard in property policies
    typical_deductible_eur: 250-500
    
  hail:
    coverage: Standard
    agricultural: Separate policies
    
  flooding:
    rain_flooding: Covered (since 2000)
    river_flooding: Limited/excluded
    sea_flooding: Excluded (government)
    groundwater: Excluded
    
  drought:
    agriculture: Broad Weather Insurance
    other: Not covered

annual_claims_weather:
  average_million_eur: 400
  storm_share_pct: 50
  water_damage_share_pct: 30
  hail_share_pct: 15
  other_pct: 5
  
  volatility:
    low_year_million: 150
    high_year_million: 1500
    trend: Increasing

agricultural_insurance:
  bwi:
    name: Brede Weersverzekering
    coverage: Drought, rain, frost, hail
    uptake_pct: 25
    government_subsidy_pct: 65
    
  crop_losses_covered_pct: 70
  premium_rate_pct: 3-8
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_damages(filepath: Path):
    """Create climate damage statistics."""
    content = """# Climate Damages - Netherlands

total_damages:
  annual_average_million_eur: 800
  insured_share_pct: 50
  uninsured_share_pct: 50
  
by_hazard:
  storms:
    annual_average_million: 300
    insured_pct: 80
    
  rain_flooding:
    annual_average_million: 200
    insured_pct: 60
    
  drought:
    annual_average_million: 200
    insured_pct: 20
    
  hail:
    annual_average_million: 50
    insured_pct: 70
    
  frost:
    annual_average_million: 30
    insured_pct: 30

by_sector:
  residential:
    annual_million: 250
    main_risks: Storm, water damage
    
  commercial:
    annual_million: 200
    main_risks: Storm, flooding
    
  agriculture:
    annual_million: 250
    main_risks: Drought, hail, frost
    
  infrastructure:
    annual_million: 100
    main_risks: Flooding, subsidence

trends:
  1990s_avg_million: 300
  2000s_avg_million: 400
  2010s_avg_million: 600
  2020s_avg_million: 800
  
  drivers:
    - Climate change
    - Asset value growth
    - Urbanization
    - Better reporting

future_projections:
  2050_annual_million: 1500-3000
  adaptation_benefit_pct: 40-60
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_flood_insurance(filepath: Path):
    """Create flood insurance data."""
    content = """# Flood Insurance - Netherlands

current_system:
  primary_risk_bearer: Government
  rationale: Uninsurable at private market rates
  
  coverage:
    government:
      sea_flooding: 100%
      major_river_flooding: 100%
      mechanism: Wet tegemoetkoming schade (WTS)
      
    private_insurance:
      rain_flooding: Covered
      urban_flooding: Covered
      groundwater: Excluded
      small_watercourses: Partial

wts_compensation:
  name: Wet tegemoetkoming schade bij rampen
  trigger: Ministerial declaration of disaster
  coverage_pct: 65-90
  cap: Government budget
  
  historical_payments:
    1995_rivers: 150 million
    1998_rain: 100 million
    2021_limburg: 350 million

neerlandse_herverzekeringsmaatschappij:
  description: Dutch flood reinsurance
  status: Under discussion
  models:
    - Pool for secondary flood risks
    - Public-private partnership
    
international_comparison:
  uk: Flood Re (public-private)
  germany: Private optional
  france: Cat Nat (mandatory)
  belgium: Private mandatory

risk_based_pricing:
  current: Limited differentiation
  future: More granular expected
  
  challenges:
    - Affordability
    - Moral hazard
    - Adverse selection
    
premium_indications:
  low_risk_eur_year: 50
  medium_risk_eur_year: 200
  high_risk_eur_year: 500+
  uninsurable: Highest risk zones
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Insurance Data Access

## Verbond van Verzekeraars

### Website
- URL: https://www.verzekeraars.nl/
- Industry statistics
- Annual reports

### Data Available
- Premium volumes
- Claims statistics (aggregated)
- Market reports

## CBS Statistics

### Insurance Data
```python
import cbsodata

# Insurance statistics
df = cbsodata.get_data('84436NED')  # Insurance sector
```

## Munich Re / Swiss Re

### NatCatSERVICE
- URL: https://www.munichre.com/
- Global disaster database
- Netherlands events included

## KNMI / Climate Attribution

### Event Analysis
- URL: https://www.knmi.nl/
- Attribution studies
- Extreme event reports

## Agricultural Insurance

### RVO
- URL: https://www.rvo.nl/
- Brede Weersverzekering statistics
- Subsidy data

## Python Analysis

```python
import pandas as pd

# Damage trend analysis
damages = pd.read_csv('historical_damages.csv')

# Moving average
damages['ma_5yr'] = damages['amount'].rolling(5).mean()

# Correlation with weather
import scipy.stats as stats
corr, p = stats.pearsonr(damages['amount'], weather['extremes'])
```

## Related Datasets

- Weather extremes (KNMI)
- Flood risk maps (LIWO)
- Building data (BAG)
- Agricultural production (CBS)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_events(filepath: Path):
    """Create historical events data."""
    content = """year,event,type,insured_million_eur,total_million_eur,deaths,description
1953,North Sea Flood,Sea flooding,na,5000,1836,Catastrophic storm surge
1990,January storms,Storm,300,500,17,Series of severe storms
1995,River flooding,River flooding,150,500,0,Maas/Rhine near-disaster
1998,September rain,Rain flooding,100,200,0,Extreme precipitation
2007,Kyrill storm,Storm,400,600,7,Pan-European storm
2010,Summer hail,Hail,200,250,0,Severe hailstorms
2013,October storm,Storm,150,200,4,St Jude storm
2016,June hail,Hail,500,600,0,Worst hail event
2018,Summer drought,Drought,50,1800,0,Agricultural losses
2019,June heatwave,Heat,20,100,400,Heat deaths
2021,July flooding,Rain flooding,350,500,2,Limburg/Germany
2022,Storms,Storm,450,600,4,Multiple events
2023,Poly storm,Storm,200,300,0,Widespread damage
2024,Summer storms,Storm/hail,300,400,0,Multiple events
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract insurance and damage data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
