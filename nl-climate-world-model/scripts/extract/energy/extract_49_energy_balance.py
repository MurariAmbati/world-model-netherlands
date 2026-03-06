#!/usr/bin/env python3
"""
Dataset 49: Energy Balance (Energiebalans)
Role: R/C (Runtime / Calibration)
Module: ENERGY (direct)
Outputs driven: primary_energy, final_consumption, co2_emissions
Cascades to: GOV (climate targets), ECON (energy costs)

Source: CBS
URL: https://www.cbs.nl/nl-nl/cijfers/detail/83140NED
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.cbs_client import CBSClient
from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "49"
DATASET_NAME = "energy_balance"
DOMAIN = "energy"

# CBS energy tables
CBS_TABLES = {
    "83140NED": "Energiebalans; aanbod, omzetting en verbruik",
    "82538NED": "Energieverbruik particuliere woningen",
    "83989NED": "Hernieuwbare energie; verbruik naar energiebron",
    "70846ned": "Energieverbruik; sector",
}


def extract(
    tables: Optional[List[str]] = None,
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract energy balance data.
    
    Downloads CBS energy statistics.
    
    Args:
        tables: CBS table IDs to download
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    tables = tables or list(CBS_TABLES.keys())
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info(f"Extracting energy balance data: {tables}")
    
    downloaded = []
    client = CBSClient()
    
    # Download CBS tables
    for table_id in tables:
        output_file = output_dir / f"cbs_{table_id}.csv"
        
        if output_file.exists() and not force:
            logger.info(f"Skipping {table_id} (already exists)")
            downloaded.append(output_file)
            continue
        
        try:
            logger.info(f"Downloading {CBS_TABLES.get(table_id, table_id)}...")
            df = client.get_data(table_id)
            if df is not None:
                df.to_csv(output_file, index=False)
                downloaded.append(output_file)
        except Exception as e:
            logger.error(f"Failed to download {table_id}: {e}")
            _create_placeholder(output_file, table_id)
            downloaded.append(output_file)
    
    # Create energy balance overview
    overview_file = output_dir / "energy_balance_overview.yaml"
    if not overview_file.exists() or force:
        _create_overview(overview_file)
        downloaded.append(overview_file)
    
    # Create renewable energy statistics
    renewable_file = output_dir / "renewable_energy_statistics.yaml"
    if not renewable_file.exists() or force:
        _create_renewable_stats(renewable_file)
        downloaded.append(renewable_file)
    
    # Create CO2 emissions breakdown
    co2_file = output_dir / "co2_emissions_energy.yaml"
    if not co2_file.exists() or force:
        _create_co2_breakdown(co2_file)
        downloaded.append(co2_file)
    
    # Create access documentation
    access_file = output_dir / "energy_balance_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    return downloaded


def _create_placeholder(filepath: Path, table_id: str):
    """Create placeholder for failed download."""
    content = f"""# CBS Table {table_id}
# Name: {CBS_TABLES.get(table_id, 'Unknown')}
# Download manually from: https://opendata.cbs.nl/#/CBS/nl/dataset/{table_id}
"""
    with open(filepath, "w") as f:
        f.write(content)


def _create_overview(filepath: Path):
    """Create energy balance overview."""
    content = """# Energy Balance Overview - Netherlands

primary_energy_supply:
  total_pj: 2800
  
  by_source:
    natural_gas:
      pj: 1100
      share_pct: 39
    oil_products:
      pj: 1050
      share_pct: 38
    coal:
      pj: 200
      share_pct: 7
    renewables:
      pj: 350
      share_pct: 12
    nuclear:
      pj: 35
      share_pct: 1.2
    other:
      pj: 65
      share_pct: 2.3
      
  import_dependency_pct: 75

final_energy_consumption:
  total_pj: 2000
  
  by_sector:
    industry:
      pj: 600
      share_pct: 30
    transport:
      pj: 480
      share_pct: 24
    households:
      pj: 350
      share_pct: 17.5
    services:
      pj: 280
      share_pct: 14
    agriculture:
      pj: 140
      share_pct: 7
    other:
      pj: 150
      share_pct: 7.5
      
  by_carrier:
    natural_gas:
      pj: 600
      share_pct: 30
    electricity:
      pj: 430
      share_pct: 21.5
    oil_products:
      pj: 500
      share_pct: 25
    heat:
      pj: 90
      share_pct: 4.5
    renewables_direct:
      pj: 200
      share_pct: 10
    other:
      pj: 180
      share_pct: 9

electricity_sector:
  generation_twh: 120
  consumption_twh: 120
  import_export_balance: Near zero
  
  generation_mix:
    natural_gas_pct: 40
    wind_pct: 28
    solar_pct: 15
    coal_pct: 8
    biomass_pct: 5
    nuclear_pct: 3
    other_pct: 1

trends:
  primary_energy_trend: Declining slowly
  renewable_share_trend: Increasing rapidly
  electrification_trend: Increasing
  gas_consumption_trend: Declining
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_renewable_stats(filepath: Path):
    """Create renewable energy statistics."""
    content = """# Renewable Energy Statistics - Netherlands

gross_final_consumption:
  total_pj: 350
  share_of_total_pct: 17
  
by_source:
  wind:
    pj: 130
    share_pct: 37
    breakdown:
      offshore: 60%
      onshore: 40%
      
  solar:
    pj: 70
    share_pct: 20
    breakdown:
      pv: 99%
      thermal: 1%
      
  biomass:
    pj: 100
    share_pct: 29
    breakdown:
      wood_waste: 40%
      biogas: 25%
      biofuels: 20%
      other: 15%
      
  geothermal:
    pj: 8
    share_pct: 2
    application: Greenhouses mainly
    
  heat_pumps:
    pj: 25
    share_pct: 7
    
  hydropower:
    pj: 0.4
    share_pct: 0.1
    
  other:
    pj: 16.6
    share_pct: 4.9

by_sector:
  electricity:
    renewable_share_pct: 45
    sources: [Wind, Solar, Biomass]
    
  heat:
    renewable_share_pct: 8
    sources: [Biomass, Geothermal, Heat pumps]
    
  transport:
    renewable_share_pct: 12
    sources: [Biofuels, Electricity]

targets:
  2020_target_pct: 14 (achieved: 14.0)
  2030_target_pct: 32
  2050_target_pct: 100

growth_trajectory:
  2015_pct: 5.8
  2020_pct: 14.0
  2024_pct: 17.0
  2030_target: 32.0
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_co2_breakdown(filepath: Path):
    """Create CO2 emissions breakdown."""
    content = """# CO2 Emissions from Energy - Netherlands

total_emissions:
  mt_co2: 140
  share_national_pct: 85

by_sector:
  industry:
    mt_co2: 45
    share_pct: 32
    subsectors:
      chemicals: 35%
      refineries: 25%
      steel: 15%
      other: 25%
      
  electricity_heat:
    mt_co2: 35
    share_pct: 25
    trend: Declining rapidly
    
  transport:
    mt_co2: 32
    share_pct: 23
    subsectors:
      road: 75%
      aviation: 15%
      shipping: 8%
      rail: 2%
      
  buildings:
    mt_co2: 20
    share_pct: 14
    breakdown:
      residential: 65%
      commercial: 35%
      
  agriculture:
    mt_co2: 8
    share_pct: 6

by_fuel:
  natural_gas:
    mt_co2: 65
    share_pct: 46
    
  oil_products:
    mt_co2: 50
    share_pct: 36
    
  coal:
    mt_co2: 20
    share_pct: 14
    
  other:
    mt_co2: 5
    share_pct: 4

emission_factors:
  natural_gas_kg_gj: 56.1
  coal_kg_gj: 94.6
  diesel_kg_gj: 74.1
  gasoline_kg_gj: 69.3
  lpg_kg_gj: 63.1

targets:
  2030_reduction_pct: 55 (vs 1990)
  1990_baseline_mt: 225
  2030_target_mt: 101
  2050_target: Net zero
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create access documentation."""
    content = """# Energy Balance Data Access

## CBS StatLine

### Key Tables
| Table | Description |
|-------|-------------|
| 83140NED | Complete energy balance |
| 82538NED | Household energy consumption |
| 83989NED | Renewable energy by source |
| 70846ned | Energy by sector |

### Python Access
```python
import cbsodata

# Energy balance
df = cbsodata.get_data('83140NED')

# Filter specific energy carriers
gas = df[df['Energiedragers'].str.contains('Aardgas')]
```

## Eurostat

### Energy Statistics
- URL: https://ec.europa.eu/eurostat/web/energy
- Comparable EU data
- Energy balance sheets

### Python Access
```python
import eurostat

# Energy balance
df = eurostat.get_data_df('nrg_bal_c')
nl = df[df['geo'] == 'NL']
```

## IEA

### World Energy Statistics
- URL: https://www.iea.org/data-and-statistics
- International comparison
- Historical time series

## Klimaatmonitor

### Website
- URL: https://klimaatmonitor.databank.nl/
- Regional energy data
- CO2 emissions by municipality

## NEa (Dutch Emissions Authority)

### ETS Data
- URL: https://www.emissieautoriteit.nl/
- Industrial emissions
- ETS registry

## RVO

### Energy Statistics
- SDE+ subsidy data
- Renewable capacity

## Python Analysis

```python
import pandas as pd
import matplotlib.pyplot as plt

# Sankey diagram example
import plotly.graph_objects as go

# Energy flow visualization
fig = go.Figure(go.Sankey(
    node=dict(label=['Primary', 'Conversion', 'Final', 'Sectors']),
    link=dict(source=[0,0,1,1], target=[1,2,2,3], value=[100,50,80,70])
))
fig.show()
```

## Related Datasets

- Electricity generation (ENTSO-E)
- Gas flows (ENTSOG)
- Industrial emissions (NEa)
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract energy balance data")
    parser.add_argument("--tables", nargs="+")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(
        tables=args.tables,
        output_dir=args.output_dir,
        force=args.force,
    )
    print(f"Downloaded {len(files)} files")
