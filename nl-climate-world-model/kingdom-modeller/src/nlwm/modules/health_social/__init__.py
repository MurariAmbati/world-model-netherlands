"""
Health, Social & Demographic Module

Sub-modules:
- Public Health & Climate: Heat mortality, air quality health, vector-borne disease
- Population Distribution: Demographics, migration, urbanization
- Vulnerable Groups: Elderly, children, low-income
- Behavior & Lifestyle: Adaptation behavior, mobility patterns

Data Sources:
- CBS Population statistics
- RIVM health data
- GGD regional health
- KNMI/RIVM heat mortality studies

Open-source models:
- AirQ+ (health impacts)
- PRODEM (demographics)
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class PublicHealthClimate(SubModule):
    """Climate-related health impacts."""
    
    def __init__(self):
        super().__init__("public_health", "health_social")
        
        # Baseline (2023)
        self.baseline = {
            "heat_deaths_per_year": 400,  # Excess mortality during heat
            "air_quality_deaths_per_year": 11000,  # PM2.5 + NO2
            "lyme_cases_per_year": 27000,
            "allergies_prevalence": 0.25,  # 25% population
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute health impacts."""
        
        year = world_state.current_year
        
        # Climate variables
        temp_increase = world_state.climate_atmosphere.get("temperature_anomaly_c", 0)
        tropical_days = world_state.climate_atmosphere.get("tropical_days", 8)
        heatwave_days = world_state.climate_atmosphere.get("heatwave_days", 3)
        pm25 = world_state.climate_atmosphere.get("pm25_ug_m3", 11)
        
        # UHI effect from built environment
        uhi_effect = world_state.built_environment.get("uhi_effect_c", 2.5)
        
        # Heat mortality scales non-linearly
        heat_multiplier = 1 + (tropical_days / 8 - 1) * 0.5 + (heatwave_days / 3 - 1) * 0.3
        heat_multiplier *= (1 + uhi_effect * 0.1)  # UHI increases risk
        heat_deaths = self.baseline["heat_deaths_per_year"] * max(1, heat_multiplier)
        
        # Air quality deaths (improves with cleaner air)
        aq_improvement = max(0.5, pm25 / 11)
        aq_deaths = self.baseline["air_quality_deaths_per_year"] * aq_improvement
        
        # Lyme disease (warming extends tick season)
        lyme_multiplier = 1 + temp_increase * 0.05
        lyme_cases = self.baseline["lyme_cases_per_year"] * lyme_multiplier
        
        # Allergies (longer pollen season)
        allergy_increase = 0.005 * (year - 2023)
        allergy_prevalence = min(0.40, self.baseline["allergies_prevalence"] + allergy_increase)
        
        return {
            "heat_deaths": int(heat_deaths),
            "air_quality_deaths": int(aq_deaths),
            "lyme_cases": int(lyme_cases),
            "allergy_prevalence": allergy_prevalence,
            "climate_health_burden_index": (heat_deaths / 400 + aq_deaths / 11000) / 2,
        }


class PopulationDistribution(SubModule):
    """Demographics and distribution."""
    
    def __init__(self):
        super().__init__("population", "health_social")
        
        # Baseline (2023)
        self.baseline = {
            "total_population": 17_800_000,
            "growth_rate": 0.003,
            
            # Age distribution
            "under_20_share": 0.21,
            "20_65_share": 0.61,
            "over_65_share": 0.18,
            
            # Urbanization
            "randstad_share": 0.45,  # 45% in Randstad
            "urban_share": 0.75,
        }
        
        # CBS projections
        self.projected_2050 = {
            "total_population": 19_300_000,
            "over_65_share": 0.26,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute population metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Population growth (slowing)
        if year <= 2050:
            progress = years / 27
            population = self.baseline["total_population"] + \
                        (self.projected_2050["total_population"] - self.baseline["total_population"]) * progress
        else:
            population = self.projected_2050["total_population"] * (1 + 0.001 * (year - 2050))
        
        # Aging
        if year <= 2050:
            over_65 = self.baseline["over_65_share"] + \
                     (self.projected_2050["over_65_share"] - self.baseline["over_65_share"]) * progress
        else:
            over_65 = min(0.30, self.projected_2050["over_65_share"] + 0.002 * (year - 2050))
        
        # Urbanization continues
        urban_growth = 0.002
        urban_share = min(0.85, self.baseline["urban_share"] + urban_growth * years)
        
        return {
            "total_population": int(population),
            "over_65_share": over_65,
            "urban_share": urban_share,
            "dependency_ratio": over_65 / (1 - over_65 - 0.18),  # Elderly / working age
        }


class VulnerableGroups(SubModule):
    """Vulnerable population groups."""
    
    def __init__(self):
        super().__init__("vulnerable_groups", "health_social")
        
        # Baseline
        self.baseline = {
            "elderly_alone_million": 1.2,
            "chronic_illness_million": 5.5,
            "low_income_million": 2.0,
            "energy_poverty_share": 0.05,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute vulnerable population metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Elderly alone grows with aging
        over_65_share = module_state.get("over_65_share", 0.18)
        elderly_alone = self.baseline["elderly_alone_million"] * (1 + over_65_share / 0.18 - 1)
        
        # Chronic illness
        chronic_growth = 0.01
        chronic_ill = self.baseline["chronic_illness_million"] * (1 + chronic_growth) ** years
        
        # Energy poverty (affected by energy costs)
        base_energy_poverty = self.baseline["energy_poverty_share"]
        heat_pump_share = world_state.energy_system.get("heat_pump_share", 0.05)
        # Energy poverty reduces with efficient heating
        energy_poverty = max(0.02, base_energy_poverty * (1 - heat_pump_share))
        
        # Climate vulnerability index
        vulnerability = (elderly_alone / 1.2 + chronic_ill / 5.5 + energy_poverty / 0.05) / 3
        
        return {
            "elderly_alone_million": elderly_alone,
            "chronic_illness_million": chronic_ill,
            "energy_poverty_share": energy_poverty,
            "climate_vulnerability_index": vulnerability,
        }


class BehaviorLifestyle(SubModule):
    """Behavior and lifestyle patterns."""
    
    def __init__(self):
        super().__init__("behavior", "health_social")
        
        # Baseline
        self.baseline = {
            "climate_concern_share": 0.65,
            "sustainable_consumption_index": 0.30,
            "active_transport_share": 0.30,  # Walking + cycling
            "meat_reduction_share": 0.15,  # Flexitarian+
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute behavior metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Climate concern grows with impacts
        temp_increase = world_state.climate_atmosphere.get("temperature_anomaly_c", 0)
        concern = min(0.90, self.baseline["climate_concern_share"] + 0.01 * years + 0.02 * temp_increase)
        
        # Sustainable behavior follows concern with lag
        sustainable = min(0.70, self.baseline["sustainable_consumption_index"] + 0.015 * years)
        
        # Active transport
        bike_share = world_state.transport_mobility.get("bike_modal_share", 0.27)
        active_transport = bike_share + 0.05  # Add walking
        
        # Meat reduction
        meat_reduction = min(0.50, self.baseline["meat_reduction_share"] + 0.015 * years)
        
        return {
            "climate_concern_share": concern,
            "sustainable_consumption_index": sustainable,
            "active_transport_share": active_transport,
            "meat_reduction_share": meat_reduction,
        }


class HealthSocialModule(BaseModule):
    """
    Health, Social & Demographic Module
    
    Dependencies: climate_atmosphere, built_environment, energy_system, transport_mobility
    Outputs to: governance_finance (for policy feedback)
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("health_social", config)
        
        self.dependencies = ["climate_atmosphere", "built_environment", "energy_system", "transport_mobility"]
        
        self.public_health = PublicHealthClimate()
        self.population = PopulationDistribution()
        self.vulnerable = VulnerableGroups()
        self.behavior = BehaviorLifestyle()
        
        self.outputs = [
            "heat_deaths", "total_population", "over_65_share",
            "climate_vulnerability_index", "climate_concern_share",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.health_social
        module_state.set("total_population", 17_800_000)
        module_state.set("heat_deaths", 400)
        module_state.set("climate_vulnerability_index", 1.0)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.health_social
        
        for submod in [self.population, self.public_health, self.vulnerable, self.behavior]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.health_social
        return {key: module_state.get(key) for key in self.outputs}
