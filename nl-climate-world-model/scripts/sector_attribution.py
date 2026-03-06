#!/usr/bin/env python3
"""
Netherlands World Model - Sector Attribution Analysis

"Pre-investigator" tool that identifies which sectors are:
1. Causing the most climate impact
2. Most vulnerable to climate change
3. Creating cascade effects on other sectors
4. Highest priority for policy intervention

This is the "triage" step before detailed modeling (3Di, etc.)

Usage:
    python sector_attribution.py                    # Full diagnostic
    python sector_attribution.py --focus health    # Focus on health impacts
    python sector_attribution.py --question "why floods" # Natural language query
"""
import argparse
import sys
from dataclasses import dataclass
from typing import Dict, List, Tuple
from enum import Enum

# ============================================================================
# Sector Definitions
# ============================================================================

class Sector(Enum):
    ENERGY = "energy"
    TRANSPORT = "transport"
    AGRICULTURE = "agriculture"
    INDUSTRY = "industry"
    BUILT = "built_environment"
    WATER = "water_management"
    HEALTH = "health"
    NATURE = "nature"

# ============================================================================
# Attribution Data (from MVP datasets)
# ============================================================================

# Emission contributions by sector (MT CO2eq)
EMISSIONS_BY_SECTOR = {
    Sector.ENERGY: {"current": 45, "pct": 25, "trend": -5},
    Sector.INDUSTRY: {"current": 55, "pct": 30, "trend": -2},
    Sector.TRANSPORT: {"current": 35, "pct": 19, "trend": -1},
    Sector.AGRICULTURE: {"current": 26, "pct": 14, "trend": -1},
    Sector.BUILT: {"current": 23, "pct": 13, "trend": -3},
}

# Climate vulnerability by sector (1-10 scale)
VULNERABILITY_BY_SECTOR = {
    Sector.WATER: {"flood": 9, "drought": 8, "sea_level": 10, "heat": 3},
    Sector.AGRICULTURE: {"flood": 6, "drought": 9, "sea_level": 4, "heat": 8},
    Sector.HEALTH: {"flood": 4, "drought": 3, "sea_level": 2, "heat": 9},
    Sector.ENERGY: {"flood": 5, "drought": 7, "sea_level": 4, "heat": 6},
    Sector.BUILT: {"flood": 8, "drought": 2, "sea_level": 7, "heat": 7},
    Sector.TRANSPORT: {"flood": 6, "drought": 2, "sea_level": 5, "heat": 4},
    Sector.NATURE: {"flood": 5, "drought": 8, "sea_level": 6, "heat": 7},
    Sector.INDUSTRY: {"flood": 4, "drought": 5, "sea_level": 3, "heat": 4},
}

# Cascade connections: source -> [targets with strength]
CASCADE_MATRIX = {
    Sector.ENERGY: [
        (Sector.INDUSTRY, 0.8, "power supply"),
        (Sector.BUILT, 0.7, "heating/cooling"),
        (Sector.TRANSPORT, 0.5, "EV charging"),
        (Sector.HEALTH, 0.4, "hospital power"),
    ],
    Sector.WATER: [
        (Sector.AGRICULTURE, 0.9, "irrigation"),
        (Sector.ENERGY, 0.6, "cooling water"),
        (Sector.BUILT, 0.7, "flood damage"),
        (Sector.HEALTH, 0.5, "water quality"),
        (Sector.NATURE, 0.8, "ecosystems"),
    ],
    Sector.AGRICULTURE: [
        (Sector.WATER, 0.7, "nutrient runoff"),
        (Sector.NATURE, 0.6, "land use"),
        (Sector.HEALTH, 0.3, "air quality (ammonia)"),
        (Sector.INDUSTRY, 0.4, "food processing"),
    ],
    Sector.TRANSPORT: [
        (Sector.HEALTH, 0.6, "air pollution"),
        (Sector.BUILT, 0.4, "accessibility"),
        (Sector.INDUSTRY, 0.5, "logistics"),
    ],
    Sector.BUILT: [
        (Sector.ENERGY, 0.7, "demand"),
        (Sector.HEALTH, 0.5, "heat islands"),
        (Sector.WATER, 0.6, "runoff/drainage"),
    ],
    Sector.INDUSTRY: [
        (Sector.HEALTH, 0.4, "emissions"),
        (Sector.WATER, 0.5, "discharge"),
        (Sector.ENERGY, 0.6, "demand"),
    ],
    Sector.HEALTH: [],  # Health is mostly a receiver
    Sector.NATURE: [
        (Sector.WATER, 0.6, "retention"),
        (Sector.HEALTH, 0.3, "recreation/wellbeing"),
        (Sector.BUILT, 0.4, "cooling"),
    ],
}

# Policy levers by sector
POLICY_LEVERS = {
    Sector.ENERGY: [
        {"lever": "Offshore wind expansion", "impact_mt": 15, "cost_billion": 20, "timeframe": "2030"},
        {"lever": "Coal phase-out", "impact_mt": 10, "cost_billion": 2, "timeframe": "2025"},
        {"lever": "Hydrogen transition", "impact_mt": 8, "cost_billion": 15, "timeframe": "2035"},
    ],
    Sector.TRANSPORT: [
        {"lever": "EV mandate", "impact_mt": 8, "cost_billion": 5, "timeframe": "2030"},
        {"lever": "Zero-emission zones", "impact_mt": 3, "cost_billion": 1, "timeframe": "2025"},
    ],
    Sector.AGRICULTURE: [
        {"lever": "Livestock reduction 30%", "impact_mt": 8, "cost_billion": 3, "timeframe": "2030"},
        {"lever": "Precision farming", "impact_mt": 2, "cost_billion": 1, "timeframe": "2027"},
    ],
    Sector.BUILT: [
        {"lever": "Renovation wave", "impact_mt": 5, "cost_billion": 10, "timeframe": "2030"},
        {"lever": "Heat pump rollout", "impact_mt": 4, "cost_billion": 8, "timeframe": "2030"},
    ],
    Sector.INDUSTRY: [
        {"lever": "CCS deployment", "impact_mt": 7, "cost_billion": 5, "timeframe": "2030"},
        {"lever": "Electrification", "impact_mt": 10, "cost_billion": 12, "timeframe": "2035"},
    ],
    Sector.WATER: [
        {"lever": "Dike reinforcement", "impact_mt": 0, "cost_billion": 8, "timeframe": "2050", "adaptation": True},
        {"lever": "Room for River 2.0", "impact_mt": 0, "cost_billion": 3, "timeframe": "2035", "adaptation": True},
    ],
}

# ============================================================================
# Analysis Functions
# ============================================================================

def analyze_emission_sources() -> List[Tuple[Sector, Dict]]:
    """Rank sectors by emission contribution."""
    ranked = sorted(
        EMISSIONS_BY_SECTOR.items(),
        key=lambda x: x[1]["current"],
        reverse=True
    )
    return ranked


def analyze_vulnerability(hazard: str = None) -> List[Tuple[Sector, float]]:
    """Rank sectors by climate vulnerability."""
    results = []
    for sector, vulns in VULNERABILITY_BY_SECTOR.items():
        if hazard:
            score = vulns.get(hazard, 0)
        else:
            score = sum(vulns.values()) / len(vulns)  # Average
        results.append((sector, score))
    
    return sorted(results, key=lambda x: x[1], reverse=True)


def analyze_cascade_impact(source_sector: Sector) -> List[Tuple[Sector, float, str]]:
    """Identify downstream impacts from a sector."""
    return CASCADE_MATRIX.get(source_sector, [])


def analyze_cascade_exposure(target_sector: Sector) -> List[Tuple[Sector, float, str]]:
    """Identify which sectors impact a target sector."""
    exposures = []
    for source, targets in CASCADE_MATRIX.items():
        for target, strength, mechanism in targets:
            if target == target_sector:
                exposures.append((source, strength, mechanism))
    return sorted(exposures, key=lambda x: x[1], reverse=True)


def find_root_cause(problem: str) -> Dict:
    """Given a problem, trace back to root causes."""
    
    problem_mapping = {
        "flood": {
            "primary_sectors": [Sector.WATER, Sector.BUILT],
            "drivers": ["sea_level_rise", "precipitation_increase", "subsidence", "urbanization"],
            "cascade_from": [Sector.BUILT, Sector.AGRICULTURE],
            "affected": [Sector.BUILT, Sector.AGRICULTURE, Sector.TRANSPORT, Sector.HEALTH],
        },
        "drought": {
            "primary_sectors": [Sector.WATER, Sector.AGRICULTURE],
            "drivers": ["precipitation_decrease", "temperature_increase", "groundwater_extraction"],
            "cascade_from": [Sector.AGRICULTURE, Sector.INDUSTRY],
            "affected": [Sector.AGRICULTURE, Sector.ENERGY, Sector.NATURE, Sector.WATER],
        },
        "heat_deaths": {
            "primary_sectors": [Sector.HEALTH],
            "drivers": ["temperature_increase", "urban_heat_island", "aging_population"],
            "cascade_from": [Sector.BUILT, Sector.ENERGY],
            "affected": [Sector.HEALTH],
        },
        "air_pollution": {
            "primary_sectors": [Sector.HEALTH],
            "drivers": ["traffic_emissions", "industrial_emissions", "agricultural_ammonia"],
            "cascade_from": [Sector.TRANSPORT, Sector.INDUSTRY, Sector.AGRICULTURE],
            "affected": [Sector.HEALTH, Sector.NATURE],
        },
        "crop_failure": {
            "primary_sectors": [Sector.AGRICULTURE],
            "drivers": ["drought", "heat", "flooding", "pests"],
            "cascade_from": [Sector.WATER],
            "affected": [Sector.AGRICULTURE, Sector.INDUSTRY],
        },
        "grid_instability": {
            "primary_sectors": [Sector.ENERGY],
            "drivers": ["renewable_variability", "demand_peaks", "infrastructure_age"],
            "cascade_from": [Sector.BUILT, Sector.TRANSPORT],
            "affected": [Sector.ENERGY, Sector.INDUSTRY, Sector.HEALTH],
        },
    }
    
    # Find matching problem
    for key, analysis in problem_mapping.items():
        if key in problem.lower():
            return {"problem": key, **analysis}
    
    return {"error": f"Unknown problem: {problem}"}


def prioritize_interventions(budget_billion: float = 10) -> List[Dict]:
    """Recommend interventions within budget, maximizing impact."""
    all_levers = []
    
    for sector, levers in POLICY_LEVERS.items():
        for lever in levers:
            lever["sector"] = sector.value
            lever["efficiency"] = lever["impact_mt"] / max(lever["cost_billion"], 0.1)
            all_levers.append(lever)
    
    # Sort by efficiency
    all_levers.sort(key=lambda x: x["efficiency"], reverse=True)
    
    # Select within budget
    selected = []
    remaining_budget = budget_billion
    total_impact = 0
    
    for lever in all_levers:
        if lever["cost_billion"] <= remaining_budget:
            selected.append(lever)
            remaining_budget -= lever["cost_billion"]
            total_impact += lever["impact_mt"]
    
    return {
        "budget": budget_billion,
        "spent": budget_billion - remaining_budget,
        "total_impact_mt": total_impact,
        "interventions": selected
    }


# ============================================================================
# Output Formatting
# ============================================================================

def print_diagnostic_report():
    """Print full diagnostic report."""
    
    print("\n" + "=" * 80)
    print("  🔍 NETHERLANDS WORLD MODEL - SECTOR DIAGNOSTIC REPORT")
    print("=" * 80)
    
    # 1. Emission sources
    print("\n" + "─" * 80)
    print("  📊 EMISSION SOURCES (Who is causing climate change?)")
    print("─" * 80)
    
    for sector, data in analyze_emission_sources():
        bar = "█" * (data["pct"] // 2)
        trend = "↓" if data["trend"] < 0 else "↑" if data["trend"] > 0 else "→"
        print(f"  {sector.value:20s} {data['current']:3d} MT ({data['pct']:2d}%) {bar} {trend}{abs(data['trend'])}%/yr")
    
    # 2. Vulnerability
    print("\n" + "─" * 80)
    print("  🎯 CLIMATE VULNERABILITY (Who is most at risk?)")
    print("─" * 80)
    
    print(f"\n  {'Sector':<20} {'Flood':>8} {'Drought':>8} {'Sea Rise':>8} {'Heat':>8} {'Overall':>8}")
    print("  " + "-" * 68)
    
    for sector, vulns in VULNERABILITY_BY_SECTOR.items():
        avg = sum(vulns.values()) / len(vulns)
        print(f"  {sector.value:<20} {vulns['flood']:>8} {vulns['drought']:>8} {vulns['sea_level']:>8} {vulns['heat']:>8} {avg:>8.1f}")
    
    # 3. Cascade hotspots
    print("\n" + "─" * 80)
    print("  🔗 CASCADE HOTSPOTS (Who affects whom?)")
    print("─" * 80)
    
    # Find sectors with most outgoing impacts
    outgoing = [(s, len(CASCADE_MATRIX.get(s, []))) for s in Sector]
    outgoing.sort(key=lambda x: x[1], reverse=True)
    
    print("\n  Sectors causing most downstream effects:")
    for sector, count in outgoing[:5]:
        targets = CASCADE_MATRIX.get(sector, [])
        target_names = [f"{t[0].value}({t[2]})" for t in targets[:3]]
        print(f"    • {sector.value}: {count} connections → {', '.join(target_names)}")
    
    # Find sectors most exposed
    incoming = {}
    for source, targets in CASCADE_MATRIX.items():
        for target, strength, _ in targets:
            incoming[target] = incoming.get(target, 0) + strength
    
    print("\n  Sectors most exposed to upstream changes:")
    for sector, exposure in sorted(incoming.items(), key=lambda x: x[1], reverse=True)[:5]:
        sources = analyze_cascade_exposure(sector)
        source_names = [f"{s[0].value}" for s in sources[:3]]
        print(f"    • {sector.value}: exposure={exposure:.1f} ← {', '.join(source_names)}")
    
    # 4. Policy priorities
    print("\n" + "─" * 80)
    print("  💡 POLICY PRIORITIES (€10B budget optimization)")
    print("─" * 80)
    
    result = prioritize_interventions(10)
    print(f"\n  Budget: €{result['budget']}B → Impact: {result['total_impact_mt']} MT CO2 reduction")
    print(f"\n  Recommended interventions:")
    for i, lever in enumerate(result["interventions"], 1):
        print(f"    {i}. [{lever['sector']:12s}] {lever['lever']:25s} "
              f"€{lever['cost_billion']}B → -{lever['impact_mt']}MT ({lever['timeframe']})")
    
    print("\n" + "=" * 80)


def print_problem_analysis(problem: str):
    """Analyze a specific problem."""
    
    analysis = find_root_cause(problem)
    
    if "error" in analysis:
        print(f"\n  ❌ {analysis['error']}")
        print("  Try: flood, drought, heat_deaths, air_pollution, crop_failure, grid_instability")
        return
    
    print(f"\n" + "=" * 70)
    print(f"  🔍 ROOT CAUSE ANALYSIS: {analysis['problem'].upper()}")
    print("=" * 70)
    
    print(f"\n  Primary sectors responsible:")
    for sector in analysis["primary_sectors"]:
        print(f"    • {sector.value}")
    
    print(f"\n  Climate/physical drivers:")
    for driver in analysis["drivers"]:
        print(f"    • {driver}")
    
    print(f"\n  Cascades FROM these sectors:")
    for sector in analysis["cascade_from"]:
        print(f"    • {sector.value}")
        impacts = analyze_cascade_impact(sector)
        for target, strength, mechanism in impacts:
            if target in analysis["affected"]:
                print(f"      └→ {target.value} ({mechanism}, strength={strength})")
    
    print(f"\n  Sectors affected:")
    for sector in analysis["affected"]:
        exposures = analyze_cascade_exposure(sector)
        if exposures:
            print(f"    • {sector.value}")
            for source, strength, mechanism in exposures[:2]:
                print(f"      ← {source.value} ({mechanism})")
    
    # Recommend investigation
    print(f"\n  🎯 RECOMMENDED NEXT STEPS:")
    if "flood" in problem:
        print("    1. Run 3Di for detailed flood mapping of high-risk areas")
        print("    2. Assess dike condition in vulnerable segments")
        print("    3. Evaluate urban drainage capacity")
    elif "drought" in problem:
        print("    1. Analyze groundwater extraction permits vs. recharge")
        print("    2. Map agricultural irrigation demand hotspots")
        print("    3. Assess river low-flow scenarios")
    elif "heat" in problem:
        print("    1. Map urban heat islands (satellite thermal)")
        print("    2. Identify vulnerable populations by postal code")
        print("    3. Assess cooling capacity in healthcare facilities")
    elif "air" in problem:
        print("    1. Run RIVM dispersion models for hotspots")
        print("    2. Analyze traffic corridor contributions")
        print("    3. Map livestock ammonia emissions")
    
    print("=" * 70)


def print_sector_deep_dive(sector_name: str):
    """Deep dive into a specific sector."""
    
    try:
        sector = Sector(sector_name)
    except ValueError:
        print(f"\n  ❌ Unknown sector: {sector_name}")
        print(f"  Available: {[s.value for s in Sector]}")
        return
    
    print(f"\n" + "=" * 70)
    print(f"  📋 SECTOR DEEP DIVE: {sector.value.upper()}")
    print("=" * 70)
    
    # Emissions
    if sector in EMISSIONS_BY_SECTOR:
        data = EMISSIONS_BY_SECTOR[sector]
        print(f"\n  EMISSIONS:")
        print(f"    Current: {data['current']} MT CO2eq ({data['pct']}% of national)")
        print(f"    Trend: {data['trend']}% per year")
    
    # Vulnerability
    if sector in VULNERABILITY_BY_SECTOR:
        vulns = VULNERABILITY_BY_SECTOR[sector]
        print(f"\n  VULNERABILITY (1-10):")
        for hazard, score in vulns.items():
            bar = "█" * score
            print(f"    {hazard:12s}: {bar} {score}")
    
    # Outgoing cascades
    cascades = CASCADE_MATRIX.get(sector, [])
    if cascades:
        print(f"\n  IMPACTS ON OTHER SECTORS:")
        for target, strength, mechanism in cascades:
            print(f"    → {target.value}: {mechanism} (strength={strength})")
    
    # Incoming cascades
    exposures = analyze_cascade_exposure(sector)
    if exposures:
        print(f"\n  VULNERABLE TO:")
        for source, strength, mechanism in exposures:
            print(f"    ← {source.value}: {mechanism} (strength={strength})")
    
    # Policy levers
    if sector in POLICY_LEVERS:
        print(f"\n  AVAILABLE POLICY LEVERS:")
        for lever in POLICY_LEVERS[sector]:
            adapt = " [ADAPTATION]" if lever.get("adaptation") else ""
            print(f"    • {lever['lever']}: €{lever['cost_billion']}B → -{lever['impact_mt']}MT ({lever['timeframe']}){adapt}")
    
    print("=" * 70)


# ============================================================================
# Main
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Sector attribution analysis - identify root causes and priorities"
    )
    parser.add_argument("--full", "-f", action="store_true",
                       help="Full diagnostic report")
    parser.add_argument("--problem", "-p", type=str,
                       help="Analyze specific problem (flood, drought, heat_deaths, etc.)")
    parser.add_argument("--sector", "-s", type=str,
                       help="Deep dive into sector")
    parser.add_argument("--budget", "-b", type=float, default=10,
                       help="Budget for intervention optimization (billions)")
    
    args = parser.parse_args()
    
    print("\n" + "🇳🇱" * 25)
    print("  NETHERLANDS WORLD MODEL - Sector Attribution Tool")
    print("  'Pre-investigator for climate policy decisions'")
    print("🇳🇱" * 25)
    
    if args.problem:
        print_problem_analysis(args.problem)
    elif args.sector:
        print_sector_deep_dive(args.sector)
    else:
        print_diagnostic_report()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
