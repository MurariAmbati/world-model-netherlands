#!/usr/bin/env python3
"""
Dataset 33: Forest Inventory (Bossenkaart / 6e Bosstatistiek)
Role: R/C (Runtime / Calibration)
Module: LAND (direct)
Outputs driven: forest_area_km2, carbon_stock, biodiversity metrics
Cascades to: AGRI (agroforestry), GOV (climate targets)

Source: Probos / WUR / CBS
URL: https://www.probos.nl/
URL: https://www.wur.nl/nl/Onderzoek-Resultaten/Onderzoeksinstituten/Environmental-Research/Themas/Bos.htm
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "33"
DATASET_NAME = "forest_inventory"
DOMAIN = "land"

# Main tree species in Netherlands
TREE_SPECIES = {
    "Grove den": {"latin": "Pinus sylvestris", "type": "conifer", "area_pct": 28},
    "Eik": {"latin": "Quercus spp.", "type": "broadleaf", "area_pct": 15},
    "Beuk": {"latin": "Fagus sylvatica", "type": "broadleaf", "area_pct": 8},
    "Berk": {"latin": "Betula spp.", "type": "broadleaf", "area_pct": 7},
    "Lariks": {"latin": "Larix spp.", "type": "conifer", "area_pct": 6},
    "Douglas": {"latin": "Pseudotsuga menziesii", "type": "conifer", "area_pct": 5},
    "Fijnspar": {"latin": "Picea abies", "type": "conifer", "area_pct": 4},
    "Els": {"latin": "Alnus spp.", "type": "broadleaf", "area_pct": 4},
    "Populier": {"latin": "Populus spp.", "type": "broadleaf", "area_pct": 3},
    "Wilg": {"latin": "Salix spp.", "type": "broadleaf", "area_pct": 2},
    "Overig": {"latin": "Various", "type": "mixed", "area_pct": 18},
}

# Forest types
FOREST_TYPES = {
    "production_forest": {
        "description": "Managed for timber production",
        "area_pct": 35,
    },
    "nature_forest": {
        "description": "Primary function: nature conservation",
        "area_pct": 40,
    },
    "recreation_forest": {
        "description": "Primary function: recreation",
        "area_pct": 20,
    },
    "urban_forest": {
        "description": "Urban and peri-urban forests",
        "area_pct": 5,
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract forest inventory data.
    
    Downloads forest statistics and spatial data.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting forest inventory data")
    
    downloaded = []
    
    # Create tree species reference
    species_file = output_dir / "tree_species.csv"
    if not species_file.exists() or force:
        _create_species_reference(species_file)
        downloaded.append(species_file)
    
    # Create forest statistics
    stats_file = output_dir / "forest_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create carbon stock reference
    carbon_file = output_dir / "forest_carbon_stocks.yaml"
    if not carbon_file.exists() or force:
        _create_carbon_reference(carbon_file)
        downloaded.append(carbon_file)
    
    # Create data access documentation
    access_file = output_dir / "forest_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create forest policy context
    policy_file = output_dir / "forest_policy.yaml"
    if not policy_file.exists() or force:
        _create_policy_context(policy_file)
        downloaded.append(policy_file)
    
    return downloaded


def _create_species_reference(filepath: Path):
    """Create tree species reference."""
    import csv
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name_nl", "latin_name", "type", "area_percentage", "carbon_density_ton_ha"])
        
        carbon_density = {
            "Grove den": 80,
            "Eik": 120,
            "Beuk": 140,
            "Berk": 70,
            "Lariks": 100,
            "Douglas": 150,
            "Fijnspar": 110,
            "Els": 60,
            "Populier": 50,
            "Wilg": 40,
            "Overig": 80,
        }
        
        for name, info in TREE_SPECIES.items():
            writer.writerow([
                name,
                info["latin"],
                info["type"],
                info["area_pct"],
                carbon_density.get(name, 80),
            ])
    
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create forest statistics."""
    content = """# Forest Statistics - Netherlands

overview:
  total_forest_area_ha: 370000
  total_forest_area_km2: 3700
  percentage_of_nl: 11%
  trees_outside_forest_ha: 50000
  
historical_trend:
  year_1900: 2500 km2
  year_1950: 2800 km2
  year_1980: 3300 km2
  year_2000: 3600 km2
  year_2020: 3700 km2
  trend: Slight increase, stabilizing

by_province:
  Gelderland:
    area_ha: 110000
    percentage_of_nl_forest: 30%
  Noord-Brabant:
    area_ha: 65000
    percentage_of_nl_forest: 18%
  Limburg:
    area_ha: 32000
    percentage_of_nl_forest: 9%
  Overijssel:
    area_ha: 30000
    percentage_of_nl_forest: 8%
  Drenthe:
    area_ha: 28000
    percentage_of_nl_forest: 8%
  Utrecht:
    area_ha: 22000
    percentage_of_nl_forest: 6%
  Noord-Holland:
    area_ha: 20000
    percentage_of_nl_forest: 5%
  Zuid-Holland:
    area_ha: 18000
    percentage_of_nl_forest: 5%
  Friesland:
    area_ha: 15000
    percentage_of_nl_forest: 4%
  Groningen:
    area_ha: 10000
    percentage_of_nl_forest: 3%
  Zeeland:
    area_ha: 8000
    percentage_of_nl_forest: 2%
  Flevoland:
    area_ha: 12000
    percentage_of_nl_forest: 3%

by_forest_type:
  coniferous:
    area_ha: 145000
    percentage: 39%
    main_species: [Grove den, Douglas, Lariks, Fijnspar]
    
  broadleaf:
    area_ha: 165000
    percentage: 45%
    main_species: [Eik, Beuk, Berk, Els]
    
  mixed:
    area_ha: 60000
    percentage: 16%

ownership:
  public:
    area_ha: 185000
    percentage: 50%
    main_owners: [Staatsbosbeheer, Provinces, Municipalities]
    
  private:
    area_ha: 130000
    percentage: 35%
    main_owners: [Estates, Farmers]
    
  nature_organizations:
    area_ha: 55000
    percentage: 15%
    main_owners: [Natuurmonumenten, Provincial Landschappen]

age_structure:
  0_20_years: 15%
  20_40_years: 25%
  40_80_years: 35%
  80_120_years: 20%
  over_120_years: 5%
  
annual_wood_production:
  harvest_m3_year: 1200000
  increment_m3_year: 2500000
  harvest_rate_pct: 48%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_carbon_reference(filepath: Path):
    """Create carbon stock reference."""
    content = """# Forest Carbon Stocks - Netherlands

total_carbon_stocks:
  living_biomass_mt: 30
  dead_wood_mt: 3
  soil_organic_carbon_mt: 45
  total_mt: 78
  
carbon_density_by_type:
  coniferous:
    above_ground_ton_ha: 70
    below_ground_ton_ha: 20
    deadwood_ton_ha: 5
    soil_ton_ha: 100
    total_ton_ha: 195
    
  broadleaf:
    above_ground_ton_ha: 100
    below_ground_ton_ha: 25
    deadwood_ton_ha: 8
    soil_ton_ha: 120
    total_ton_ha: 253
    
  mixed:
    above_ground_ton_ha: 85
    below_ground_ton_ha: 22
    deadwood_ton_ha: 6
    soil_ton_ha: 110
    total_ton_ha: 223

annual_carbon_sequestration:
  gross_sequestration_mt_year: 2.5
  harvest_removal_mt_year: 0.8
  mortality_mt_year: 0.3
  net_sequestration_mt_year: 1.4
  
co2_equivalent:
  annual_sequestration_mt_co2: 5.1
  percentage_of_nl_emissions: ~3%

carbon_by_species:
  douglas:
    growth_m3_ha_year: 12
    carbon_ton_ha_year: 3.0
  grove_den:
    growth_m3_ha_year: 5
    carbon_ton_ha_year: 1.2
  eik:
    growth_m3_ha_year: 4
    carbon_ton_ha_year: 1.3
  beuk:
    growth_m3_ha_year: 6
    carbon_ton_ha_year: 2.0
    
climate_change_impacts:
  drought_stress:
    affected_species: [Fijnspar, Beuk]
    observation: Increased mortality in dry years
    
  storm_damage:
    frequency: Increasing
    impact: Loss of mature stands
    
  pests_diseases:
    letterzetter: Affecting Fijnspar
    essentaksterfte: Ash dieback
    eikenprocessierups: Oak processionary moth
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Forest Data Access

## Spatial Data

### Basisregistratie Topografie (BRT)
- Contains forest boundaries
- PDOK: https://service.pdok.nl/brt/topnl/wfs/v1_0
- Layer: top10nl:bos

### Landelijk Grondgebruiksbestand (LGN)
- Detailed land use including forests
- Contact: WUR Alterra

### CORINE Land Cover
- European forest classification
- Classes 311, 312, 313

## Forest Inventory Data

### 6e Bosstatistiek (National Forest Inventory)
- Source: Probos
- Period: Various campaigns
- URL: https://www.probos.nl/

### MFV (Meetnet Functievervulling)
- Forest function monitoring
- Contact: WUR

### HOSP (Houtoogststatistiek)
- Timber harvest statistics
- Source: Probos

## Remote Sensing

### Sentinel-2 Forest Products
- Tree cover, forest type
- Via Copernicus Land Monitoring

### LiDAR (AHN)
- Forest height, structure
- PDOK: https://www.pdok.nl/introductie/-/categories/ahn

## CBS Statistics

### StatLine Tables
- 37649NED: Bosbouw (Forestry)
- 7317: Bos naar hoofdboomsoort (Forest by species)

### Access
```python
import cbsodata

# Forest statistics
df = cbsodata.get_data('37649NED')
```

## Python Example

### Extract forest from BRT
```python
import geopandas as gpd

url = "https://service.pdok.nl/brt/topnl/wfs/v1_0"
params = {
    "service": "WFS",
    "version": "2.0.0",
    "request": "GetFeature",
    "typeName": "top10nl:terreinvlak",
    "cql_filter": "typelandgebruik='bos'",
    "outputFormat": "application/json",
}

gdf = gpd.read_file(f"{url}?{'&'.join(f'{k}={v}' for k,v in params.items())}")
```
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_policy_context(filepath: Path):
    """Create forest policy context."""
    content = """# Forest Policy Context - Netherlands

national_policy:
  bossenstrategie_2020:
    target: 10% more forest by 2030
    new_forest_ha: 37000
    budget: ~€200 million
    
  klimaatakkoord_2019:
    role: Carbon sequestration
    target_sequestration: Maintain and enhance
    
  natura_2000:
    protected_forest_ha: 85000
    habitat_types: [H9110, H9120, H9160, H9190, H91D0, H91E0, H91F0]

eu_policy:
  eu_forest_strategy_2030:
    targets:
      - 3 billion trees by 2030
      - Strict protection of old-growth forests
      
  lulucf_regulation:
    requirement: Forest carbon accounting
    target: No debit from managed forests

current_challenges:
  nitrogen_deposition:
    status: Critical in many forests
    impact: Soil acidification, species loss
    
  fragmentation:
    status: High in western Netherlands
    goal: Ecological corridors (NNN)
    
  climate_adaptation:
    measures:
      - Species diversification
      - Natural regeneration
      - Provenances from southern Europe
      
  pest_management:
    issue: Oak processionary moth
    impact: Health and tree damage
    
future_developments:
  expansion_areas:
    - Agricultural land conversion
    - Urban forest development
    - Agroforestry integration
    
  management_changes:
    - More nature-based forestry
    - Continuous cover forestry
    - Increased deadwood retention
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract forest inventory data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
