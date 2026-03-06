"""
Water & Delta Module

Sub-modules:
- Coastal & Marine: Sea level rise, storm surge, salinity
- Rivers & Delta: Rhine, Meuse, IJssel flows, flood probability
- Polders & Canals: Water level management, pumping
- Groundwater: Water table, drought/flood stress
- Flood Defence Infrastructure: Dike safety, investment needs

Data Sources:
- Rijkswaterstaat Waterinfo/Waterdata
- LIWO (Landelijk Informatiesysteem Water en Overstromingen)
- NHI (Nederlands Hydrologisch Instrumentarium)
- AHN (Actueel Hoogtebestand Nederland)
- BRO (Basisregistratie Ondergrond)

Open-source models:
- Ribasim (water resources network)
- PCR-GLOBWB 2 (global hydrology)
- LISFLOOD-FP (flood modelling)
- MODFLOW 6 / iMOD (groundwater)
- Delft3D / XBeach (coastal)
"""

from typing import Dict, Any, List, Optional
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class CoastalMarine(SubModule):
    """
    Coastal & Marine sub-module.
    
    Computes:
    - Sea level rise trajectory (KNMI scenarios)
    - Storm surge probabilities
    - Coastal flood risk
    - Salinity intrusion index
    """
    
    def __init__(self):
        super().__init__("coastal_marine", "water_delta")
        
        # KNMI'23 sea level rise scenarios (cm above 1995)
        self.slr_scenarios = {
            "GL": {"2050": 17, "2100": 41},
            "GH": {"2050": 23, "2100": 60},
            "WL": {"2050": 19, "2100": 48},
            "WH": {"2050": 26, "2100": 82},
        }
        
        # Baseline storm surge statistics (cm above NAP)
        self.surge_return_periods = {
            10: 280,     # 1/10 year
            100: 340,    # 1/100 year
            1000: 400,   # 1/1000 year
            10000: 450,  # 1/10000 year (design level)
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute coastal/marine variables."""
        
        year = world_state.current_year
        scenario = world_state.climate_scenario
        
        # Interpolate SLR
        slr_2050 = self.slr_scenarios.get(scenario, {}).get("2050", 20)
        slr_2100 = self.slr_scenarios.get(scenario, {}).get("2100", 50)
        
        if year <= 2024:
            slr_cm = 0
        elif year <= 2050:
            slr_cm = slr_2050 * (year - 2024) / (2050 - 2024)
        else:
            slr_cm = slr_2050 + (slr_2100 - slr_2050) * (year - 2050) / (2100 - 2050)
        
        # Adjust storm surge levels
        surge_100yr = self.surge_return_periods[100] + slr_cm
        
        # Coastal flood probability index (simplified)
        coastal_flood_prob = min(1.0, slr_cm / 100)
        
        # Salinity intrusion increases with SLR and low river flows
        salinity_index = min(1.0, slr_cm / 80)
        
        return {
            "sea_level_rise_cm": slr_cm,
            "storm_surge_100yr": surge_100yr,
            "coastal_flood_prob_index": coastal_flood_prob,
            "salinity_intrusion_index": salinity_index,
        }


class RiversDelta(SubModule):
    """
    Rivers & Delta sub-module.
    
    Covers Rhine, Meuse, IJssel, Waal, Lek and distributaries.
    
    Computes:
    - Mean/high/low discharge
    - River flood probability
    - Navigation restrictions (low water)
    """
    
    def __init__(self):
        super().__init__("rivers_delta", "water_delta")
        
        # Baseline discharge at key gauges (m³/s, 1990-2020)
        self.baseline_discharge = {
            "lobith": {"mean": 2200, "high": 6000, "low": 1000},
            "tiel": {"mean": 1500, "high": 4000, "low": 650},
            "hagestein": {"mean": 750, "high": 2000, "low": 350},
        }
        
        # Critical levels for navigation (m³/s at Lobith)
        self.navigation_thresholds = {
            "full_load": 1500,
            "partial_load": 1000,
            "closed": 700,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute river discharge and flood indices."""
        
        scenario = world_state.climate_scenario
        drought_index = module_state.get("drought_index", 0.2)
        extreme_rain = module_state.get("extreme_rain_index", 0.3)
        
        # Adjust discharge based on scenario
        # Wet scenarios (W) = higher winter peaks, less summer drought
        # Dry scenarios (G) = lower summer flows
        
        wet_factor = 1.1 if scenario.startswith("W") else 0.9
        
        # Current discharge (simplified)
        q_mean = self.baseline_discharge["lobith"]["mean"]
        q_high = self.baseline_discharge["lobith"]["high"] * (1 + 0.1 * extreme_rain) * wet_factor
        q_low = self.baseline_discharge["lobith"]["low"] * (1 - 0.3 * drought_index) * wet_factor
        
        # River flood probability increases with higher peaks
        river_flood_prob = min(1.0, (q_high - 6000) / 4000 + 0.1)
        
        # Navigation restriction days
        nav_restricted_days = max(0, 30 * drought_index * (1 if scenario.startswith("G") else 0.5))
        
        return {
            "discharge_lobith_mean": q_mean,
            "discharge_lobith_high": q_high,
            "discharge_lobith_low": q_low,
            "river_flood_prob_index": max(0, river_flood_prob),
            "navigation_restricted_days": nav_restricted_days,
            "low_flow_stress_index": min(1.0, (1000 - q_low) / 500) if q_low < 1000 else 0,
        }


class PoldersCanals(SubModule):
    """
    Polders & Canals sub-module.
    
    Computes:
    - Polder water level stress
    - Pumping demand / energy
    - Urban drainage capacity stress
    """
    
    def __init__(self):
        super().__init__("polders_canals", "water_delta")
        
        # Simplified polder parameters
        self.polder_capacity = {
            "pump_capacity_m3s": 500,  # Total Dutch pump capacity
            "storage_capacity_mm": 50,  # Typical storage before pumping
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute polder/canal management indices."""
        
        extreme_rain = module_state.get("extreme_rain_index", 0.3)
        slr = module_state.get("sea_level_rise_cm", 0)
        
        # Polder stress increases with rain intensity and SLR (harder to pump out)
        polder_stress = min(1.0, extreme_rain * 0.5 + slr / 100 * 0.3)
        
        # Pumping energy demand (index)
        pump_energy_index = 1.0 + slr / 50 * 0.2 + extreme_rain * 0.3
        
        # Urban drainage stress
        urban_drainage_stress = min(1.0, extreme_rain * 0.8)
        
        return {
            "polder_stress_index": polder_stress,
            "pump_energy_index": pump_energy_index,
            "urban_drainage_stress": urban_drainage_stress,
            "waterlogging_risk_index": polder_stress * 0.7 + urban_drainage_stress * 0.3,
        }


class Groundwater(SubModule):
    """
    Groundwater sub-module.
    
    Computes:
    - Groundwater level changes
    - Groundwater drought stress
    - Groundwater flood risk (too high)
    """
    
    def __init__(self):
        super().__init__("groundwater", "water_delta")
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute groundwater indices."""
        
        drought_index = module_state.get("drought_index", 0.2)
        extreme_rain = module_state.get("extreme_rain_index", 0.3)
        
        # Groundwater responds slowly to climate
        # Drought lowers levels, extreme rain can cause high levels
        
        gw_drought_stress = min(1.0, drought_index * 1.2)
        gw_flood_risk = min(1.0, extreme_rain * 0.5)
        
        # Overall groundwater health (0=bad, 1=good)
        gw_health = 1.0 - (gw_drought_stress * 0.6 + gw_flood_risk * 0.4)
        
        return {
            "groundwater_drought_stress": gw_drought_stress,
            "groundwater_flood_risk": gw_flood_risk,
            "groundwater_health_index": max(0, gw_health),
        }


class FloodDefenceInfrastructure(SubModule):
    """
    Flood Defence Infrastructure sub-module.
    
    Tracks:
    - Dike ring safety levels
    - Investment needs
    - Expected annual damage
    """
    
    def __init__(self):
        super().__init__("flood_defence", "water_delta")
        
        # Major dike rings with baseline protection level
        self.dike_rings = {
            "central_holland": {"protection_level": 10000, "pop_million": 4.0, "gdp_billion": 200},
            "south_holland": {"protection_level": 4000, "pop_million": 1.5, "gdp_billion": 80},
            "betuwe": {"protection_level": 1250, "pop_million": 0.5, "gdp_billion": 30},
            "rivierenland": {"protection_level": 1250, "pop_million": 0.3, "gdp_billion": 15},
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute flood defence status and investment needs."""
        
        slr = module_state.get("sea_level_rise_cm", 0)
        river_flood_prob = module_state.get("river_flood_prob_index", 0.1)
        coastal_flood_prob = module_state.get("coastal_flood_prob_index", 0.1)
        
        # Investment from governance module (if available)
        delta_investment = module_state.get("delta_fund_investment", 1.5)  # billion €/year
        
        # Dike condition degrades with climate, improves with investment
        condition_factor = 1.0 - slr / 100 * 0.3 + delta_investment / 3 * 0.2
        
        # Expected annual damage (simplified)
        ead_billion = 0.1 * (1 + river_flood_prob * 2 + coastal_flood_prob * 3) / condition_factor
        
        # Overall flood defence index (1 = good, 0 = poor)
        defence_index = max(0, min(1, condition_factor))
        
        return {
            "flood_defence_index": defence_index,
            "expected_annual_damage_billion": ead_billion,
            "dike_investment_need_billion": max(0, (1 - defence_index) * 5),
            "population_at_risk_million": 9.0 * (1 - defence_index),  # ~60% of NL pop
        }


class WaterDeltaModule(BaseModule):
    """
    Water & Delta Module
    
    Integrates all water system components for the Netherlands delta.
    
    Dependencies: climate_atmosphere, governance_finance
    Outputs to: land_ecosystems, agricultural_food, energy_system, 
                built_environment, transport_mobility, health_social
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("water_delta", config)
        
        self.dependencies = ["climate_atmosphere"]
        
        # Sub-modules
        self.coastal = CoastalMarine()
        self.rivers = RiversDelta()
        self.polders = PoldersCanals()
        self.groundwater = Groundwater()
        self.flood_defence = FloodDefenceInfrastructure()
        
        self.outputs = [
            "sea_level_rise_cm", "coastal_flood_prob_index", "salinity_intrusion_index",
            "river_flood_prob_index", "low_flow_stress_index", "navigation_restricted_days",
            "polder_stress_index", "waterlogging_risk_index",
            "groundwater_drought_stress", "groundwater_health_index",
            "flood_defence_index", "expected_annual_damage_billion",
        ]
        
    def initialize(self, state: WorldState) -> None:
        """Initialize water module."""
        
        module_state = state.water_delta
        
        # Initial values
        module_state.set("sea_level_rise_cm", 0)
        module_state.set("flood_defence_index", 0.9)
        module_state.set("groundwater_health_index", 0.8)
        
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        """Advance water module."""
        
        module_state = state.water_delta
        
        # Get climate inputs
        climate = state.climate_atmosphere
        module_state.set("drought_index", climate.get("drought_index", 0.2))
        module_state.set("extreme_rain_index", climate.get("extreme_rain_index", 0.3))
        
        # Compute all sub-modules
        for submod in [self.coastal, self.rivers, self.polders, self.groundwater, self.flood_defence]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
        
        # Record key time series
        module_state.record("sea_level_rise_cm", module_state.get("sea_level_rise_cm"))
        module_state.record("flood_defence_index", module_state.get("flood_defence_index"))
        
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        """Return water module outputs."""
        module_state = state.water_delta
        return {key: module_state.get(key) for key in self.outputs}
