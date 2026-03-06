#!/usr/bin/env python3
"""
Netherlands Climate World Model - Demo Script

Demonstrates all 10 integrated modules with a minimal working simulation.
Run with: python -m nlwm.demo
"""

import json
from dataclasses import dataclass, field
from typing import Dict, Any, List
from datetime import datetime


# ============================================================================
# CORE: State Management
# ============================================================================

@dataclass
class ModuleState:
    """State container for a single module."""
    name: str
    variables: Dict[str, float] = field(default_factory=dict)
    
    def set(self, key: str, value: float) -> None:
        self.variables[key] = value
    
    def get(self, key: str, default: float = 0.0) -> float:
        return self.variables.get(key, default)


@dataclass
class WorldState:
    """Global simulation state."""
    current_year: int = 2024
    scenario: str = "baseline"
    
    # Module states
    climate: ModuleState = field(default_factory=lambda: ModuleState("climate"))
    water: ModuleState = field(default_factory=lambda: ModuleState("water"))
    land: ModuleState = field(default_factory=lambda: ModuleState("land"))
    energy: ModuleState = field(default_factory=lambda: ModuleState("energy"))
    transport: ModuleState = field(default_factory=lambda: ModuleState("transport"))
    buildings: ModuleState = field(default_factory=lambda: ModuleState("buildings"))
    agriculture: ModuleState = field(default_factory=lambda: ModuleState("agriculture"))
    industry: ModuleState = field(default_factory=lambda: ModuleState("industry"))
    health: ModuleState = field(default_factory=lambda: ModuleState("health"))
    governance: ModuleState = field(default_factory=lambda: ModuleState("governance"))


# ============================================================================
# KNMI'23 CLIMATE SCENARIOS
# ============================================================================

KNMI23_SCENARIOS = {
    "GL": {  # Low warming
        "name": "GL - Gematigd, Laag",
        "temp_2050": 1.0,
        "temp_2100": 1.4,
        "precip_winter_change": 0.04,
        "precip_summer_change": 0.0,
        "slr_2100_cm": 26,
    },
    "GH": {  # High warming, dry
        "name": "GH - Gematigd, Hoog (droog)",
        "temp_2050": 1.4,
        "temp_2100": 2.1,
        "precip_winter_change": 0.06,
        "precip_summer_change": -0.10,
        "slr_2100_cm": 48,
    },
    "WL": {  # High warming, wet
        "name": "WL - Warm, Laag",
        "temp_2050": 1.7,
        "temp_2100": 2.7,
        "precip_winter_change": 0.10,
        "precip_summer_change": 0.05,
        "slr_2100_cm": 54,
    },
    "WH": {  # Very high warming
        "name": "WH - Warm, Hoog",
        "temp_2050": 2.0,
        "temp_2100": 3.7,
        "precip_winter_change": 0.14,
        "precip_summer_change": -0.15,
        "slr_2100_cm": 82,
    },
}


# ============================================================================
# MODULE 1: CLIMATE & ATMOSPHERE
# ============================================================================

class ClimateModule:
    """Climate and atmospheric conditions."""
    
    BASELINE_TEMP = 10.5  # °C (1991-2020 average)
    BASELINE_PRECIP = 850  # mm/year
    
    def __init__(self, scenario: str = "WH"):
        self.scenario = KNMI23_SCENARIOS.get(scenario, KNMI23_SCENARIOS["WH"])
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years_from_2024 = year - 2024
        
        # Temperature anomaly (linear interpolation to 2100)
        if year <= 2050:
            temp_anomaly = self.scenario["temp_2050"] * years_from_2024 / 26
        else:
            temp_anomaly = self.scenario["temp_2050"] + \
                          (self.scenario["temp_2100"] - self.scenario["temp_2050"]) * (year - 2050) / 50
        
        # Current temperature
        temp = self.BASELINE_TEMP + temp_anomaly
        
        # Extreme heat days (tropical days > 30°C)
        tropical_days = 8 + temp_anomaly * 5
        
        # Air quality (PM2.5 improving with policy)
        pm25 = max(6.0, 11.0 - years_from_2024 * 0.15)
        
        state.climate.set("temperature_c", temp)
        state.climate.set("temp_anomaly", temp_anomaly)
        state.climate.set("tropical_days", tropical_days)
        state.climate.set("pm25_ug_m3", pm25)
        state.climate.set("precipitation_mm", self.BASELINE_PRECIP * (1 + self.scenario["precip_winter_change"]))


# ============================================================================
# MODULE 2: WATER & DELTA
# ============================================================================

class WaterModule:
    """Water system and delta management."""
    
    def __init__(self, scenario: str = "WH"):
        self.scenario = KNMI23_SCENARIOS.get(scenario, KNMI23_SCENARIOS["WH"])
        self.baseline_lobith_discharge = 2200  # m³/s
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years_from_2024 = year - 2024
        
        # Sea level rise (cm)
        slr_rate = self.scenario["slr_2100_cm"] / 76  # cm per year
        slr = slr_rate * years_from_2024
        
        # Rhine discharge at Lobith
        temp_anomaly = state.climate.get("temp_anomaly", 0)
        discharge_factor = 1.0 - 0.02 * temp_anomaly  # Reduced summer flow
        lobith_discharge = self.baseline_lobith_discharge * discharge_factor
        
        # Flood risk index (0-1)
        flood_risk = min(1.0, 0.1 + slr / 100 + temp_anomaly * 0.05)
        
        # Drought stress
        precip_change = self.scenario["precip_summer_change"]
        drought_stress = max(0, -precip_change * 2)
        
        state.water.set("sea_level_rise_cm", slr)
        state.water.set("lobith_discharge_m3s", lobith_discharge)
        state.water.set("flood_risk_index", flood_risk)
        state.water.set("drought_stress", drought_stress)


# ============================================================================
# MODULE 3: LAND USE & ECOSYSTEMS
# ============================================================================

class LandModule:
    """Land use and ecosystem management."""
    
    def __init__(self):
        self.agri_land_kha = 1800  # Agricultural land
        self.urban_kha = 460
        self.nature_kha = 450  # Natura 2000
        self.peat_kha = 290
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Agricultural land declining
        agri = max(1500, self.agri_land_kha * (1 - 0.003) ** years)
        
        # Urban expansion
        urban = min(600, self.urban_kha * (1 + 0.005) ** years)
        
        # Nature restoration progress
        nature_target = 700  # NNN target
        nature = min(nature_target, self.nature_kha + years * 5)
        
        # Peatland CO2 emissions (reducing with rewetting)
        subsidence_rate = 6.0 - years * 0.1  # mm/year, reducing
        peat_co2_mt = self.peat_kha * subsidence_rate * 2.26 / 1000  # Mt CO2
        
        state.land.set("agricultural_kha", agri)
        state.land.set("urban_kha", urban)
        state.land.set("nature_kha", nature)
        state.land.set("peat_co2_mt", peat_co2_mt)


# ============================================================================
# MODULE 4: ENERGY SYSTEM
# ============================================================================

class EnergyModule:
    """Energy production and consumption."""
    
    def __init__(self):
        self.baseline_demand_twh = 120
        self.baseline_re_share = 0.40
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Demand growth (electrification)
        demand = self.baseline_demand_twh * (1 + 0.015) ** years
        
        # Renewable share increasing
        re_share = min(0.95, self.baseline_re_share + 0.03 * years)
        
        # Wind offshore capacity (GW)
        wind_offshore = min(50, 4.5 + years * 1.5)
        
        # Solar PV (GW)
        solar = min(80, 22 + years * 3)
        
        # Heat pump share in buildings
        hp_share = min(0.60, 0.05 + 0.025 * years)
        
        # CO2 from energy (declining)
        co2_energy = 60 * (1 - re_share) / 0.6
        
        state.energy.set("demand_twh", demand)
        state.energy.set("renewable_share", re_share)
        state.energy.set("wind_offshore_gw", wind_offshore)
        state.energy.set("solar_gw", solar)
        state.energy.set("heat_pump_share", hp_share)
        state.energy.set("co2_energy_mt", co2_energy)


# ============================================================================
# MODULE 5: TRANSPORT & MOBILITY
# ============================================================================

class TransportModule:
    """Transport and mobility."""
    
    def __init__(self):
        self.baseline_ev_share = 0.06
        self.baseline_bike_share = 0.27
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # EV adoption (S-curve)
        ev_share = min(0.95, self.baseline_ev_share + 0.04 * years)
        
        # Bike modal share
        bike_share = min(0.35, self.baseline_bike_share + 0.003 * years)
        
        # CO2 from transport
        ice_share = 1 - ev_share
        co2_transport = 35 * ice_share
        
        # Rotterdam port throughput (Mt)
        rotterdam_mt = 440 * (1 - 0.01 * years * 0.4 + 0.01 * years * 0.6)  # Fossil decline, other growth
        
        state.transport.set("ev_share", ev_share)
        state.transport.set("bike_modal_share", bike_share)
        state.transport.set("co2_transport_mt", co2_transport)
        state.transport.set("rotterdam_mt", rotterdam_mt)


# ============================================================================
# MODULE 6: BUILT ENVIRONMENT
# ============================================================================

class BuildingsModule:
    """Built environment and urban planning."""
    
    def __init__(self):
        self.baseline_dwellings = 8_100_000
        self.baseline_shortage = 390_000
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Housing stock growth
        construction = 90_000  # per year
        demolition = 15_000
        dwellings = self.baseline_dwellings + (construction - demolition) * years
        
        # Housing shortage
        shortage = max(0, self.baseline_shortage - 20_000 * years)
        
        # Energy label A share
        label_a = min(0.80, 0.25 + 0.03 * years)
        
        # Urban heat island effect
        temp_anomaly = state.climate.get("temp_anomaly", 0)
        uhi_effect = 2.5 + temp_anomaly * 0.3
        
        # Green roof adoption
        green_roof = min(0.30, 0.02 + 0.012 * years)
        
        state.buildings.set("dwellings", dwellings)
        state.buildings.set("shortage", shortage)
        state.buildings.set("label_a_share", label_a)
        state.buildings.set("uhi_effect_c", uhi_effect)
        state.buildings.set("green_roof_share", green_roof)


# ============================================================================
# MODULE 7: AGRICULTURE & FOOD
# ============================================================================

class AgricultureModule:
    """Agricultural and food system."""
    
    def __init__(self):
        self.baseline_cattle = 1_570_000
        self.baseline_pigs = 11_000_000
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Livestock reduction (nitrogen policy)
        reduction_factor = max(0.70, (1 - 0.02) ** years)
        cattle = int(self.baseline_cattle * reduction_factor)
        pigs = int(self.baseline_pigs * reduction_factor * 0.9)
        
        # CH4 and NH3 emissions
        ch4_mt = 16.5 * reduction_factor
        nh3_kt = 100 * reduction_factor
        
        # Crop yield impact from climate
        temp_anomaly = state.climate.get("temp_anomaly", 0)
        drought = state.water.get("drought_stress", 0)
        yield_factor = 1.0 + 0.002 * years - 0.02 * drought - 0.01 * max(0, temp_anomaly - 1.5)
        
        # Greenhouse horticulture CO2
        geo_share = min(0.40, 0.08 + 0.02 * years)
        greenhouse_co2 = 6.0 * (1 - geo_share)
        
        state.agriculture.set("cattle_heads", cattle)
        state.agriculture.set("pigs_heads", pigs)
        state.agriculture.set("ch4_mt", ch4_mt)
        state.agriculture.set("nh3_kt", nh3_kt)
        state.agriculture.set("yield_factor", yield_factor)
        state.agriculture.set("greenhouse_co2_mt", greenhouse_co2)


# ============================================================================
# MODULE 8: INDUSTRY & ECONOMY
# ============================================================================

class IndustryModule:
    """Industrial and economic system."""
    
    def __init__(self):
        self.baseline_co2 = 55  # Mt
        self.baseline_gdp = 900  # billion EUR
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Industrial decarbonization
        if year <= 2030:
            reduction = 0.40 * years / 6
        else:
            reduction = 0.40 + 0.025 * (year - 2030)
        reduction = min(0.90, reduction)
        
        co2_industry = self.baseline_co2 * (1 - reduction)
        
        # GDP growth
        gdp = self.baseline_gdp * (1 + 0.015) ** years
        
        # Hydrogen demand (Mt)
        h2_demand = min(4.0, 0.5 + 0.15 * years)
        
        # Employment (millions)
        employment = 9.5 * (1 + 0.003) ** years
        
        state.industry.set("co2_industry_mt", co2_industry)
        state.industry.set("gdp_billion", gdp)
        state.industry.set("h2_demand_mt", h2_demand)
        state.industry.set("employment_million", employment)


# ============================================================================
# MODULE 9: HEALTH & SOCIAL
# ============================================================================

class HealthModule:
    """Health, social, and demographic system."""
    
    def __init__(self):
        self.baseline_population = 17_800_000
        self.baseline_heat_deaths = 400
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Population growth (CBS projection)
        if year <= 2050:
            pop = self.baseline_population + 50_000 * years
        else:
            pop = 19_300_000 + 10_000 * (year - 2050)
        
        # Aging (over 65 share)
        over_65 = min(0.28, 0.18 + 0.003 * years)
        
        # Heat mortality
        tropical_days = state.climate.get("tropical_days", 8)
        uhi = state.buildings.get("uhi_effect_c", 2.5)
        heat_multiplier = (tropical_days / 8) * (1 + uhi / 10)
        heat_deaths = int(self.baseline_heat_deaths * heat_multiplier)
        
        # Air quality health impact
        pm25 = state.climate.get("pm25_ug_m3", 11)
        aq_deaths = int(11000 * pm25 / 11)
        
        # Climate vulnerability index
        vulnerability = (over_65 / 0.18 + heat_deaths / 400) / 2
        
        state.health.set("population", pop)
        state.health.set("over_65_share", over_65)
        state.health.set("heat_deaths", heat_deaths)
        state.health.set("aq_deaths", aq_deaths)
        state.health.set("vulnerability_index", vulnerability)


# ============================================================================
# MODULE 10: GOVERNANCE & FINANCE
# ============================================================================

class GovernanceModule:
    """Governance, policy, and finance."""
    
    def __init__(self):
        self.baseline_1990_co2 = 220  # Mt
        self.baseline_carbon_price = 80  # EUR/t
    
    def step(self, state: WorldState) -> None:
        year = state.current_year
        years = year - 2024
        
        # Calculate total CO2
        co2_energy = state.energy.get("co2_energy_mt", 60)
        co2_transport = state.transport.get("co2_transport_mt", 35)
        co2_industry = state.industry.get("co2_industry_mt", 55)
        co2_agri = state.agriculture.get("ch4_mt", 16) + state.agriculture.get("greenhouse_co2_mt", 6)
        co2_land = state.land.get("peat_co2_mt", 4)
        
        total_co2 = co2_energy + co2_transport + co2_industry + co2_agri + co2_land
        
        # CO2 reduction vs 1990
        reduction = 1 - total_co2 / self.baseline_1990_co2
        
        # Carbon price (EU ETS)
        carbon_price = min(200, self.baseline_carbon_price * (1 + 0.05) ** years)
        
        # Climate investment (billion EUR/year)
        climate_investment = 15 + years * 2
        
        # Policy targets
        target_2030 = 0.55  # 55% reduction
        target_2050 = 0.95  # 95% reduction
        
        if year <= 2030:
            target = target_2030 * years / 6
        else:
            target = target_2030 + (target_2050 - target_2030) * (year - 2030) / 20
        
        policy_gap = target - reduction
        
        state.governance.set("total_co2_mt", total_co2)
        state.governance.set("co2_reduction", reduction)
        state.governance.set("carbon_price_eur", carbon_price)
        state.governance.set("climate_investment_bn", climate_investment)
        state.governance.set("policy_gap", policy_gap)


# ============================================================================
# SIMULATION ENGINE
# ============================================================================

class NLWMSimulation:
    """Main simulation controller."""
    
    def __init__(self, scenario: str = "WH", start_year: int = 2024, end_year: int = 2050):
        self.scenario = scenario
        self.start_year = start_year
        self.end_year = end_year
        
        # Initialize modules
        self.modules = [
            ClimateModule(scenario),
            WaterModule(scenario),
            LandModule(),
            EnergyModule(),
            TransportModule(),
            BuildingsModule(),
            AgricultureModule(),
            IndustryModule(),
            HealthModule(),
            GovernanceModule(),
        ]
        
        self.state = WorldState()
        self.state.scenario = scenario
        self.history: List[Dict[str, Any]] = []
    
    def step(self) -> Dict[str, Any]:
        """Execute one simulation step."""
        for module in self.modules:
            module.step(self.state)
        
        # Collect outputs
        output = {
            "year": self.state.current_year,
            "scenario": self.scenario,
            "climate": dict(self.state.climate.variables),
            "water": dict(self.state.water.variables),
            "land": dict(self.state.land.variables),
            "energy": dict(self.state.energy.variables),
            "transport": dict(self.state.transport.variables),
            "buildings": dict(self.state.buildings.variables),
            "agriculture": dict(self.state.agriculture.variables),
            "industry": dict(self.state.industry.variables),
            "health": dict(self.state.health.variables),
            "governance": dict(self.state.governance.variables),
        }
        
        self.history.append(output)
        return output
    
    def run(self) -> List[Dict[str, Any]]:
        """Run complete simulation."""
        self.state.current_year = self.start_year
        self.history = []
        
        for year in range(self.start_year, self.end_year + 1):
            self.state.current_year = year
            self.step()
        
        return self.history


# ============================================================================
# DEMO OUTPUT
# ============================================================================

def print_summary(results: List[Dict[str, Any]]) -> None:
    """Print simulation summary."""
    
    print("\n" + "=" * 70)
    print("NETHERLANDS CLIMATE WORLD MODEL - Simulation Results")
    print("=" * 70)
    
    scenario = results[0]["scenario"]
    scenario_info = KNMI23_SCENARIOS.get(scenario, {})
    print(f"\nScenario: {scenario_info.get('name', scenario)}")
    print(f"Period: {results[0]['year']} - {results[-1]['year']}")
    
    # Get start and end values
    start = results[0]
    end = results[-1]
    
    print("\n" + "-" * 70)
    print("CLIMATE & ATMOSPHERE")
    print("-" * 70)
    print(f"  Temperature:      {start['climate']['temperature_c']:.1f} C  -->  {end['climate']['temperature_c']:.1f} C  (+{end['climate']['temp_anomaly']:.1f} C)")
    print(f"  Tropical days:    {start['climate']['tropical_days']:.0f}  -->  {end['climate']['tropical_days']:.0f} days/year")
    print(f"  PM2.5:            {start['climate']['pm25_ug_m3']:.1f}  -->  {end['climate']['pm25_ug_m3']:.1f} ug/m3")
    
    print("\n" + "-" * 70)
    print("WATER & DELTA")
    print("-" * 70)
    print(f"  Sea level rise:   {start['water']['sea_level_rise_cm']:.0f}  -->  {end['water']['sea_level_rise_cm']:.0f} cm")
    print(f"  Rhine discharge:  {start['water']['lobith_discharge_m3s']:.0f}  -->  {end['water']['lobith_discharge_m3s']:.0f} m3/s")
    print(f"  Flood risk:       {start['water']['flood_risk_index']:.2f}  -->  {end['water']['flood_risk_index']:.2f}")
    
    print("\n" + "-" * 70)
    print("LAND USE & ECOSYSTEMS")
    print("-" * 70)
    print(f"  Agricultural:     {start['land']['agricultural_kha']:.0f}  -->  {end['land']['agricultural_kha']:.0f} kha")
    print(f"  Urban:            {start['land']['urban_kha']:.0f}  -->  {end['land']['urban_kha']:.0f} kha")
    print(f"  Nature (NNN):     {start['land']['nature_kha']:.0f}  -->  {end['land']['nature_kha']:.0f} kha")
    print(f"  Peat CO2:         {start['land']['peat_co2_mt']:.1f}  -->  {end['land']['peat_co2_mt']:.1f} Mt")
    
    print("\n" + "-" * 70)
    print("ENERGY SYSTEM")
    print("-" * 70)
    print(f"  Renewable share:  {start['energy']['renewable_share']*100:.0f}%  -->  {end['energy']['renewable_share']*100:.0f}%")
    print(f"  Wind offshore:    {start['energy']['wind_offshore_gw']:.1f}  -->  {end['energy']['wind_offshore_gw']:.1f} GW")
    print(f"  Solar PV:         {start['energy']['solar_gw']:.1f}  -->  {end['energy']['solar_gw']:.1f} GW")
    print(f"  Heat pump share:  {start['energy']['heat_pump_share']*100:.0f}%  -->  {end['energy']['heat_pump_share']*100:.0f}%")
    print(f"  CO2 energy:       {start['energy']['co2_energy_mt']:.1f}  -->  {end['energy']['co2_energy_mt']:.1f} Mt")
    
    print("\n" + "-" * 70)
    print("TRANSPORT & MOBILITY")
    print("-" * 70)
    print(f"  EV share:         {start['transport']['ev_share']*100:.0f}%  -->  {end['transport']['ev_share']*100:.0f}%")
    print(f"  Bike modal:       {start['transport']['bike_modal_share']*100:.0f}%  -->  {end['transport']['bike_modal_share']*100:.0f}%")
    print(f"  CO2 transport:    {start['transport']['co2_transport_mt']:.1f}  -->  {end['transport']['co2_transport_mt']:.1f} Mt")
    
    print("\n" + "-" * 70)
    print("BUILT ENVIRONMENT")
    print("-" * 70)
    print(f"  Dwellings:        {start['buildings']['dwellings']/1e6:.2f}  -->  {end['buildings']['dwellings']/1e6:.2f} million")
    print(f"  Housing shortage: {start['buildings']['shortage']/1e3:.0f}  -->  {end['buildings']['shortage']/1e3:.0f} thousand")
    print(f"  Label A share:    {start['buildings']['label_a_share']*100:.0f}%  -->  {end['buildings']['label_a_share']*100:.0f}%")
    print(f"  UHI effect:       {start['buildings']['uhi_effect_c']:.1f}  -->  {end['buildings']['uhi_effect_c']:.1f} C")
    
    print("\n" + "-" * 70)
    print("AGRICULTURE & FOOD")
    print("-" * 70)
    print(f"  Dairy cattle:     {start['agriculture']['cattle_heads']/1e6:.2f}  -->  {end['agriculture']['cattle_heads']/1e6:.2f} million")
    print(f"  Pigs:             {start['agriculture']['pigs_heads']/1e6:.1f}  -->  {end['agriculture']['pigs_heads']/1e6:.1f} million")
    print(f"  CH4 emissions:    {start['agriculture']['ch4_mt']:.1f}  -->  {end['agriculture']['ch4_mt']:.1f} Mt CO2eq")
    print(f"  NH3 emissions:    {start['agriculture']['nh3_kt']:.0f}  -->  {end['agriculture']['nh3_kt']:.0f} kt")
    
    print("\n" + "-" * 70)
    print("INDUSTRY & ECONOMY")
    print("-" * 70)
    print(f"  CO2 industry:     {start['industry']['co2_industry_mt']:.1f}  -->  {end['industry']['co2_industry_mt']:.1f} Mt")
    print(f"  GDP:              {start['industry']['gdp_billion']:.0f}  -->  {end['industry']['gdp_billion']:.0f} billion EUR")
    print(f"  H2 demand:        {start['industry']['h2_demand_mt']:.1f}  -->  {end['industry']['h2_demand_mt']:.1f} Mt")
    print(f"  Employment:       {start['industry']['employment_million']:.1f}  -->  {end['industry']['employment_million']:.1f} million")
    
    print("\n" + "-" * 70)
    print("HEALTH & SOCIAL")
    print("-" * 70)
    print(f"  Population:       {start['health']['population']/1e6:.1f}  -->  {end['health']['population']/1e6:.1f} million")
    print(f"  Over 65 share:    {start['health']['over_65_share']*100:.0f}%  -->  {end['health']['over_65_share']*100:.0f}%")
    print(f"  Heat deaths/yr:   {start['health']['heat_deaths']}  -->  {end['health']['heat_deaths']}")
    print(f"  AQ deaths/yr:     {start['health']['aq_deaths']}  -->  {end['health']['aq_deaths']}")
    
    print("\n" + "-" * 70)
    print("GOVERNANCE & POLICY")
    print("-" * 70)
    print(f"  Total CO2:        {start['governance']['total_co2_mt']:.0f}  -->  {end['governance']['total_co2_mt']:.0f} Mt")
    print(f"  Reduction vs1990: {start['governance']['co2_reduction']*100:.0f}%  -->  {end['governance']['co2_reduction']*100:.0f}%")
    print(f"  Carbon price:     {start['governance']['carbon_price_eur']:.0f}  -->  {end['governance']['carbon_price_eur']:.0f} EUR/t")
    print(f"  Climate invest:   {start['governance']['climate_investment_bn']:.0f}  -->  {end['governance']['climate_investment_bn']:.0f} bn EUR/yr")
    
    print("\n" + "=" * 70)
    print("END OF SIMULATION")
    print("=" * 70)


def run_scenario_comparison() -> None:
    """Compare all KNMI'23 scenarios."""
    
    print("\n" + "=" * 70)
    print("SCENARIO COMPARISON - 2050 Projections")
    print("=" * 70)
    
    headers = ["Metric", "GL", "GH", "WL", "WH"]
    print(f"\n{'Metric':<30} {'GL':>10} {'GH':>10} {'WL':>10} {'WH':>10}")
    print("-" * 70)
    
    results_2050 = {}
    for scenario in ["GL", "GH", "WL", "WH"]:
        sim = NLWMSimulation(scenario=scenario, start_year=2024, end_year=2050)
        history = sim.run()
        results_2050[scenario] = history[-1]
    
    metrics = [
        ("Temperature (C)", "climate", "temperature_c", ".1f"),
        ("Sea level rise (cm)", "water", "sea_level_rise_cm", ".0f"),
        ("Renewable share (%)", "energy", "renewable_share", ".0%"),
        ("EV share (%)", "transport", "ev_share", ".0%"),
        ("Total CO2 (Mt)", "governance", "total_co2_mt", ".0f"),
        ("CO2 reduction vs1990 (%)", "governance", "co2_reduction", ".0%"),
        ("Heat deaths/yr", "health", "heat_deaths", ".0f"),
        ("Population (million)", "health", "population", ",.0f"),
    ]
    
    for label, module, key, fmt in metrics:
        row = f"{label:<30}"
        for scenario in ["GL", "GH", "WL", "WH"]:
            val = results_2050[scenario][module][key]
            if "%" in fmt:
                val = val * 100
            if "," in fmt:
                val = val / 1e6
            row += f" {val:>10{fmt.replace('%', '').replace(',', '')}}"
            if "%" in fmt:
                row = row[:-1] + "%"
        print(row)
    
    print("-" * 70)


def main():
    """Main entry point."""
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║     NETHERLANDS CLIMATE WORLD MODEL (NLWM) - Demo v0.1.0        ║")
    print("║     Integrated Assessment for Climate Adaptation Planning        ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    
    # Run single scenario
    print("\n[1] Running WH scenario (2024-2050)...")
    sim = NLWMSimulation(scenario="WH", start_year=2024, end_year=2050)
    results = sim.run()
    print_summary(results)
    
    # Run scenario comparison
    print("\n[2] Running scenario comparison...")
    run_scenario_comparison()
    
    # Export results
    output_file = "nlwm_demo_results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n[3] Results exported to: {output_file}")
    
    print("\n✓ Demo complete!")
    print("\nData sources: CBS, KNMI, PBL, Rijkswaterstaat, RIVM, Deltares")
    print("Climate scenarios: KNMI'23 (GL, GH, WL, WH)")
    print("Policy framework: Klimaatakkoord, Deltaprogramma, NPNL")


if __name__ == "__main__":
    main()
