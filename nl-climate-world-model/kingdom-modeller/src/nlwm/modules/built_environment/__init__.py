"""
Built Environment & Urban Planning Module

Sub-modules:
- Buildings: Housing stock, energy labels, heating
- Urban Design: Density, green space, heat islands
- Critical Infrastructure: Water, sewage, power, telecom
- Resilience Features: Flood-proofing, heat adaptation

Data Sources:
- BAG (Basisregistratie Adressen en Gebouwen)
- EP-online (energy labels)
- CBS Woningvoorraad
- Klimaateffectatlas
- PDOK

Open-source models:
- CityGML
- TEASER (building energy)
- SUEWS (urban climate)
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class Buildings(SubModule):
    """Building stock and energy performance."""
    
    def __init__(self):
        super().__init__("buildings", "built_environment")
        
        # Baseline housing stock (2023)
        self.baseline = {
            "total_dwellings": 8_100_000,
            "new_construction_per_year": 80_000,
            "demolition_per_year": 15_000,
            
            # Energy labels distribution
            "label_a_share": 0.25,
            "label_b_share": 0.15,
            "label_c_share": 0.20,
            "label_def_share": 0.40,
            
            # Building age
            "pre_1945_share": 0.20,
            "1945_1975_share": 0.30,
            "1975_2000_share": 0.30,
            "post_2000_share": 0.20,
        }
        
        # Target: 100,000 new dwellings/year
        self.target_construction = 100_000
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute building stock metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Construction ramp-up
        construction = min(self.target_construction, 
                         self.baseline["new_construction_per_year"] + 5000 * years)
        
        # Stock growth
        net_growth = construction - self.baseline["demolition_per_year"]
        total_dwellings = self.baseline["total_dwellings"] + net_growth * years
        
        # Energy label improvement (renovation + new build)
        label_a_growth = 0.03  # 3% more A labels per year
        label_a_share = min(0.80, self.baseline["label_a_share"] + label_a_growth * years)
        
        # Average energy use (kWh/m2/year)
        baseline_energy = 150
        efficiency_gain = 0.02
        avg_energy_kwh_m2 = baseline_energy * (1 - efficiency_gain) ** years
        
        # Housing shortage (2023: ~390k)
        shortage_2023 = 390_000
        shortage_reduction = max(0, net_growth - 70_000)  # Need 70k/yr to match population
        housing_shortage = max(0, shortage_2023 - shortage_reduction * years)
        
        return {
            "total_dwellings": total_dwellings,
            "housing_shortage": housing_shortage,
            "label_a_share": label_a_share,
            "avg_energy_kwh_m2": avg_energy_kwh_m2,
            "new_construction": construction,
        }


class UrbanDesign(SubModule):
    """Urban form and green infrastructure."""
    
    def __init__(self):
        super().__init__("urban_design", "built_environment")
        
        # Baseline
        self.baseline = {
            "urban_green_share": 0.20,  # of urban area
            "avg_uhi_effect_c": 2.5,  # Urban heat island
            "sealed_surface_share": 0.45,  # impervious
            "population_density_per_km2": 520,  # national average
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute urban design metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Climate temperature increase
        temp_increase = world_state.climate_atmosphere.get("temperature_anomaly_c", 0)
        
        # Urban greening policy
        green_growth = 0.005
        green_share = min(0.35, self.baseline["urban_green_share"] + green_growth * years)
        
        # UHI affected by greening and climate
        # More green = less UHI, but climate makes it worse
        uhi_effect = self.baseline["avg_uhi_effect_c"] * (1 - green_share + 0.20) + temp_increase * 0.5
        
        # Unsealing campaigns
        sealed_decline = 0.005
        sealed_share = max(0.30, self.baseline["sealed_surface_share"] - sealed_decline * years)
        
        return {
            "urban_green_share": green_share,
            "uhi_effect_c": uhi_effect,
            "sealed_surface_share": sealed_share,
        }


class CriticalInfrastructure(SubModule):
    """Water, sewage, power, and telecom infrastructure."""
    
    def __init__(self):
        super().__init__("critical_infrastructure", "built_environment")
        
        # Baseline
        self.baseline = {
            "water_main_km": 120_000,
            "sewer_km": 110_000,
            "avg_pipe_age_years": 45,
            "replacement_rate": 0.015,  # 1.5% per year
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute infrastructure status."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Average age changes with replacement
        replacement_rate = module_state.get("infra_investment_multiplier", 1.0) * self.baseline["replacement_rate"]
        avg_age = self.baseline["avg_pipe_age_years"] + years * (1 - replacement_rate * 10)
        
        # Condition index (1 = perfect, 0 = failing)
        condition = max(0.3, 1 - avg_age / 100)
        
        # Sewer overflow risk (from rainfall and capacity)
        heavy_rain_increase = world_state.climate_atmosphere.get("heavy_rain_days", 15) / 15
        overflow_risk = min(1.0, heavy_rain_increase * (1 - condition))
        
        return {
            "infra_condition_index": condition,
            "sewer_overflow_risk": overflow_risk,
            "avg_pipe_age": avg_age,
        }


class ResilienceFeatures(SubModule):
    """Climate adaptation features."""
    
    def __init__(self):
        super().__init__("resilience", "built_environment")
        
        # Baseline adoption rates
        self.baseline = {
            "green_roof_share": 0.02,
            "rain_garden_share": 0.01,
            "flood_proof_buildings_share": 0.05,
            "cool_pavement_share": 0.01,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute resilience adoption."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Adoption accelerates with policy
        adaptation_policy = module_state.get("adaptation_investment", 1.0)
        
        green_roof = min(0.30, self.baseline["green_roof_share"] + 0.01 * years * adaptation_policy)
        rain_garden = min(0.20, self.baseline["rain_garden_share"] + 0.008 * years * adaptation_policy)
        flood_proof = min(0.40, self.baseline["flood_proof_buildings_share"] + 0.015 * years * adaptation_policy)
        cool_pavement = min(0.25, self.baseline["cool_pavement_share"] + 0.008 * years * adaptation_policy)
        
        # Composite resilience index
        resilience_index = (green_roof + rain_garden + flood_proof + cool_pavement) / 4 / 0.30
        
        return {
            "green_roof_share": green_roof,
            "rain_garden_share": rain_garden,
            "flood_proof_share": flood_proof,
            "cool_pavement_share": cool_pavement,
            "resilience_index": min(1.0, resilience_index),
        }


class BuiltEnvironmentModule(BaseModule):
    """
    Built Environment & Urban Planning Module
    
    Dependencies: climate_atmosphere, energy_system, land_ecosystems
    Outputs to: energy_system, health_social, water_delta
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("built_environment", config)
        
        self.dependencies = ["climate_atmosphere", "energy_system"]
        
        self.buildings = Buildings()
        self.urban_design = UrbanDesign()
        self.critical_infra = CriticalInfrastructure()
        self.resilience = ResilienceFeatures()
        
        self.outputs = [
            "total_dwellings", "housing_shortage", "label_a_share",
            "uhi_effect_c", "resilience_index", "infra_condition_index",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.built_environment
        module_state.set("total_dwellings", 8_100_000)
        module_state.set("housing_shortage", 390_000)
        module_state.set("resilience_index", 0.10)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.built_environment
        
        for submod in [self.buildings, self.urban_design, self.critical_infra, self.resilience]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.built_environment
        return {key: module_state.get(key) for key in self.outputs}
