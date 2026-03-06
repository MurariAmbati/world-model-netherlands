#!/usr/bin/env python3
"""
Netherlands World Model - MVP Analysis Runner

Runs cross-domain scenario analysis using the MVP dataset.
Demonstrates cascade effects across climate → water → land → built → energy → health → economy.

Usage:
    python run_analysis.py                          # Default baseline + scenarios
    python run_analysis.py --scenario drought_2030  # Specific scenario
    python run_analysis.py --interactive            # Interactive mode
"""
import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Any, Optional
import yaml

# ============================================================================
# Data Loading
# ============================================================================

def load_mvp_data(data_dir: Path) -> Dict[str, Any]:
    """Load all MVP YAML data files."""
    data = {}
    
    for domain_dir in data_dir.iterdir():
        if domain_dir.is_dir():
            domain = domain_dir.name
            data[domain] = {}
            
            for yaml_file in domain_dir.glob("*.yaml"):
                with open(yaml_file) as f:
                    content = f.read()
                    # Simple YAML-like parsing (handle our format)
                    data[domain][yaml_file.stem] = content
    
    return data

# ============================================================================
# Baseline State
# ============================================================================

@dataclass
class NetherlandsState:
    """Current state of the Netherlands system."""
    
    # Climate
    temperature_c: float = 10.9
    precipitation_mm: float = 850
    sea_level_rise_cm: float = 0
    
    # Water
    groundwater_cm: float = -200  # Below surface
    river_discharge_m3s: float = 2300  # Rhine at Lobith
    flood_risk_factor: float = 1.0
    
    # Land
    subsidence_mm_yr: float = 3
    agricultural_area_km2: float = 22500
    nature_area_km2: float = 4500
    
    # Built
    buildings_total: int = 10_200_000
    buildings_at_risk: int = 1_000_000
    energy_label_avg: str = "C"
    heat_demand_pj: float = 400
    
    # Energy
    electricity_demand_twh: float = 120
    renewable_share_pct: float = 42
    gas_demand_bcm: float = 30
    grid_capacity_gw: float = 25
    
    # Transport
    ev_share_pct: float = 7.7
    total_vehicles: int = 9_100_000
    
    # Agriculture
    crop_yield_factor: float = 1.0
    livestock_million: float = 12  # Cattle equivalent
    agri_emissions_mt: float = 26
    
    # Economy
    gdp_billion: float = 1050
    climate_damage_billion: float = 0.8
    green_jobs: int = 500_000
    
    # Health
    heat_deaths: int = 700
    air_pollution_deaths: int = 11_000
    life_expectancy: float = 81.5
    
    # Governance
    climate_target_2030_pct: float = -55
    current_reduction_pct: float = -35
    adaptation_investment_billion: float = 5

# ============================================================================
# Scenario Definitions
# ============================================================================

SCENARIOS = {
    "baseline_2024": {
        "name": "Baseline 2024",
        "description": "Current state of the Netherlands",
        "changes": {}
    },
    
    "sea_level_2050_moderate": {
        "name": "Sea Level Rise 2050 (Moderate)",
        "description": "25cm sea level rise, KNMI GL scenario",
        "changes": {
            "sea_level_rise_cm": 25,
            "temperature_c": 11.9,  # +1.0°C
            "precipitation_mm": 880,  # +3.5%
        }
    },
    
    "sea_level_2050_high": {
        "name": "Sea Level Rise 2050 (High)",
        "description": "40cm sea level rise, KNMI WH scenario",
        "changes": {
            "sea_level_rise_cm": 40,
            "temperature_c": 13.2,  # +2.3°C
            "precipitation_mm": 750,  # -12% summer drought
        }
    },
    
    "drought_2030": {
        "name": "Severe Drought 2030",
        "description": "2018-like drought conditions",
        "changes": {
            "precipitation_mm": 550,  # -35%
            "temperature_c": 12.5,  # +1.6°C
            "river_discharge_m3s": 1000,  # Low flow
            "groundwater_cm": -350,  # -150cm
        }
    },
    
    "heat_wave_extreme": {
        "name": "Extreme Heat Wave",
        "description": "2003/2019-level heat event",
        "changes": {
            "temperature_c": 14.5,  # Summer average +3.6°C
            "precipitation_mm": 400,  # Summer -50%
        }
    },
    
    "energy_transition_2030": {
        "name": "Energy Transition 2030",
        "description": "Klimaatakkoord targets achieved",
        "changes": {
            "renewable_share_pct": 70,
            "gas_demand_bcm": 15,  # -50%
            "ev_share_pct": 30,
            "heat_demand_pj": 320,  # -20% efficiency
        }
    },
    
    "agriculture_transition": {
        "name": "Agriculture Transition",
        "description": "50% livestock reduction scenario",
        "changes": {
            "livestock_million": 6,  # -50%
            "agri_emissions_mt": 15,  # -42%
            "agricultural_area_km2": 20000,  # Some rewilding
            "nature_area_km2": 7000,  # +55%
        }
    },
    
    "compound_2050_wh": {
        "name": "Compound Risk 2050 (WH)",
        "description": "Worst-case climate + slow adaptation",
        "changes": {
            "sea_level_rise_cm": 40,
            "temperature_c": 13.2,
            "precipitation_mm": 700,
            "groundwater_cm": -400,
            "river_discharge_m3s": 800,
            "subsidence_mm_yr": 5,
        }
    },
}

# ============================================================================
# Cascade Functions
# ============================================================================

def calculate_cascades(baseline: NetherlandsState, scenario: Dict) -> Dict[str, Any]:
    """Calculate cross-domain cascade effects from scenario changes."""
    
    changes = scenario.get("changes", {})
    results = {
        "scenario": scenario["name"],
        "description": scenario["description"],
        "direct_changes": changes,
        "cascades": {},
        "indicators": {},
    }
    
    # Apply direct changes to get new state
    state = NetherlandsState()
    for key, value in changes.items():
        if hasattr(state, key):
            setattr(state, key, value)
    
    cascades = results["cascades"]
    indicators = results["indicators"]
    
    # =========================================================================
    # WATER CASCADES
    # =========================================================================
    
    # Sea level → Flood risk
    if state.sea_level_rise_cm > 0:
        flood_risk_increase = 1 + (state.sea_level_rise_cm / 100) * 2  # 2x per meter
        cascades["flood_risk"] = {
            "factor": round(flood_risk_increase, 2),
            "additional_buildings_at_risk": int(baseline.buildings_at_risk * (flood_risk_increase - 1)),
            "additional_dike_investment_billion": round(state.sea_level_rise_cm * 0.2, 1),
        }
    
    # Precipitation → Groundwater, River
    precip_change_pct = (state.precipitation_mm - baseline.precipitation_mm) / baseline.precipitation_mm * 100
    if abs(precip_change_pct) > 5:
        cascades["water_availability"] = {
            "precipitation_change_pct": round(precip_change_pct, 1),
            "groundwater_impact_cm": round(precip_change_pct * 1.5, 0),  # Amplified
            "drought_risk": "High" if precip_change_pct < -20 else "Moderate" if precip_change_pct < -10 else "Low",
        }
    
    # =========================================================================
    # AGRICULTURE CASCADES
    # =========================================================================
    
    # Temperature + Precipitation → Crop yields
    temp_change = state.temperature_c - baseline.temperature_c
    crop_impact = 0
    
    if temp_change > 1.5:
        crop_impact -= (temp_change - 1.5) * 8  # -8% per °C above threshold
    if precip_change_pct < -15:
        crop_impact += precip_change_pct * 0.5  # Drought damage
    
    if abs(crop_impact) > 2:
        cascades["agriculture"] = {
            "crop_yield_change_pct": round(crop_impact, 1),
            "economic_loss_billion": round(abs(crop_impact) * 0.15, 2),  # €150M per %
            "irrigation_demand_change_pct": round(max(0, -precip_change_pct * 1.5), 0),
        }
    
    # Livestock changes → Emissions
    if state.livestock_million != baseline.livestock_million:
        livestock_change = (state.livestock_million - baseline.livestock_million) / baseline.livestock_million
        cascades["livestock"] = {
            "change_pct": round(livestock_change * 100, 0),
            "emission_reduction_mt": round(-livestock_change * 10, 1),  # ~10 MT for full reduction
            "land_freed_km2": round(-livestock_change * 5000, 0),  # ~5000 km2 for full
        }
    
    # =========================================================================
    # ENERGY CASCADES
    # =========================================================================
    
    # Temperature → Energy demand
    if abs(temp_change) > 0.5:
        heating_change = -temp_change * 3  # -3% heating per °C warming
        cooling_change = max(0, temp_change - 1) * 5  # +5% cooling above 1°C
        
        cascades["energy_demand"] = {
            "heating_change_pct": round(heating_change, 1),
            "cooling_change_pct": round(cooling_change, 1),
            "net_change_pj": round((heating_change + cooling_change) * 4, 0),  # ~400 PJ baseline
        }
    
    # Renewable transition → Grid
    if state.renewable_share_pct > baseline.renewable_share_pct + 10:
        cascades["energy_transition"] = {
            "renewable_increase_pct": round(state.renewable_share_pct - baseline.renewable_share_pct, 0),
            "storage_need_gwh": round((state.renewable_share_pct - 42) * 50, 0),  # 50 GWh per %
            "grid_investment_billion": round((state.renewable_share_pct - 42) * 0.3, 1),
            "emission_reduction_mt": round((state.renewable_share_pct - 42) * 0.5, 1),
        }
    
    # River discharge → Cooling water
    if state.river_discharge_m3s < 1200:
        power_curtailment = (1200 - state.river_discharge_m3s) / 1200 * 3  # Up to 3 GW
        cascades["power_cooling"] = {
            "curtailment_gw": round(power_curtailment, 1),
            "economic_impact_million_day": round(power_curtailment * 10, 0),
        }
    
    # =========================================================================
    # HEALTH CASCADES
    # =========================================================================
    
    # Temperature → Heat mortality
    if temp_change > 1:
        additional_heat_deaths = int(temp_change * 300)  # ~300 per °C
        cascades["heat_health"] = {
            "additional_heat_deaths": additional_heat_deaths,
            "vulnerable_population_increase": int(temp_change * 50000),
            "healthcare_cost_million": round(additional_heat_deaths * 0.05, 1),
        }
    
    # Air quality → Health (if emissions change)
    emission_change_mt = 0
    if "energy_transition" in cascades:
        emission_change_mt += cascades["energy_transition"].get("emission_reduction_mt", 0)
    if "livestock" in cascades:
        emission_change_mt += cascades["livestock"].get("emission_reduction_mt", 0)
    
    if abs(emission_change_mt) > 2:
        # Rough: 1000 deaths per 10 MT emissions
        health_impact = int(emission_change_mt * 100)
        cascades["air_quality_health"] = {
            "emission_change_mt": round(emission_change_mt, 1),
            "lives_saved_per_year": abs(health_impact) if emission_change_mt < 0 else 0,
            "additional_deaths": health_impact if emission_change_mt > 0 else 0,
        }
    
    # =========================================================================
    # ECONOMIC CASCADES
    # =========================================================================
    
    total_damage = 0
    total_investment = 0
    total_benefit = 0
    
    # Aggregate damages
    if "flood_risk" in cascades:
        total_damage += cascades["flood_risk"].get("additional_buildings_at_risk", 0) * 0.0001  # €100K avg
        total_investment += cascades["flood_risk"].get("additional_dike_investment_billion", 0)
    
    if "agriculture" in cascades:
        total_damage += cascades["agriculture"].get("economic_loss_billion", 0)
    
    if "power_cooling" in cascades:
        total_damage += cascades["power_cooling"].get("economic_impact_million_day", 0) * 30 / 1000  # Month
    
    # Aggregate benefits
    if "energy_transition" in cascades:
        total_benefit += cascades["energy_transition"].get("emission_reduction_mt", 0) * 0.08  # €80/ton
    
    if "air_quality_health" in cascades:
        total_benefit += cascades["air_quality_health"].get("lives_saved_per_year", 0) * 0.003  # €3M/life
    
    cascades["economy"] = {
        "total_damage_billion": round(total_damage, 2),
        "total_investment_billion": round(total_investment, 2),
        "total_benefit_billion": round(total_benefit, 2),
        "net_impact_billion": round(total_benefit - total_damage - total_investment, 2),
    }
    
    # =========================================================================
    # SUMMARY INDICATORS
    # =========================================================================
    
    indicators["nl.climate.temp_anomaly_c"] = round(temp_change, 2)
    indicators["nl.climate.precip_anomaly_pct"] = round(precip_change_pct, 1)
    indicators["nl.water.flood_risk_factor"] = cascades.get("flood_risk", {}).get("factor", 1.0)
    indicators["nl.water.drought_risk"] = cascades.get("water_availability", {}).get("drought_risk", "Low")
    indicators["nl.agri.yield_change_pct"] = cascades.get("agriculture", {}).get("crop_yield_change_pct", 0)
    indicators["nl.energy.renewable_pct"] = state.renewable_share_pct
    indicators["nl.health.heat_deaths"] = baseline.heat_deaths + cascades.get("heat_health", {}).get("additional_heat_deaths", 0)
    indicators["nl.health.air_pollution_deaths"] = baseline.air_pollution_deaths - cascades.get("air_quality_health", {}).get("lives_saved_per_year", 0)
    indicators["nl.econ.climate_damage_billion"] = baseline.climate_damage_billion + cascades.get("economy", {}).get("total_damage_billion", 0)
    indicators["nl.gov.target_gap_pct"] = round(baseline.climate_target_2030_pct - baseline.current_reduction_pct + 
                                                 cascades.get("energy_transition", {}).get("emission_reduction_mt", 0) / 2, 0)
    
    return results


# ============================================================================
# Output Formatting
# ============================================================================

def print_results(results: Dict[str, Any]):
    """Pretty print analysis results."""
    
    print("\n" + "=" * 70)
    print(f"  SCENARIO: {results['scenario']}")
    print(f"  {results['description']}")
    print("=" * 70)
    
    # Direct changes
    if results["direct_changes"]:
        print("\n📊 DIRECT CHANGES:")
        for key, value in results["direct_changes"].items():
            print(f"   • {key}: {value}")
    
    # Cascades
    if results["cascades"]:
        print("\n🔄 CASCADE EFFECTS:")
        for domain, effects in results["cascades"].items():
            print(f"\n   [{domain.upper()}]")
            for key, value in effects.items():
                print(f"     • {key}: {value}")
    
    # Key indicators
    print("\n📈 KEY INDICATORS:")
    for key, value in results["indicators"].items():
        print(f"   • {key}: {value}")
    
    # Summary
    econ = results["cascades"].get("economy", {})
    print("\n💰 ECONOMIC SUMMARY:")
    print(f"   • Damages:    €{econ.get('total_damage_billion', 0):.2f}B")
    print(f"   • Investment: €{econ.get('total_investment_billion', 0):.2f}B")
    print(f"   • Benefits:   €{econ.get('total_benefit_billion', 0):.2f}B")
    print(f"   • Net Impact: €{econ.get('net_impact_billion', 0):.2f}B")
    
    print("\n" + "=" * 70)


def print_comparison(all_results: List[Dict[str, Any]]):
    """Print comparison table across scenarios."""
    
    print("\n" + "=" * 90)
    print("  SCENARIO COMPARISON")
    print("=" * 90)
    
    # Header
    print(f"\n{'Indicator':<35}", end="")
    for r in all_results:
        print(f"{r['scenario'][:15]:<18}", end="")
    print()
    print("-" * 90)
    
    # Key metrics
    metrics = [
        ("Temperature Δ (°C)", "nl.climate.temp_anomaly_c"),
        ("Precipitation Δ (%)", "nl.climate.precip_anomaly_pct"),
        ("Flood Risk Factor", "nl.water.flood_risk_factor"),
        ("Drought Risk", "nl.water.drought_risk"),
        ("Crop Yield Δ (%)", "nl.agri.yield_change_pct"),
        ("Renewable (%)", "nl.energy.renewable_pct"),
        ("Heat Deaths", "nl.health.heat_deaths"),
        ("Air Poll. Deaths", "nl.health.air_pollution_deaths"),
        ("Climate Damage (€B)", "nl.econ.climate_damage_billion"),
    ]
    
    for label, key in metrics:
        print(f"{label:<35}", end="")
        for r in all_results:
            val = r["indicators"].get(key, "-")
            if isinstance(val, float):
                print(f"{val:<18.1f}", end="")
            else:
                print(f"{str(val):<18}", end="")
        print()
    
    print("=" * 90)


# ============================================================================
# Main
# ============================================================================

def main():
    parser = argparse.ArgumentParser(description="Run Netherlands World Model analysis")
    parser.add_argument("--scenario", "-s", choices=list(SCENARIOS.keys()),
                       help="Run specific scenario")
    parser.add_argument("--all", "-a", action="store_true",
                       help="Run all scenarios and compare")
    parser.add_argument("--data-dir", "-d", type=Path, default=Path("data/mvp"),
                       help="MVP data directory")
    parser.add_argument("--output", "-o", type=Path,
                       help="Save results to JSON file")
    parser.add_argument("--interactive", "-i", action="store_true",
                       help="Interactive mode")
    
    args = parser.parse_args()
    
    # Load baseline
    baseline = NetherlandsState()
    
    print("\n" + "🇳🇱" * 25)
    print("  NETHERLANDS WORLD MODEL - Scenario Analysis")
    print("🇳🇱" * 25)
    
    if args.interactive:
        # Interactive mode
        print("\nAvailable scenarios:")
        for i, (key, scenario) in enumerate(SCENARIOS.items(), 1):
            print(f"  {i}. {key}: {scenario['name']}")
        
        while True:
            choice = input("\nEnter scenario name (or 'quit'): ").strip()
            if choice.lower() in ('quit', 'q', 'exit'):
                break
            if choice in SCENARIOS:
                results = calculate_cascades(baseline, SCENARIOS[choice])
                print_results(results)
            else:
                print(f"Unknown scenario: {choice}")
    
    elif args.all:
        # Run all scenarios
        all_results = []
        for name, scenario in SCENARIOS.items():
            results = calculate_cascades(baseline, scenario)
            all_results.append(results)
            print_results(results)
        
        print_comparison(all_results)
        
        if args.output:
            with open(args.output, "w") as f:
                json.dump(all_results, f, indent=2)
            print(f"\n✓ Results saved to {args.output}")
    
    elif args.scenario:
        # Single scenario
        results = calculate_cascades(baseline, SCENARIOS[args.scenario])
        print_results(results)
        
        if args.output:
            with open(args.output, "w") as f:
                json.dump(results, f, indent=2)
            print(f"\n✓ Results saved to {args.output}")
    
    else:
        # Default: baseline + a few key scenarios
        key_scenarios = ["baseline_2024", "sea_level_2050_high", "drought_2030", "energy_transition_2030"]
        all_results = []
        
        for name in key_scenarios:
            results = calculate_cascades(baseline, SCENARIOS[name])
            all_results.append(results)
            print_results(results)
        
        print_comparison(all_results)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
