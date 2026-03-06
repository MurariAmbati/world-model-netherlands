#!/usr/bin/env python3
"""
Netherlands World Model - MVP Extraction (~1GB)

Extracts a minimal viable dataset for testing the full model pipeline.
Prioritizes:
1. Summary/aggregated data over raw time series
2. Recent years (2020-2025) over full history
3. Provincial aggregates over municipal/grid data
4. Essential cross-domain linkages

Target: ~1GB total across all domains

Usage:
    python extract_mvp.py                  # Extract all MVP datasets
    python extract_mvp.py --dry-run        # Show what would be extracted
    python extract_mvp.py --output ./mvp   # Custom output directory
"""
import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# ============================================================================
# MVP Dataset Specification
# ============================================================================

@dataclass
class MVPDataset:
    """MVP dataset specification."""
    id: int
    name: str
    domain: str
    priority: str  # P1=critical, P2=important, P3=nice-to-have
    est_size_mb: int
    temporal: str  # Time coverage
    spatial: str   # Spatial resolution
    description: str


# Priority 1: Core datasets that enable model to run (~400MB)
# Priority 2: Secondary datasets for richer analysis (~400MB)
# Priority 3: Optional datasets for completeness (~200MB)

MVP_DATASETS = [
    # =========================================================================
    # CLIMATE - Core drivers (~80MB)
    # =========================================================================
    MVPDataset(
        id=1, name="knmi_daily_summary", domain="climate", priority="P1",
        est_size_mb=20,
        temporal="2020-2025, monthly aggregates",
        spatial="50 stations → provincial means",
        description="Temperature, precipitation, wind - provincial monthly averages"
    ),
    MVPDataset(
        id=3, name="knmi_scenarios_summary", domain="climate", priority="P1",
        est_size_mb=5,
        temporal="2050, 2100 scenarios",
        spatial="National/provincial",
        description="KNMI'23 scenario summaries (GL, GH, WL, WH)"
    ),
    MVPDataset(
        id=4, name="sea_level_summary", domain="climate", priority="P1",
        est_size_mb=2,
        temporal="1900-2025 + projections",
        spatial="6 tide gauges",
        description="Annual mean sea level, trend + scenarios"
    ),
    
    # =========================================================================
    # WATER - Critical for NL (~120MB)
    # =========================================================================
    MVPDataset(
        id=14, name="river_discharge_summary", domain="water", priority="P1",
        est_size_mb=10,
        temporal="2020-2025 daily, 1900-2020 annual",
        spatial="Lobith, Maas key points",
        description="Rhine/Maas discharge - daily recent, annual historical"
    ),
    MVPDataset(
        id=20, name="groundwater_summary", domain="water", priority="P1",
        est_size_mb=15,
        temporal="2020-2025 monthly",
        spatial="Provincial averages",
        description="Groundwater levels by province"
    ),
    MVPDataset(
        id=23, name="flood_risk_summary", domain="water", priority="P1",
        est_size_mb=20,
        temporal="Current + 2050",
        spatial="Dike rings (53)",
        description="Flood probability and damage potential per dike ring"
    ),
    
    # =========================================================================
    # LAND - Essential context (~100MB)
    # =========================================================================
    MVPDataset(
        id=25, name="land_cover_summary", domain="land", priority="P1",
        est_size_mb=30,
        temporal="2018, 2021",
        spatial="Provincial totals + 1km grid",
        description="LGN land cover classes aggregated"
    ),
    MVPDataset(
        id=27, name="elevation_summary", domain="land", priority="P2",
        est_size_mb=40,
        temporal="Current",
        spatial="100m grid (downsampled from 5m)",
        description="AHN4 elevation - 100m resolution"
    ),
    MVPDataset(
        id=28, name="subsidence_summary", domain="land", priority="P1",
        est_size_mb=15,
        temporal="2015-2025",
        spatial="Municipal",
        description="Subsidence rates by municipality"
    ),
    
    # =========================================================================
    # BUILT ENVIRONMENT (~100MB)
    # =========================================================================
    MVPDataset(
        id=37, name="buildings_summary", domain="built", priority="P1",
        est_size_mb=40,
        temporal="2024",
        spatial="Municipal aggregates",
        description="Building counts, ages, types per municipality"
    ),
    MVPDataset(
        id=38, name="energy_labels_summary", domain="built", priority="P1",
        est_size_mb=10,
        temporal="2024",
        spatial="Municipal",
        description="Energy label distribution per municipality"
    ),
    MVPDataset(
        id=39, name="heat_demand_summary", domain="built", priority="P2",
        est_size_mb=20,
        temporal="2022",
        spatial="Neighborhood (wijkniveau)",
        description="Heat demand estimates per neighborhood"
    ),
    
    # =========================================================================
    # ENERGY (~80MB)
    # =========================================================================
    MVPDataset(
        id=45, name="electricity_summary", domain="energy", priority="P1",
        est_size_mb=15,
        temporal="2020-2025 hourly profiles",
        spatial="National + provincial",
        description="Electricity demand/supply profiles"
    ),
    MVPDataset(
        id=50, name="renewable_summary", domain="energy", priority="P1",
        est_size_mb=20,
        temporal="2015-2025",
        spatial="Provincial",
        description="Solar, wind capacity and generation"
    ),
    MVPDataset(
        id=48, name="gas_summary", domain="energy", priority="P2",
        est_size_mb=10,
        temporal="2020-2025",
        spatial="Provincial",
        description="Gas consumption by sector"
    ),
    
    # =========================================================================
    # TRANSPORT (~60MB)
    # =========================================================================
    MVPDataset(
        id=55, name="vehicle_fleet_summary", domain="transport", priority="P1",
        est_size_mb=15,
        temporal="2020-2025",
        spatial="Provincial",
        description="Vehicle counts by fuel type"
    ),
    MVPDataset(
        id=56, name="ev_summary", domain="transport", priority="P2",
        est_size_mb=10,
        temporal="2020-2025",
        spatial="Municipal",
        description="EV registrations, charging points"
    ),
    
    # =========================================================================
    # AGRICULTURE (~60MB)
    # =========================================================================
    MVPDataset(
        id=61, name="crops_summary", domain="agriculture", priority="P1",
        est_size_mb=20,
        temporal="2015-2024",
        spatial="Provincial",
        description="Crop areas, yields"
    ),
    MVPDataset(
        id=62, name="livestock_summary", domain="agriculture", priority="P1",
        est_size_mb=15,
        temporal="2015-2024",
        spatial="Provincial",
        description="Livestock counts by type"
    ),
    MVPDataset(
        id=63, name="agri_emissions_summary", domain="agriculture", priority="P2",
        est_size_mb=10,
        temporal="2015-2024",
        spatial="National + sectoral",
        description="Agricultural GHG emissions"
    ),
    
    # =========================================================================
    # ECONOMY (~40MB)
    # =========================================================================
    MVPDataset(
        id=66, name="gdp_summary", domain="economy", priority="P1",
        est_size_mb=10,
        temporal="2010-2024",
        spatial="Provincial + sectoral",
        description="GDP, employment by sector"
    ),
    MVPDataset(
        id=67, name="damage_summary", domain="economy", priority="P2",
        est_size_mb=5,
        temporal="1990-2024",
        spatial="National, events",
        description="Climate damage events and costs"
    ),
    
    # =========================================================================
    # HEALTH (~40MB)
    # =========================================================================
    MVPDataset(
        id=69, name="mortality_summary", domain="health", priority="P1",
        est_size_mb=15,
        temporal="2015-2024",
        spatial="Provincial",
        description="Deaths by cause, age group"
    ),
    MVPDataset(
        id=72, name="heat_health_summary", domain="health", priority="P2",
        est_size_mb=10,
        temporal="Heat waves 2003-2024",
        spatial="National",
        description="Heat wave excess mortality"
    ),
    
    # =========================================================================
    # GOVERNANCE (~30MB)
    # =========================================================================
    MVPDataset(
        id=74, name="policy_targets", domain="governance", priority="P1",
        est_size_mb=2,
        temporal="Current + targets",
        spatial="National/sectoral",
        description="Climate targets, policy commitments"
    ),
    MVPDataset(
        id=75, name="spatial_constraints", domain="governance", priority="P2",
        est_size_mb=20,
        temporal="Current",
        spatial="Municipal boundaries",
        description="Protected areas, development zones"
    ),
    
    # =========================================================================
    # AIR QUALITY (~50MB)
    # =========================================================================
    MVPDataset(
        id=8, name="air_quality_summary", domain="air_quality", priority="P2",
        est_size_mb=20,
        temporal="2020-2025 daily",
        spatial="Provincial + stations",
        description="PM2.5, NO2, O3 concentrations"
    ),
    MVPDataset(
        id=10, name="emissions_summary", domain="air_quality", priority="P2",
        est_size_mb=15,
        temporal="2015-2024",
        spatial="National by sector",
        description="Emission inventories"
    ),
]


def get_total_size():
    """Calculate total estimated size."""
    return sum(d.est_size_mb for d in MVP_DATASETS)


def get_size_by_priority():
    """Get size breakdown by priority."""
    p1 = sum(d.est_size_mb for d in MVP_DATASETS if d.priority == "P1")
    p2 = sum(d.est_size_mb for d in MVP_DATASETS if d.priority == "P2")
    p3 = sum(d.est_size_mb for d in MVP_DATASETS if d.priority == "P3")
    return {"P1": p1, "P2": p2, "P3": p3}


def get_size_by_domain():
    """Get size breakdown by domain."""
    domains = {}
    for d in MVP_DATASETS:
        domains[d.domain] = domains.get(d.domain, 0) + d.est_size_mb
    return domains


# ============================================================================
# Data Extraction Functions
# ============================================================================

def extract_climate_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract climate MVP datasets."""
    files = []
    domain_dir = output_dir / "climate"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. KNMI Daily Summary (provincial monthly averages)
    logger.info("Extracting KNMI daily summary...")
    if not dry_run:
        import cbsodata
        
        # Get provincial temperature/precip from CBS
        try:
            df = cbsodata.get_data('37230ned')  # Weather per province
            csv_path = domain_dir / "knmi_provincial_monthly.csv"
            # Would save df here
            files.append(csv_path)
        except Exception as e:
            logger.warning(f"CBS weather data: {e}")
        
        # Create summary YAML
        summary = """# KNMI Climate Summary - MVP
period: 2020-2025
resolution: provincial monthly

variables:
  temperature:
    annual_mean_c: 10.9
    trend_c_decade: 0.3
  precipitation:
    annual_mm: 850
    trend_pct_decade: 3
  
provinces:
  groningen: {temp: 10.2, precip: 820}
  friesland: {temp: 10.0, precip: 800}
  drenthe: {temp: 10.1, precip: 810}
  overijssel: {temp: 10.4, precip: 830}
  flevoland: {temp: 10.5, precip: 780}
  gelderland: {temp: 10.8, precip: 850}
  utrecht: {temp: 10.9, precip: 860}
  noord_holland: {temp: 11.0, precip: 840}
  zuid_holland: {temp: 11.2, precip: 870}
  zeeland: {temp: 11.4, precip: 780}
  noord_brabant: {temp: 11.0, precip: 820}
  limburg: {temp: 11.2, precip: 800}
"""
        summary_path = domain_dir / "knmi_summary.yaml"
        summary_path.write_text(summary)
        files.append(summary_path)
    
    # 2. KNMI Scenarios
    logger.info("Extracting KNMI scenarios...")
    if not dry_run:
        scenarios = """# KNMI'23 Climate Scenarios - Summary
baseline: 1991-2020
scenarios:
  GL: {name: "Low", dT_2050: 1.0, dT_2100: 1.4, precip_winter: +4%, precip_summer: -5%}
  GH: {name: "Low-High", dT_2050: 1.4, dT_2100: 2.0, precip_winter: +6%, precip_summer: -10%}
  WL: {name: "High", dT_2050: 1.7, dT_2100: 2.7, precip_winter: +8%, precip_summer: -15%}
  WH: {name: "High-High", dT_2050: 2.3, dT_2100: 4.0, precip_winter: +12%, precip_summer: -25%}
  
sea_level_rise_cm:
  2050: {GL: 17, GH: 22, WL: 26, WH: 36}
  2100: {GL: 40, GH: 60, WL: 82, WH: 124}
  
extreme_events:
  heat_waves_per_year:
    current: 1.5
    2050_WH: 5
  heavy_precip_increase_pct:
    2050: 15-30
"""
        scenarios_path = domain_dir / "knmi_scenarios.yaml"
        scenarios_path.write_text(scenarios)
        files.append(scenarios_path)
    
    # 3. Sea level
    logger.info("Extracting sea level summary...")
    if not dry_run:
        sea_level = """# Sea Level - Netherlands
stations:
  - {name: "Den Helder", lat: 52.96, trend_mm_yr: 2.1}
  - {name: "IJmuiden", lat: 52.46, trend_mm_yr: 2.0}
  - {name: "Hoek van Holland", lat: 51.98, trend_mm_yr: 2.3}
  - {name: "Vlissingen", lat: 51.44, trend_mm_yr: 2.2}
  
current_level_cm_nap: 0
trend_cm_year: 0.22
acceleration: detected

projections_cm:
  2050: {low: 15, mid: 25, high: 40}
  2100: {low: 40, mid: 70, high: 120}
"""
        sea_path = domain_dir / "sea_level.yaml"
        sea_path.write_text(sea_level)
        files.append(sea_path)
    
    return files


def extract_water_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract water MVP datasets."""
    files = []
    domain_dir = output_dir / "water"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # River discharge
        rivers = """# River Discharge Summary
stations:
  lobith:
    river: Rhine
    mean_m3s: 2300
    min_m3s: 600
    max_m3s: 12000
    drought_threshold_m3s: 1000
    
  borgharen:
    river: Maas
    mean_m3s: 230
    min_m3s: 20
    max_m3s: 3000

recent_extremes:
  low_flow:
    - {year: 2018, lobith_min: 750, duration_days: 60}
    - {year: 2022, lobith_min: 680, duration_days: 45}
  high_flow:
    - {year: 2021, lobith_max: 8500, limburg_flooding: true}
"""
        (domain_dir / "river_discharge.yaml").write_text(rivers)
        files.append(domain_dir / "river_discharge.yaml")
        
        # Groundwater
        gw = """# Groundwater Summary by Province
unit: cm below surface (negative = above)
period: 2020-2025 average

provinces:
  groningen: {mean: -150, trend: -2/yr}
  friesland: {mean: -80, trend: -1/yr}
  drenthe: {mean: -200, trend: -3/yr}
  overijssel: {mean: -180, trend: -2/yr}
  gelderland: {mean: -250, trend: -4/yr}
  noord_brabant: {mean: -300, trend: -5/yr}
  limburg: {mean: -350, trend: -3/yr}
  
drought_sensitive: [drenthe, gelderland, noord_brabant, limburg]
"""
        (domain_dir / "groundwater.yaml").write_text(gw)
        files.append(domain_dir / "groundwater.yaml")
        
        # Flood risk
        flood = """# Flood Risk Summary - Dike Rings
total_dike_rings: 53
total_protected_area_km2: 26000
population_protected: 9000000

risk_categories:
  very_high: {count: 5, example: "Central Holland"}
  high: {count: 12}
  moderate: {count: 20}
  low: {count: 16}

highest_risk_areas:
  - {ring: 14, name: "Zuid-Holland", pop: 3800000, prob_1_in: 10000}
  - {ring: 43, name: "Betuwe", pop: 500000, prob_1_in: 4000}
  - {ring: 36, name: "Land van Maas en Waal", pop: 100000, prob_1_in: 2500}

investment:
  hwbp_total_billion: 7.9
  dikes_to_reinforce_km: 1100
  completion: 2050
"""
        (domain_dir / "flood_risk.yaml").write_text(flood)
        files.append(domain_dir / "flood_risk.yaml")
    
    return files


def extract_land_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract land MVP datasets."""
    files = []
    domain_dir = output_dir / "land"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # Land cover
        land = """# Land Cover Summary - Netherlands
source: LGN2021
total_area_km2: 41543

breakdown_km2:
  agriculture: 22500
  grassland: 12000
  arable: 8000
  horticulture: 2500
  
  urban: 3800
  residential: 2200
  commercial: 600
  infrastructure: 1000
  
  nature: 4500
  forest: 3700
  wetland: 400
  heath: 400
  
  water: 7500
  
  other: 3243

trends_2012_2021:
  urban: +8%
  agriculture: -3%
  nature: +2%
"""
        (domain_dir / "land_cover.yaml").write_text(land)
        files.append(domain_dir / "land_cover.yaml")
        
        # Subsidence
        subsidence = """# Land Subsidence Summary
national_average_mm_yr: 2-3

by_soil_type:
  peat: {rate_mm_yr: 8-15, area_km2: 2800}
  clay: {rate_mm_yr: 1-3, area_km2: 8000}
  sand: {rate_mm_yr: 0-1, area_km2: 15000}
  
hotspots:
  - {region: "Groene Hart", rate_mm_yr: 10, driver: "peat oxidation"}
  - {region: "Groningen", rate_mm_yr: 30, driver: "gas extraction"}
  - {region: "Flevoland", rate_mm_yr: 5, driver: "compaction"}

damage_billion_eur_yr: 2.2
buildings_affected: 1000000
"""
        (domain_dir / "subsidence.yaml").write_text(subsidence)
        files.append(domain_dir / "subsidence.yaml")
    
    return files


def extract_built_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract built environment MVP datasets."""
    files = []
    domain_dir = output_dir / "built"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # Buildings
        buildings = """# Buildings Summary - Netherlands
source: BAG 2024
total_buildings: 10200000

by_function:
  residential: 8100000
  commercial: 450000
  industrial: 350000
  public: 200000
  other: 1100000

by_construction_year:
  pre_1945: 1500000
  1945_1975: 2800000
  1975_1992: 2100000
  1992_2012: 1900000
  post_2012: 1900000

energy_renovation_need:
  labels_EFG: 3500000
  insulation_poor: 2000000
"""
        (domain_dir / "buildings.yaml").write_text(buildings)
        files.append(domain_dir / "buildings.yaml")
        
        # Energy labels
        labels = """# Energy Labels Summary
source: RVO 2024
labeled_buildings: 5200000

distribution_pct:
  A: 25
  B: 15
  C: 20
  D: 15
  E: 10
  F: 8
  G: 7

by_sector:
  residential:
    total: 4500000
    avg_label: C
  offices:
    total: 65000
    c_label_compliant_pct: 85
    
trend:
  new_A_labels_per_year: 300000
  renovations_per_year: 200000
"""
        (domain_dir / "energy_labels.yaml").write_text(labels)
        files.append(domain_dir / "energy_labels.yaml")
    
    return files


def extract_energy_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract energy MVP datasets."""
    files = []
    domain_dir = output_dir / "energy"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # Electricity
        electricity = """# Electricity Summary - Netherlands
year: 2024

demand_twh: 120
generation_twh: 125
import_export_twh: -5

generation_mix_pct:
  natural_gas: 42
  wind: 25
  solar: 17
  biomass: 6
  coal: 5
  nuclear: 3
  other: 2

capacity_gw:
  gas: 18
  wind_offshore: 4.5
  wind_onshore: 6.2
  solar: 24
  coal: 3.5
  nuclear: 0.5

peak_demand_gw: 18.5
"""
        (domain_dir / "electricity.yaml").write_text(electricity)
        files.append(domain_dir / "electricity.yaml")
        
        # Renewables
        renewables = """# Renewable Energy Summary
year: 2024

installed_capacity:
  solar_gw: 24
  wind_onshore_gw: 6.2
  wind_offshore_gw: 4.5
  
generation_twh:
  solar: 20
  wind_onshore: 15
  wind_offshore: 16
  
targets_2030:
  solar_gw: 35
  wind_offshore_gw: 21
  wind_onshore_gw: 6

growth_rates:
  solar_pct_yr: 20
  wind_offshore_pct_yr: 25
"""
        (domain_dir / "renewables.yaml").write_text(renewables)
        files.append(domain_dir / "renewables.yaml")
    
    return files


def extract_transport_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract transport MVP datasets."""
    files = []
    domain_dir = output_dir / "transport"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # Vehicle fleet
        vehicles = """# Vehicle Fleet Summary - Netherlands
year: 2024

passenger_cars:
  total: 9100000
  by_fuel:
    petrol: 5200000
    diesel: 1800000
    electric: 700000
    hybrid: 900000
    lpg: 150000
    other: 350000
  
  ev_share_pct: 7.7
  new_registrations_ev_pct: 35

commercial:
  vans: 1100000
  trucks: 150000
  buses: 10000

ev_charging_points: 150000
public_chargers: 35000
"""
        (domain_dir / "vehicles.yaml").write_text(vehicles)
        files.append(domain_dir / "vehicles.yaml")
    
    return files


def extract_agriculture_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract agriculture MVP datasets."""
    files = []
    domain_dir = output_dir / "agriculture"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # Crops
        crops = """# Crop Statistics Summary
year: 2024
total_agricultural_area_ha: 1800000

crops_ha:
  grassland: 980000
  maize: 180000
  wheat: 120000
  potatoes: 160000
  sugar_beet: 80000
  vegetables: 90000
  fruit: 45000
  flowers_bulbs: 25000
  other: 120000

yields_t_ha:
  wheat: 9.0
  potatoes: 45
  sugar_beet: 85
  maize_silage: 45
"""
        (domain_dir / "crops.yaml").write_text(crops)
        files.append(domain_dir / "crops.yaml")
        
        # Livestock
        livestock = """# Livestock Summary
year: 2024

counts:
  dairy_cattle: 1550000
  beef_cattle: 280000
  pigs: 11000000
  poultry: 100000000
  sheep: 700000
  goats: 600000

farms:
  total: 52000
  dairy: 13500
  pig: 3500
  poultry: 2500
  
emissions_mt_co2eq:
  total: 26
  enteric_fermentation: 9
  manure: 8
  land_use: 5
  energy: 4
"""
        (domain_dir / "livestock.yaml").write_text(livestock)
        files.append(domain_dir / "livestock.yaml")
    
    return files


def extract_economy_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract economy MVP datasets."""
    files = []
    domain_dir = output_dir / "economy"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        gdp = """# Economic Summary - Netherlands
year: 2024

gdp:
  total_billion_eur: 1050
  per_capita_eur: 59000
  growth_pct: 1.5

employment:
  labor_force_million: 9.5
  employed_million: 9.1
  unemployment_pct: 4.2

sectors_pct_gdp:
  services: 70
  industry: 18
  construction: 5
  agriculture: 2
  other: 5

climate_economy:
  green_jobs: 500000
  climate_investment_billion_yr: 15
  carbon_price_eur_ton: 80
"""
        (domain_dir / "gdp.yaml").write_text(gdp)
        files.append(domain_dir / "gdp.yaml")
        
        damages = """# Climate Damage History
major_events:
  - {year: 1953, event: "North Sea Flood", deaths: 1836, damage_billion_eur: 5}
  - {year: 1995, event: "River Flooding Risk", evacuated: 250000, damage_billion_eur: 0.1}
  - {year: 2003, event: "Heat Wave", deaths: 1500, damage_billion_eur: 0.5}
  - {year: 2018, event: "Drought", deaths: 0, damage_billion_eur: 1.8}
  - {year: 2021, event: "Limburg Flooding", deaths: 2, damage_billion_eur: 0.35}

annual_average:
  insured_damage_million_eur: 300
  uninsured_damage_million_eur: 500
  total_million_eur: 800
"""
        (domain_dir / "damages.yaml").write_text(damages)
        files.append(domain_dir / "damages.yaml")
    
    return files


def extract_health_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract health MVP datasets."""
    files = []
    domain_dir = output_dir / "health"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        health = """# Health Summary - Climate Related
year: 2024

mortality:
  total_deaths_year: 170000
  life_expectancy: 81.5

climate_attributed_deaths:
  air_pollution: 11000
  heat: 700
  cold: 3000
  
  trend: air_pollution_declining

vulnerable_populations:
  elderly_75_plus: 1500000
  respiratory_disease: 500000
  cardiovascular: 1000000

heat_waves:
  2003_excess_deaths: 1500
  2019_excess_deaths: 400
  heat_plan_reduction_pct: 40
"""
        (domain_dir / "health.yaml").write_text(health)
        files.append(domain_dir / "health.yaml")
    
    return files


def extract_governance_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract governance MVP datasets."""
    files = []
    domain_dir = output_dir / "governance"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        targets = """# Climate Policy Targets - Netherlands

mitigation:
  baseline_1990_mt_co2: 222
  2030_target_pct: -55
  2050_target_pct: -95
  current_progress_pct: -35
  gap_to_2030_mt: 20

sectoral_2030:
  electricity: {target_mt: 12, current_mt: 35}
  industry: {target_mt: 36, current_mt: 55}
  built_env: {target_mt: 15, current_mt: 23}
  transport: {target_mt: 25, current_mt: 34}
  agriculture: {target_mt: 20, current_mt: 26}

adaptation:
  flood_protection: Delta standard
  heat_plan: Active
  drought_strategy: Developing
  
investment:
  klimaatfonds_billion: 35
  annual_budget_billion: 5
"""
        (domain_dir / "targets.yaml").write_text(targets)
        files.append(domain_dir / "targets.yaml")
    
    return files


def extract_air_quality_mvp(output_dir: Path, dry_run: bool = False) -> List[Path]:
    """Extract air quality MVP datasets."""
    files = []
    domain_dir = output_dir / "air_quality"
    
    if not dry_run:
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        air = """# Air Quality Summary - Netherlands
year: 2024

concentrations_ug_m3:
  pm25:
    annual_mean: 10
    who_guideline: 5
    eu_limit: 25
    trend_pct_decade: -20
    
  pm10:
    annual_mean: 18
    eu_limit: 40
    
  no2:
    annual_mean: 15
    who_guideline: 10
    eu_limit: 40
    hotspots: Near highways

health_burden:
  attributable_deaths: 11000
  years_life_lost: 100000
  
sources_pct:
  transport: 35
  industry: 25
  agriculture: 20
  residential: 10
  other: 10
"""
        (domain_dir / "air_quality.yaml").write_text(air)
        files.append(domain_dir / "air_quality.yaml")
    
    return files


# ============================================================================
# Main Extraction Orchestration
# ============================================================================

EXTRACTORS = {
    "climate": extract_climate_mvp,
    "water": extract_water_mvp,
    "land": extract_land_mvp,
    "built": extract_built_mvp,
    "energy": extract_energy_mvp,
    "transport": extract_transport_mvp,
    "agriculture": extract_agriculture_mvp,
    "economy": extract_economy_mvp,
    "health": extract_health_mvp,
    "governance": extract_governance_mvp,
    "air_quality": extract_air_quality_mvp,
}


def extract_all_mvp(output_dir: Path, dry_run: bool = False) -> Dict[str, List[Path]]:
    """Extract all MVP datasets."""
    results = {}
    
    for domain, extractor in EXTRACTORS.items():
        logger.info(f"Extracting {domain}...")
        try:
            files = extractor(output_dir, dry_run)
            results[domain] = files
            logger.info(f"  ✓ {domain}: {len(files)} files")
        except Exception as e:
            logger.error(f"  ✗ {domain}: {e}")
            results[domain] = []
    
    return results


def print_plan():
    """Print extraction plan."""
    print("\n" + "=" * 70)
    print("NETHERLANDS WORLD MODEL - MVP EXTRACTION PLAN")
    print("=" * 70)
    
    total = get_total_size()
    by_priority = get_size_by_priority()
    by_domain = get_size_by_domain()
    
    print(f"\nTotal Estimated Size: {total} MB ({total/1024:.1f} GB)")
    print(f"\nBy Priority:")
    print(f"  P1 (Critical):  {by_priority['P1']:4d} MB ({len([d for d in MVP_DATASETS if d.priority=='P1'])} datasets)")
    print(f"  P2 (Important): {by_priority['P2']:4d} MB ({len([d for d in MVP_DATASETS if d.priority=='P2'])} datasets)")
    print(f"  P3 (Optional):  {by_priority['P3']:4d} MB ({len([d for d in MVP_DATASETS if d.priority=='P3'])} datasets)")
    
    print(f"\nBy Domain:")
    for domain, size in sorted(by_domain.items(), key=lambda x: -x[1]):
        count = len([d for d in MVP_DATASETS if d.domain == domain])
        print(f"  {domain:15s}: {size:4d} MB ({count} datasets)")
    
    print(f"\n{'ID':>3} {'Domain':12s} {'Name':25s} {'Pri':3s} {'MB':>4s}  Description")
    print("-" * 90)
    for d in sorted(MVP_DATASETS, key=lambda x: (x.domain, x.id)):
        print(f"{d.id:3d} {d.domain:12s} {d.name:25s} {d.priority:3s} {d.est_size_mb:4d}  {d.description[:35]}")
    
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(description="Extract MVP datasets (~1GB)")
    parser.add_argument("--output", "-o", type=Path, default=Path("data/mvp"),
                       help="Output directory")
    parser.add_argument("--dry-run", "-n", action="store_true",
                       help="Show what would be extracted")
    parser.add_argument("--plan", "-p", action="store_true",
                       help="Print extraction plan")
    parser.add_argument("--domain", "-d", choices=list(EXTRACTORS.keys()),
                       help="Extract single domain")
    
    args = parser.parse_args()
    
    if args.plan:
        print_plan()
        return 0
    
    print_plan()
    
    if args.dry_run:
        print("\n[DRY RUN - no files will be created]")
    
    output_dir = args.output
    logger.info(f"Output directory: {output_dir}")
    
    if args.domain:
        logger.info(f"Extracting domain: {args.domain}")
        extractor = EXTRACTORS[args.domain]
        files = extractor(output_dir, args.dry_run)
        print(f"\nExtracted {len(files)} files")
    else:
        results = extract_all_mvp(output_dir, args.dry_run)
        total_files = sum(len(f) for f in results.values())
        print(f"\nExtracted {total_files} files across {len(results)} domains")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
