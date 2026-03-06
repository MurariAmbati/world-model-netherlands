"""
Land Use & Ecosystems Module

Sub-modules:
- Agricultural Land: Grassland, arable, horticulture areas
- Urban Areas: Built-up, expansion, density
- Nature Areas: Natura 2000, NNN, connectivity
- Peatlands & Subsidence: Peat oxidation, CO2, land subsidence

Data Sources:
- CBS Bestand Bodemgebruik (BBG)
- INSPIRE Land Use Netherlands
- Natura 2000 & NNN polygons
- BRO/DINOloket subsurface data
- Environmental Data Compendium

Open-source model references:
- GeoDMS / Land Use Scanner logic
- PCSE/WOFOST for crop response
"""

from typing import Dict, Any, List
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class AgriculturalLand(SubModule):
    """Agricultural land area and productivity."""
    
    def __init__(self):
        super().__init__("agricultural_land", "land_ecosystems")
        
        # Baseline areas (1000 ha, 2020)
        self.baseline_areas = {
            "grassland": 980,
            "arable": 520,
            "horticulture_open": 85,
            "greenhouse": 10,
            "total_agri": 1800,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute agricultural land changes."""
        
        year = world_state.current_year
        
        # Long-term trend: agricultural land decreasing ~0.3%/year
        decline_rate = 0.003
        years = year - 2020
        
        total_agri = self.baseline_areas["total_agri"] * (1 - decline_rate) ** years
        grassland = self.baseline_areas["grassland"] * (1 - decline_rate * 1.2) ** years
        
        return {
            "agricultural_land_kha": total_agri,
            "grassland_kha": grassland,
            "arable_kha": self.baseline_areas["arable"] * (1 - decline_rate * 0.8) ** years,
            "greenhouse_kha": self.baseline_areas["greenhouse"],  # stable
        }


class UrbanAreas(SubModule):
    """Urban land use and expansion."""
    
    def __init__(self):
        super().__init__("urban_areas", "land_ecosystems")
        
        # Baseline (1000 ha, 2020)
        self.baseline = {
            "built_up": 340,
            "infrastructure": 120,
            "total_urban": 460,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute urban expansion."""
        
        year = world_state.current_year
        
        # Urban growth ~0.5%/year
        growth_rate = 0.005
        years = year - 2020
        
        total_urban = self.baseline["total_urban"] * (1 + growth_rate) ** years
        
        # Sealed surface fraction of urban
        sealed_fraction = 0.65
        
        return {
            "urban_area_kha": total_urban,
            "built_up_kha": self.baseline["built_up"] * (1 + growth_rate) ** years,
            "sealed_surface_kha": total_urban * sealed_fraction,
            "urban_expansion_rate": growth_rate,
        }


class NatureAreas(SubModule):
    """Nature reserves and ecological network."""
    
    def __init__(self):
        super().__init__("nature_areas", "land_ecosystems")
        
        # Baseline (1000 ha)
        self.baseline = {
            "natura2000": 162,  # sites
            "natura2000_area": 450,
            "nnn_area": 700,  # Natuurnetwerk Nederland target
            "nnn_realized": 550,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute nature area status."""
        
        year = world_state.current_year
        
        # Gradual NNN realization
        nnn_growth = 5  # kha/year
        years = year - 2020
        
        nnn_realized = min(self.baseline["nnn_area"], 
                          self.baseline["nnn_realized"] + nnn_growth * years)
        
        # Ecosystem health depends on climate stress and connectivity
        drought_stress = module_state.get("groundwater_drought_stress", 0.2)
        
        connectivity_index = nnn_realized / self.baseline["nnn_area"]
        ecosystem_health = max(0, min(1, connectivity_index - drought_stress * 0.3))
        
        return {
            "natura2000_area_kha": self.baseline["natura2000_area"],
            "nnn_realized_kha": nnn_realized,
            "nnn_target_kha": self.baseline["nnn_area"],
            "nature_connectivity_index": connectivity_index,
            "ecosystem_health_index": ecosystem_health,
        }


class PeatlandsSubsidence(SubModule):
    """Peatland management and subsidence."""
    
    def __init__(self):
        super().__init__("peatlands", "land_ecosystems")
        
        # Baseline
        self.baseline = {
            "peat_area_kha": 290,
            "peat_agri_kha": 230,
            "peat_nature_kha": 60,
            "subsidence_rate_mm_yr": 6,  # drained peat
            "co2_per_mm_subsidence": 2.26,  # tCO2/ha/yr per mm
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute peatland subsidence and emissions."""
        
        year = world_state.current_year
        
        # Policy lever for rewetting
        rewetting_policy = module_state.get("peat_rewetting_target", 0.1)  # fraction
        
        # Calculate rewetted area over time
        years = year - 2024
        rewetted_fraction = min(rewetting_policy, rewetting_policy * years / 30)
        
        peat_drained = self.baseline["peat_agri_kha"] * (1 - rewetted_fraction)
        peat_rewetted = self.baseline["peat_agri_kha"] * rewetted_fraction
        
        # Subsidence rates
        subsidence_drained = self.baseline["subsidence_rate_mm_yr"]
        subsidence_rewetted = 1.0  # mm/yr when rewetted
        
        # Average subsidence
        avg_subsidence = (peat_drained * subsidence_drained + 
                         peat_rewetted * subsidence_rewetted) / self.baseline["peat_agri_kha"]
        
        # CO2 emissions
        co2_peat_mt = (peat_drained * subsidence_drained * self.baseline["co2_per_mm_subsidence"] +
                      peat_rewetted * subsidence_rewetted * self.baseline["co2_per_mm_subsidence"]) / 1000
        
        # Cumulative subsidence since 2024
        cumulative_subsidence_cm = avg_subsidence * years / 10
        
        return {
            "peat_drained_kha": peat_drained,
            "peat_rewetted_kha": peat_rewetted,
            "peat_subsidence_rate_mm_yr": avg_subsidence,
            "co2_peat_mt_yr": co2_peat_mt,
            "cumulative_subsidence_cm": cumulative_subsidence_cm,
        }


class LandEcosystemsModule(BaseModule):
    """
    Land Use & Ecosystems Module
    
    Dependencies: climate_atmosphere, water_delta, governance_finance
    Outputs to: water_delta, agricultural_food, built_environment, climate_atmosphere
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("land_ecosystems", config)
        
        self.dependencies = ["climate_atmosphere", "water_delta"]
        
        self.agri_land = AgriculturalLand()
        self.urban = UrbanAreas()
        self.nature = NatureAreas()
        self.peatlands = PeatlandsSubsidence()
        
        self.outputs = [
            "agricultural_land_kha", "urban_area_kha", "natura2000_area_kha",
            "ecosystem_health_index", "co2_peat_mt_yr", "peat_subsidence_rate_mm_yr",
        ]
        
    def initialize(self, state: WorldState) -> None:
        """Initialize land module."""
        module_state = state.land_ecosystems
        module_state.set("agricultural_land_kha", 1800)
        module_state.set("urban_area_kha", 460)
        module_state.set("ecosystem_health_index", 0.6)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        """Advance land module."""
        module_state = state.land_ecosystems
        
        # Get water inputs
        water = state.water_delta
        module_state.set("groundwater_drought_stress", water.get("groundwater_drought_stress", 0.2))
        
        # Get policy inputs
        gov = state.governance_finance
        module_state.set("peat_rewetting_target", gov.get("peat_rewetting_target", 0.1))
        
        # Compute sub-modules
        for submod in [self.agri_land, self.urban, self.nature, self.peatlands]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.land_ecosystems
        return {key: module_state.get(key) for key in self.outputs}
