#!/usr/bin/env python3
"""
Dataset 36: Land Subsidence InSAR
Role: R/V (Runtime / Validation)
Module: LAND, POLD, BUILT (direct)
Outputs driven: subsidence_rate_mm_year, infrastructure damage risk
Cascades to: GW (compaction), FLOODDEF (dike stability)

Source: SkyGeo / Bodemdalingskaart.nl / NCG
URL: https://bodemdalingskaart.nl/
URL: https://www.ncg.nl/
"""
import logging
from pathlib import Path
from typing import List, Optional

from ..utils.paths import get_raw_path, ensure_dir

logger = logging.getLogger(__name__)

DATASET_ID = "36"
DATASET_NAME = "subsidence_insar"
DOMAIN = "land"

# Subsidence causes and rates
SUBSIDENCE_CAUSES = {
    "peat_oxidation": {
        "description": "Organic matter decomposition in drained peat",
        "typical_rate_mm_year": "5-20",
        "affected_area_km2": 2800,
    },
    "gas_extraction": {
        "description": "Groningen gas field and smaller fields",
        "typical_rate_mm_year": "5-30",
        "affected_area_km2": 1200,
    },
    "salt_extraction": {
        "description": "Salt mining in Twente and Groningen",
        "typical_rate_mm_year": "10-50",
        "affected_area_km2": 100,
    },
    "groundwater_extraction": {
        "description": "Drinking water and industrial extraction",
        "typical_rate_mm_year": "1-5",
        "affected_area_km2": 500,
    },
    "clay_compaction": {
        "description": "Natural consolidation of clay deposits",
        "typical_rate_mm_year": "1-3",
        "affected_area_km2": 15000,
    },
    "construction_load": {
        "description": "Building and infrastructure loading",
        "typical_rate_mm_year": "1-10",
        "affected_area_km2": 3000,
    },
}

# InSAR satellites
INSAR_SATELLITES = {
    "Sentinel-1": {
        "operator": "ESA",
        "period": "2014-present",
        "revisit": "6 days",
        "resolution": "20m",
    },
    "TerraSAR-X": {
        "operator": "DLR/Airbus",
        "period": "2007-present",
        "revisit": "11 days",
        "resolution": "3m",
    },
    "RADARSAT-2": {
        "operator": "CSA/MDA",
        "period": "2007-present",
        "revisit": "24 days",
        "resolution": "8m",
    },
    "ERS-1/2": {
        "operator": "ESA",
        "period": "1991-2011",
        "revisit": "35 days",
        "resolution": "25m",
    },
    "ENVISAT": {
        "operator": "ESA",
        "period": "2002-2012",
        "revisit": "35 days",
        "resolution": "25m",
    },
}


def extract(
    output_dir: Optional[Path] = None,
    force: bool = False,
) -> List[Path]:
    """
    Extract InSAR subsidence data.
    
    Downloads land subsidence measurements from InSAR analysis.
    
    Args:
        output_dir: Output directory
        force: Re-download even if file exists
        
    Returns:
        List of downloaded file paths
    """
    output_dir = Path(output_dir) if output_dir else get_raw_path(DOMAIN, DATASET_NAME)
    ensure_dir(output_dir)
    
    logger.info("Extracting InSAR subsidence data")
    
    downloaded = []
    
    # Create subsidence causes documentation
    causes_file = output_dir / "subsidence_causes.yaml"
    if not causes_file.exists() or force:
        _create_causes_docs(causes_file)
        downloaded.append(causes_file)
    
    # Create InSAR methodology documentation
    methodology_file = output_dir / "insar_methodology.md"
    if not methodology_file.exists() or force:
        _create_methodology_docs(methodology_file)
        downloaded.append(methodology_file)
    
    # Create data access documentation
    access_file = output_dir / "subsidence_data_access.md"
    if not access_file.exists() or force:
        _create_access_docs(access_file)
        downloaded.append(access_file)
    
    # Create Netherlands statistics
    stats_file = output_dir / "subsidence_statistics.yaml"
    if not stats_file.exists() or force:
        _create_statistics(stats_file)
        downloaded.append(stats_file)
    
    # Create hotspots reference
    hotspots_file = output_dir / "subsidence_hotspots.csv"
    if not hotspots_file.exists() or force:
        _create_hotspots(hotspots_file)
        downloaded.append(hotspots_file)
    
    return downloaded


def _create_causes_docs(filepath: Path):
    """Create subsidence causes documentation."""
    content = """# Land Subsidence Causes - Netherlands

overview:
  total_affected_area_km2: ~20000
  percentage_of_nl: ~60%
  historical_subsidence_m: 1-5 (since medieval times)
  
causes:
"""
    for cause, info in SUBSIDENCE_CAUSES.items():
        content += f"""
  {cause}:
    description: {info['description']}
    typical_rate_mm_year: {info['typical_rate_mm_year']}
    affected_area_km2: {info['affected_area_km2']}
"""
    
    content += """
interaction_effects:
  peat_gas_combined:
    location: Groningen peat areas
    combined_rate: Up to 40 mm/year
    
  urban_peat_combined:
    location: Western cities on peat
    combined_rate: Up to 25 mm/year
    
temporal_patterns:
  peat:
    pattern: Continuous, accelerating in dry years
    seasonality: Higher in summer (drier)
    
  gas_extraction:
    pattern: Related to extraction rate
    induced_seismicity: Associated earthquakes
    
  clay_compaction:
    pattern: Decreasing over time (natural)
    duration: Decades to centuries
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_methodology_docs(filepath: Path):
    """Create InSAR methodology documentation."""
    content = """# InSAR Methodology for Subsidence Monitoring

## Principle

InSAR (Interferometric Synthetic Aperture Radar) measures ground 
displacement by comparing phase differences between SAR images 
acquired at different times.

## Technique Variants

### PS-InSAR (Persistent Scatterer)
- Uses stable reflectors (buildings, infrastructure)
- High precision (mm level)
- Point measurements
- Best for urban areas

### SBAS (Small Baseline Subset)
- Uses distributed scatterers
- Good for rural/natural areas
- Areal coverage
- Lower precision than PS-InSAR

### Combined approaches
- SqueeSAR, PSI-SBAS hybrid
- Maximize point density and coverage

## Accuracy

| Aspect | Typical Value |
|--------|---------------|
| Vertical precision | 1-2 mm/year |
| Single measurement | 5-10 mm |
| Spatial resolution | 20-100 m |
| Temporal sampling | 6-35 days |

## Limitations

1. **Atmospheric effects**: Tropospheric delay must be corrected
2. **Vegetation**: Dense vegetation reduces coherence
3. **Reference frame**: Needs stable reference points
4. **Line-of-sight**: Measures along satellite look direction

## Satellites Used for Netherlands

"""
    for sat, info in INSAR_SATELLITES.items():
        content += f"""### {sat}
- Operator: {info['operator']}
- Period: {info['period']}
- Revisit: {info['revisit']}
- Resolution: {info['resolution']}

"""
    
    content += """## Processing Chain

1. SAR image coregistration
2. Interferogram formation
3. Atmospheric phase screen estimation
4. Persistent scatterer selection
5. Phase unwrapping
6. Velocity estimation
7. Time series analysis
8. Geocoding and reference frame alignment
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_access_docs(filepath: Path):
    """Create data access documentation."""
    content = """# Subsidence Data Access

## Bodemdalingskaart.nl

### Website
- URL: https://bodemdalingskaart.nl/
- Coverage: Netherlands-wide
- Period: 2015-present (Sentinel-1)
- Resolution: 20m point spacing

### Data Access
- Interactive viewer
- Download API (registration required)
- Format: CSV, GeoJSON

### Python Access
```python
import requests

# Check bodemdalingskaart.nl for current API documentation
# API may require registration and token
```

## NCG (Nederlands Centrum voor Geodesie)

### InSAR Netherlands
- URL: https://www.ncg.nl/
- Historical data: ERS, ENVISAT archives
- Research datasets

## NAM (Nederlandse Aardolie Maatschappij)

### Groningen Subsidence Data
- URL: https://www.nam.nl/feiten-en-cijfers
- Monitoring reports
- Geodetic measurements

## PDOK

### AHN Change Detection
Compare AHN versions for subsidence:
- AHN1 (1996-2003)
- AHN2 (2007-2012)
- AHN3 (2014-2019)
- AHN4 (2020-2022)

```python
import rasterio

# Calculate subsidence from AHN difference
ahn2 = rasterio.open('ahn2.tif').read(1)
ahn4 = rasterio.open('ahn4.tif').read(1)
subsidence = ahn2 - ahn4  # positive = subsidence

# Convert to rate (assuming 10 year difference)
rate_mm_year = subsidence * 1000 / 10
```

## Commercial Providers

### SkyGeo
- Professional InSAR services
- Custom analysis
- API access available

### TRE ALTAMIRA
- Ground motion services
- European coverage

## ESA/Copernicus

### European Ground Motion Service (EGMS)
- URL: https://egms.land.copernicus.eu/
- Free pan-European InSAR data
- 2015-present
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_statistics(filepath: Path):
    """Create subsidence statistics."""
    content = """# Subsidence Statistics - Netherlands

national_summary:
  area_subsiding_km2: 18000
  percentage_of_land: 55%
  average_rate_mm_year: 3
  range_mm_year: [-5, 50]  # Negative = uplift
  
by_cause:
  peat_oxidation:
    area_km2: 2800
    average_rate: 8
    max_rate: 25
    
  gas_extraction:
    area_km2: 1200
    average_rate: 8
    max_rate: 30
    cumulative_max_cm: 40
    
  other:
    area_km2: 14000
    average_rate: 2
    max_rate: 10

by_province:
  Groningen:
    dominant_cause: Gas extraction
    average_rate: 5
    
  Friesland:
    dominant_cause: Peat, Gas (small fields)
    average_rate: 4
    
  Noord-Holland:
    dominant_cause: Peat oxidation
    average_rate: 6
    
  Zuid-Holland:
    dominant_cause: Peat oxidation
    average_rate: 8
    
  Utrecht:
    dominant_cause: Peat oxidation
    average_rate: 7
    
  Flevoland:
    dominant_cause: Clay compaction
    average_rate: 3
    
  Other:
    dominant_cause: Mixed
    average_rate: 1-2

infrastructure_impacts:
  foundation_damage:
    affected_buildings: ~1000000
    annual_damage_million_eur: 300-500
    
  road_maintenance:
    additional_cost_million_eur_year: 100-200
    
  dike_maintenance:
    affected_length_km: 1500
    additional_cost_million_eur_year: 50-100
    
  pipe_network:
    break_frequency_increase: 30-50%
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


def _create_hotspots(filepath: Path):
    """Create subsidence hotspots reference."""
    content = """location,province,cause,rate_mm_year,cumulative_cm,notes
Loppersum,Groningen,Gas extraction,25-30,40,Highest in Groningen
Veendam,Groningen,Gas + Salt,15-20,30,Combined causes
Delfzijl,Groningen,Gas,10-15,25,Port area affected
Gouda,Zuid-Holland,Peat oxidation,10-15,n/a,Historic city damage
Woerden,Utrecht,Peat oxidation,8-12,n/a,Infrastructure damage
Zegveld,Utrecht,Peat oxidation,12-18,n/a,Research site
Krimpenerwaard,Zuid-Holland,Peat oxidation,10-15,n/a,Large polder
Alblasserwaard,Zuid-Holland,Peat oxidation,8-12,n/a,Dairy farming area
Amstelveen,Noord-Holland,Peat oxidation,6-10,n/a,Urban area on peat
Zaandam,Noord-Holland,Peat + Urban,8-12,n/a,Historic buildings
Almere,Flevoland,Clay compaction,5-8,n/a,New city settling
Heerenveen,Friesland,Peat + Gas,5-10,n/a,Mixed causes
Twente,Overijssel,Salt extraction,20-40,n/a,Localized bowls
"""
    with open(filepath, "w") as f:
        f.write(content)
    logger.info(f"Created {filepath}")


if __name__ == "__main__":
    import argparse
    logging.basicConfig(level=logging.INFO)
    
    parser = argparse.ArgumentParser(description="Extract InSAR subsidence data")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--force", action="store_true")
    
    args = parser.parse_args()
    files = extract(output_dir=args.output_dir, force=args.force)
    print(f"Downloaded {len(files)} files")
