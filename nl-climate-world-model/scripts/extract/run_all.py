#!/usr/bin/env python3
"""
Netherlands World Model - Master Extraction Script

Orchestrates extraction of all 76 datasets across 11 domains:
- Climate (01-07)
- Air Quality (08-10)
- Water (11-24)
- Land (25-36)
- Built Environment (37-44)
- Energy (45-52)
- Transport (53-60)
- Agriculture (61-65)
- Economy (66-68)
- Health (69-73)
- Governance (74-76)

Usage:
    python run_all.py                    # Extract all datasets
    python run_all.py --domain climate   # Extract specific domain
    python run_all.py --ids 1 2 3        # Extract specific dataset IDs
    python run_all.py --force            # Re-download existing files
    python run_all.py --parallel 4       # Run with 4 parallel workers
"""
import argparse
import logging
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Callable

# Import all domain modules
from climate import (
    extract_knmi_daily,
    extract_knmi_hourly,
    extract_knmi_scenarios,
    extract_sea_level,
    extract_precipitation_radar,
    extract_wind_data,
    extract_solar_radiation,
)

from air_quality import (
    extract_lml_stations,
    extract_rivm_models,
    extract_emissions,
)

from water import (
    extract_sea_water_levels,
    extract_storm_surge,
    extract_wave_data,
    extract_river_discharge,
    extract_river_levels,
    extract_flood_events,
    extract_polder_levels,
    extract_pumping_stations,
    extract_water_storage,
    extract_groundwater_levels,
    extract_groundwater_quality,
    extract_groundwater_extraction,
    extract_dike_data,
    extract_flood_defenses,
)

from land import (
    extract_land_cover,
    extract_soil_map,
    extract_elevation,
    extract_subsidence,
    extract_ecological_networks,
    extract_biodiversity,
    extract_carbon_stocks,
    extract_forest_inventory,
    extract_wetlands,
    extract_drought_indicators,
    extract_erosion,
    extract_fire_risk,
)

from built_environment import (
    extract_bag_buildings,
    extract_energy_labels,
    extract_heat_demand,
    extract_district_heating,
    extract_building_permits,
    extract_housing_stock,
    extract_green_infrastructure,
    extract_impervious_surface,
)

from energy import (
    extract_electricity_demand,
    extract_electricity_generation,
    extract_grid_data,
    extract_gas_consumption,
    extract_gas_infrastructure,
    extract_renewable_capacity,
    extract_energy_storage,
    extract_hydrogen,
)

from transport import (
    extract_traffic_counts,
    extract_road_network,
    extract_vehicle_fleet,
    extract_ev_charging,
    extract_rail_network,
    extract_waterways,
    extract_aviation,
    extract_shipping,
)

from agriculture import (
    extract_crop_statistics,
    extract_livestock,
    extract_agricultural_emissions,
    extract_fertilizer,
    extract_irrigation,
)

from economy import (
    extract_gdp_economic,
    extract_insurance_damage,
    extract_employment,
)

from health import (
    extract_mortality,
    extract_hospital_admissions,
    extract_air_quality_health,
    extract_heat_health,
    extract_infectious_disease,
)

from governance import (
    extract_policy_documents,
    extract_spatial_planning,
    extract_permits_regulations,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('extraction.log')
    ]
)
logger = logging.getLogger(__name__)

# Dataset registry: maps ID to (domain, name, function)
DATASETS: Dict[int, tuple] = {
    # Climate (01-07)
    1: ("climate", "knmi_daily", extract_knmi_daily),
    2: ("climate", "knmi_hourly", extract_knmi_hourly),
    3: ("climate", "knmi_scenarios", extract_knmi_scenarios),
    4: ("climate", "sea_level", extract_sea_level),
    5: ("climate", "precipitation_radar", extract_precipitation_radar),
    6: ("climate", "wind_data", extract_wind_data),
    7: ("climate", "solar_radiation", extract_solar_radiation),
    
    # Air Quality (08-10)
    8: ("air_quality", "lml_stations", extract_lml_stations),
    9: ("air_quality", "rivm_models", extract_rivm_models),
    10: ("air_quality", "emissions", extract_emissions),
    
    # Water - Sea (11-13)
    11: ("water", "sea_water_levels", extract_sea_water_levels),
    12: ("water", "storm_surge", extract_storm_surge),
    13: ("water", "wave_data", extract_wave_data),
    
    # Water - Rivers (14-16)
    14: ("water", "river_discharge", extract_river_discharge),
    15: ("water", "river_levels", extract_river_levels),
    16: ("water", "flood_events", extract_flood_events),
    
    # Water - Polders (17-19)
    17: ("water", "polder_levels", extract_polder_levels),
    18: ("water", "pumping_stations", extract_pumping_stations),
    19: ("water", "water_storage", extract_water_storage),
    
    # Water - Groundwater (20-22)
    20: ("water", "groundwater_levels", extract_groundwater_levels),
    21: ("water", "groundwater_quality", extract_groundwater_quality),
    22: ("water", "groundwater_extraction", extract_groundwater_extraction),
    
    # Water - Flood Defense (23-24)
    23: ("water", "dike_data", extract_dike_data),
    24: ("water", "flood_defenses", extract_flood_defenses),
    
    # Land - Cover (25-26)
    25: ("land", "land_cover", extract_land_cover),
    26: ("land", "soil_map", extract_soil_map),
    
    # Land - Terrain (27-28)
    27: ("land", "elevation", extract_elevation),
    28: ("land", "subsidence", extract_subsidence),
    
    # Land - Nature (29-31)
    29: ("land", "ecological_networks", extract_ecological_networks),
    30: ("land", "biodiversity", extract_biodiversity),
    31: ("land", "carbon_stocks", extract_carbon_stocks),
    
    # Land - Vegetation (32-33)
    32: ("land", "forest_inventory", extract_forest_inventory),
    33: ("land", "wetlands", extract_wetlands),
    
    # Land - Hazards (34-36)
    34: ("land", "drought_indicators", extract_drought_indicators),
    35: ("land", "erosion", extract_erosion),
    36: ("land", "fire_risk", extract_fire_risk),
    
    # Built Environment (37-44)
    37: ("built_environment", "bag_buildings", extract_bag_buildings),
    38: ("built_environment", "energy_labels", extract_energy_labels),
    39: ("built_environment", "heat_demand", extract_heat_demand),
    40: ("built_environment", "district_heating", extract_district_heating),
    41: ("built_environment", "building_permits", extract_building_permits),
    42: ("built_environment", "housing_stock", extract_housing_stock),
    43: ("built_environment", "green_infrastructure", extract_green_infrastructure),
    44: ("built_environment", "impervious_surface", extract_impervious_surface),
    
    # Energy (45-52)
    45: ("energy", "electricity_demand", extract_electricity_demand),
    46: ("energy", "electricity_generation", extract_electricity_generation),
    47: ("energy", "grid_data", extract_grid_data),
    48: ("energy", "gas_consumption", extract_gas_consumption),
    49: ("energy", "gas_infrastructure", extract_gas_infrastructure),
    50: ("energy", "renewable_capacity", extract_renewable_capacity),
    51: ("energy", "energy_storage", extract_energy_storage),
    52: ("energy", "hydrogen", extract_hydrogen),
    
    # Transport (53-60)
    53: ("transport", "traffic_counts", extract_traffic_counts),
    54: ("transport", "road_network", extract_road_network),
    55: ("transport", "vehicle_fleet", extract_vehicle_fleet),
    56: ("transport", "ev_charging", extract_ev_charging),
    57: ("transport", "rail_network", extract_rail_network),
    58: ("transport", "waterways", extract_waterways),
    59: ("transport", "aviation", extract_aviation),
    60: ("transport", "shipping", extract_shipping),
    
    # Agriculture (61-65)
    61: ("agriculture", "crop_statistics", extract_crop_statistics),
    62: ("agriculture", "livestock", extract_livestock),
    63: ("agriculture", "agricultural_emissions", extract_agricultural_emissions),
    64: ("agriculture", "fertilizer", extract_fertilizer),
    65: ("agriculture", "irrigation", extract_irrigation),
    
    # Economy (66-68)
    66: ("economy", "gdp_economic", extract_gdp_economic),
    67: ("economy", "insurance_damage", extract_insurance_damage),
    68: ("economy", "employment", extract_employment),
    
    # Health (69-73)
    69: ("health", "mortality", extract_mortality),
    70: ("health", "hospital_admissions", extract_hospital_admissions),
    71: ("health", "air_quality_health", extract_air_quality_health),
    72: ("health", "heat_health", extract_heat_health),
    73: ("health", "infectious_disease", extract_infectious_disease),
    
    # Governance (74-76)
    74: ("governance", "policy_documents", extract_policy_documents),
    75: ("governance", "spatial_planning", extract_spatial_planning),
    76: ("governance", "permits_regulations", extract_permits_regulations),
}

# Domain groupings
DOMAINS = {
    "climate": list(range(1, 8)),
    "air_quality": list(range(8, 11)),
    "water": list(range(11, 25)),
    "land": list(range(25, 37)),
    "built_environment": list(range(37, 45)),
    "energy": list(range(45, 53)),
    "transport": list(range(53, 61)),
    "agriculture": list(range(61, 66)),
    "economy": list(range(66, 69)),
    "health": list(range(69, 74)),
    "governance": list(range(74, 77)),
}


def extract_dataset(
    dataset_id: int,
    force: bool = False,
) -> Dict:
    """
    Extract a single dataset.
    
    Args:
        dataset_id: Dataset ID (1-76)
        force: Re-download existing files
        
    Returns:
        Result dictionary with status and files
    """
    if dataset_id not in DATASETS:
        return {
            "id": dataset_id,
            "status": "error",
            "error": f"Unknown dataset ID: {dataset_id}"
        }
    
    domain, name, extract_func = DATASETS[dataset_id]
    
    try:
        logger.info(f"Extracting dataset {dataset_id}: {domain}/{name}")
        files = extract_func(force=force)
        
        return {
            "id": dataset_id,
            "domain": domain,
            "name": name,
            "status": "success",
            "files": [str(f) for f in files],
            "count": len(files)
        }
        
    except Exception as e:
        logger.error(f"Error extracting dataset {dataset_id}: {e}")
        return {
            "id": dataset_id,
            "domain": domain,
            "name": name,
            "status": "error",
            "error": str(e)
        }


def extract_all(
    dataset_ids: Optional[List[int]] = None,
    domain: Optional[str] = None,
    force: bool = False,
    parallel: int = 1,
) -> List[Dict]:
    """
    Extract multiple datasets.
    
    Args:
        dataset_ids: Specific IDs to extract (or None for all)
        domain: Specific domain to extract (or None for all)
        force: Re-download existing files
        parallel: Number of parallel workers
        
    Returns:
        List of result dictionaries
    """
    # Determine which datasets to extract
    if dataset_ids:
        ids_to_extract = dataset_ids
    elif domain:
        if domain not in DOMAINS:
            raise ValueError(f"Unknown domain: {domain}. Available: {list(DOMAINS.keys())}")
        ids_to_extract = DOMAINS[domain]
    else:
        ids_to_extract = list(DATASETS.keys())
    
    logger.info(f"Extracting {len(ids_to_extract)} datasets")
    
    results = []
    
    if parallel > 1:
        # Parallel extraction
        with ThreadPoolExecutor(max_workers=parallel) as executor:
            futures = {
                executor.submit(extract_dataset, id_, force): id_
                for id_ in ids_to_extract
            }
            
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                _log_result(result)
    else:
        # Sequential extraction
        for id_ in ids_to_extract:
            result = extract_dataset(id_, force)
            results.append(result)
            _log_result(result)
    
    return results


def _log_result(result: Dict):
    """Log extraction result."""
    if result["status"] == "success":
        logger.info(
            f"✓ Dataset {result['id']} ({result['domain']}/{result['name']}): "
            f"{result['count']} files"
        )
    else:
        logger.error(
            f"✗ Dataset {result['id']}: {result.get('error', 'Unknown error')}"
        )


def print_summary(results: List[Dict]):
    """Print extraction summary."""
    total = len(results)
    success = sum(1 for r in results if r["status"] == "success")
    failed = total - success
    files = sum(r.get("count", 0) for r in results if r["status"] == "success")
    
    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)
    print(f"Total datasets: {total}")
    print(f"Successful:     {success}")
    print(f"Failed:         {failed}")
    print(f"Total files:    {files}")
    
    # Group by domain
    print("\nBy Domain:")
    for domain in DOMAINS:
        domain_results = [r for r in results if r.get("domain") == domain]
        domain_success = sum(1 for r in domain_results if r["status"] == "success")
        domain_files = sum(r.get("count", 0) for r in domain_results if r["status"] == "success")
        print(f"  {domain:20s}: {domain_success}/{len(domain_results)} datasets, {domain_files} files")
    
    # List failures
    failures = [r for r in results if r["status"] == "error"]
    if failures:
        print("\nFailed Extractions:")
        for r in failures:
            print(f"  - Dataset {r['id']}: {r.get('error', 'Unknown error')}")
    
    print("=" * 60)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Extract Netherlands World Model datasets",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python run_all.py                         # Extract all 76 datasets
    python run_all.py --domain climate        # Extract climate datasets (1-7)
    python run_all.py --ids 1 2 3             # Extract specific datasets
    python run_all.py --force                 # Re-download existing files
    python run_all.py --parallel 4            # Use 4 parallel workers
    python run_all.py --list                  # List all datasets
    python run_all.py --list-domains          # List all domains
        """
    )
    
    parser.add_argument(
        "--domain", "-d",
        choices=list(DOMAINS.keys()),
        help="Extract specific domain"
    )
    
    parser.add_argument(
        "--ids", "-i",
        type=int,
        nargs="+",
        help="Extract specific dataset IDs"
    )
    
    parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Re-download existing files"
    )
    
    parser.add_argument(
        "--parallel", "-p",
        type=int,
        default=1,
        help="Number of parallel workers"
    )
    
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all datasets"
    )
    
    parser.add_argument(
        "--list-domains",
        action="store_true",
        help="List all domains"
    )
    
    args = parser.parse_args()
    
    # List options
    if args.list:
        print("\nAvailable Datasets:")
        print("-" * 60)
        for id_, (domain, name, _) in sorted(DATASETS.items()):
            print(f"  {id_:2d}: {domain:20s} / {name}")
        return 0
    
    if args.list_domains:
        print("\nAvailable Domains:")
        print("-" * 60)
        for domain, ids in DOMAINS.items():
            print(f"  {domain:20s}: datasets {min(ids)}-{max(ids)} ({len(ids)} total)")
        return 0
    
    # Run extraction
    try:
        results = extract_all(
            dataset_ids=args.ids,
            domain=args.domain,
            force=args.force,
            parallel=args.parallel
        )
        
        print_summary(results)
        
        # Return error code if any failures
        failures = sum(1 for r in results if r["status"] == "error")
        return 1 if failures else 0
        
    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
