"""
Agricultural & Food Module

Sub-modules:
- Livestock & Dairy: Cattle, pigs, poultry, emissions
- Crop Production: Arable crops, yields, inputs
- Greenhouse Horticulture: Westland, energy use
- Food Supply Chains: Processing, trade, losses

Data Sources:
- CBS Landbouwtelling
- LEI/WUR agricultural statistics
- RIVM emissions data
- PBL CLO (Compendium Leefomgeving)

Open-source models:
- WOFOST/PCSE (crop modeling)
- MITERRA-NL (N/P flows)
- MAGNET (trade)
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class LivestockDairy(SubModule):
    """Livestock and dairy farming."""
    
    def __init__(self):
        super().__init__("livestock", "agri_food")
        
        # Baseline livestock (2023)
        self.baseline = {
            "dairy_cattle_heads": 1_570_000,
            "beef_cattle_heads": 300_000,
            "pigs_heads": 11_000_000,
            "poultry_heads": 100_000_000,
            "sheep_heads": 800_000,
            
            # Emissions
            "ch4_livestock_mt_co2eq": 16.5,
            "n2o_livestock_mt_co2eq": 6.0,
            "nh3_livestock_kt": 100,
        }
        
        # Policy: 30% livestock reduction target (nitrogen crisis)
        self.reduction_target = 0.30
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute livestock metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Policy-driven reduction
        policy_strength = module_state.get("nitrogen_policy_strength", 1.0)
        annual_reduction = 0.02 * policy_strength  # 2% per year base
        
        reduction_factor = max(1 - self.reduction_target, (1 - annual_reduction) ** years)
        
        dairy = int(self.baseline["dairy_cattle_heads"] * reduction_factor)
        pigs = int(self.baseline["pigs_heads"] * reduction_factor * 0.9)  # Pigs reduce faster
        
        # Emissions scale with livestock
        ch4 = self.baseline["ch4_livestock_mt_co2eq"] * reduction_factor
        n2o = self.baseline["n2o_livestock_mt_co2eq"] * reduction_factor
        nh3 = self.baseline["nh3_livestock_kt"] * reduction_factor
        
        # Manure surplus
        manure_surplus_index = reduction_factor  # Simplification
        
        return {
            "dairy_cattle_heads": dairy,
            "pigs_heads": pigs,
            "ch4_livestock_mt": ch4,
            "n2o_livestock_mt": n2o,
            "nh3_kt": nh3,
            "manure_surplus_index": manure_surplus_index,
        }


class CropProduction(SubModule):
    """Arable and open-ground crops."""
    
    def __init__(self):
        super().__init__("crops", "agri_food")
        
        # Baseline (2023)
        self.baseline = {
            "arable_land_kha": 540,
            "wheat_yield_t_ha": 9.0,
            "potato_yield_t_ha": 45.0,
            "sugar_beet_yield_t_ha": 85.0,
            "maize_yield_t_ha": 12.0,
            
            # Inputs
            "nitrogen_input_kg_ha": 150,
            "pesticide_use_index": 1.0,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute crop production metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Climate impacts on yields
        temp_increase = world_state.climate_atmosphere.get("temperature_anomaly_c", 0)
        drought_stress = world_state.water_delta.get("drought_stress_index", 0)
        
        # Yield change: slight positive from CO2, negative from extremes
        co2_benefit = 0.002 * years
        heat_stress = -0.01 * max(0, temp_increase - 1.0)
        drought_impact = -0.05 * drought_stress
        
        yield_factor = 1 + co2_benefit + heat_stress + drought_impact
        
        wheat_yield = self.baseline["wheat_yield_t_ha"] * yield_factor
        potato_yield = self.baseline["potato_yield_t_ha"] * yield_factor * 0.98  # More sensitive
        
        # Input reduction policies
        n_reduction_target = 0.20  # 20% reduction by 2030
        if year <= 2030:
            n_factor = 1 - (n_reduction_target * years / 7)
        else:
            n_factor = 0.80
        
        nitrogen_input = self.baseline["nitrogen_input_kg_ha"] * n_factor
        
        return {
            "wheat_yield_t_ha": wheat_yield,
            "potato_yield_t_ha": potato_yield,
            "crop_yield_index": yield_factor,
            "nitrogen_input_kg_ha": nitrogen_input,
        }


class GreenhouseHorticulture(SubModule):
    """Greenhouse production."""
    
    def __init__(self):
        super().__init__("greenhouses", "agri_food")
        
        # Baseline (2023)
        self.baseline = {
            "greenhouse_area_ha": 10_500,
            "energy_use_pj": 110,  # Natural gas dominant
            "production_value_billion": 12,
            "geothermal_share": 0.08,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute greenhouse metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Area slight consolidation
        area_change = -0.005
        area_ha = self.baseline["greenhouse_area_ha"] * (1 + area_change) ** years
        
        # Energy transition
        geothermal_growth = 0.02
        geothermal_share = min(0.40, self.baseline["geothermal_share"] + geothermal_growth * years)
        
        # Energy efficiency improvement
        efficiency_gain = 0.015
        energy_use = self.baseline["energy_use_pj"] * (1 - efficiency_gain) ** years
        
        # CO2 from greenhouses
        gas_share = 1 - geothermal_share - 0.1  # Some electric
        co2_greenhouse_mt = energy_use * gas_share * 0.056  # ~56 kg/GJ
        
        return {
            "greenhouse_area_ha": area_ha,
            "greenhouse_energy_pj": energy_use,
            "geothermal_share": geothermal_share,
            "co2_greenhouse_mt": co2_greenhouse_mt,
        }


class FoodSupplyChain(SubModule):
    """Food processing and trade."""
    
    def __init__(self):
        super().__init__("food_chain", "agri_food")
        
        # Baseline
        self.baseline = {
            "agri_export_billion": 110,
            "food_waste_share": 0.10,  # 10% of production
            "local_food_share": 0.15,
            "organic_share": 0.05,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute food chain metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Export growth slows (intensive farming reduction)
        livestock_factor = module_state.get("manure_surplus_index", 1.0)
        export_growth = 0.02 * livestock_factor
        exports = self.baseline["agri_export_billion"] * (1 + export_growth) ** years
        
        # Food waste reduction
        waste_reduction = 0.01
        food_waste = max(0.03, self.baseline["food_waste_share"] - waste_reduction * years)
        
        # Organic growth
        organic_growth = 0.01
        organic_share = min(0.25, self.baseline["organic_share"] + organic_growth * years)
        
        return {
            "agri_export_billion": exports,
            "food_waste_share": food_waste,
            "organic_share": organic_share,
        }


class AgriFoodModule(BaseModule):
    """
    Agricultural & Food Module
    
    Dependencies: climate_atmosphere, water_delta, land_ecosystems
    Outputs to: climate_atmosphere, water_delta, industrial_economic
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("agri_food", config)
        
        self.dependencies = ["climate_atmosphere", "water_delta", "land_ecosystems"]
        
        self.livestock = LivestockDairy()
        self.crops = CropProduction()
        self.greenhouses = GreenhouseHorticulture()
        self.food_chain = FoodSupplyChain()
        
        self.outputs = [
            "dairy_cattle_heads", "ch4_livestock_mt", "nh3_kt",
            "crop_yield_index", "co2_greenhouse_mt", "agri_export_billion",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.agri_food
        module_state.set("dairy_cattle_heads", 1_570_000)
        module_state.set("ch4_livestock_mt", 16.5)
        module_state.set("nh3_kt", 100)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.agri_food
        
        for submod in [self.livestock, self.crops, self.greenhouses, self.food_chain]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
        # Total agricultural emissions
        co2_total = (
            module_state.get("ch4_livestock_mt", 0) +
            module_state.get("n2o_livestock_mt", 0) +
            module_state.get("co2_greenhouse_mt", 0)
        )
        module_state.set("co2_agriculture_mt", co2_total)
        
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.agri_food
        return {key: module_state.get(key) for key in self.outputs}
