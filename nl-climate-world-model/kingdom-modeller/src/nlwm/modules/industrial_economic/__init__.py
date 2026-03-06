"""
Industrial & Economic Module

Sub-modules:
- Heavy Industry: Steel, chemicals, refineries
- Manufacturing & Logistics: Production, supply chains
- Services & Tech Economy: Finance, IT, business services
- Tourism: Visits, revenue, climate impacts

Data Sources:
- CBS National Accounts
- NEa emissions registry
- PBL KEV
- NBTC tourism statistics

Open-source models:
- IMAGE/TIMER (industrial)
- GAINS (emissions)
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class HeavyIndustry(SubModule):
    """Heavy industry: steel, chemicals, refineries."""
    
    def __init__(self):
        super().__init__("heavy_industry", "industrial_economic")
        
        # Baseline (2023)
        self.baseline = {
            "co2_industry_mt": 55,  # Total industrial emissions
            "steel_mt": 7,
            "chemicals_mt": 40,  # Various products
            "refinery_capacity_mt": 60,
            
            # Key emitters
            "tata_steel_mt": 12,
            "chemelot_mt": 8,
            "rotterdam_industry_mt": 15,
        }
        
        # Decarbonization targets
        self.targets_2030 = {
            "co2_reduction": 0.40,  # 40% reduction
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute heavy industry metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Decarbonization pathway
        if year <= 2030:
            reduction = self.targets_2030["co2_reduction"] * years / 7
        else:
            reduction = self.targets_2030["co2_reduction"] + 0.03 * (year - 2030)
        
        reduction = min(0.90, reduction)
        
        co2_industry = self.baseline["co2_industry_mt"] * (1 - reduction)
        
        # Production relatively stable (efficiency gains)
        steel_production = self.baseline["steel_mt"] * (1 - 0.005 * years)  # Slight decline
        
        # Hydrogen demand for industry
        h2_industry_mt = min(2.0, reduction * 2)  # Up to 2 Mt H2
        
        # Electricity demand increase (electrification)
        electricity_demand_twh = 30 + reduction * 20  # Base + electrification
        
        return {
            "co2_industry_mt": co2_industry,
            "steel_production_mt": steel_production,
            "h2_industry_demand_mt": h2_industry_mt,
            "industry_electricity_twh": electricity_demand_twh,
        }


class ManufacturingLogistics(SubModule):
    """Manufacturing and logistics."""
    
    def __init__(self):
        super().__init__("manufacturing", "industrial_economic")
        
        # Baseline
        self.baseline = {
            "manufacturing_gva_billion": 70,
            "logistics_gva_billion": 45,
            "warehousing_m2_million": 40,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute manufacturing metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Manufacturing growth modest
        mfg_growth = 0.015
        mfg_gva = self.baseline["manufacturing_gva_billion"] * (1 + mfg_growth) ** years
        
        # Logistics growth
        log_growth = 0.025  # Stronger from e-commerce
        log_gva = self.baseline["logistics_gva_billion"] * (1 + log_growth) ** years
        
        # Warehousing
        wh_growth = 0.02
        warehousing = self.baseline["warehousing_m2_million"] * (1 + wh_growth) ** years
        
        return {
            "manufacturing_gva_billion": mfg_gva,
            "logistics_gva_billion": log_gva,
            "warehousing_m2_million": warehousing,
        }


class ServicesTechEconomy(SubModule):
    """Services and technology economy."""
    
    def __init__(self):
        super().__init__("services_tech", "industrial_economic")
        
        # Baseline
        self.baseline = {
            "services_gva_billion": 500,
            "tech_sector_gva_billion": 50,
            "financial_services_gva_billion": 60,
            "employment_million": 9.5,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute services sector metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Services growth
        services_growth = 0.02
        services_gva = self.baseline["services_gva_billion"] * (1 + services_growth) ** years
        
        # Tech sector faster growth
        tech_growth = 0.05
        tech_gva = self.baseline["tech_sector_gva_billion"] * (1 + tech_growth) ** years
        
        # Employment
        emp_growth = 0.005
        employment = self.baseline["employment_million"] * (1 + emp_growth) ** years
        
        # Total GDP contribution
        gdp_billion = services_gva + tech_gva + self.baseline["financial_services_gva_billion"]
        
        return {
            "services_gva_billion": services_gva,
            "tech_gva_billion": tech_gva,
            "employment_million": employment,
            "gdp_services_billion": gdp_billion,
        }


class Tourism(SubModule):
    """Tourism sector."""
    
    def __init__(self):
        super().__init__("tourism", "industrial_economic")
        
        # Baseline (2023)
        self.baseline = {
            "international_visitors_million": 20,
            "domestic_trips_million": 100,
            "tourism_revenue_billion": 30,
            "hotel_nights_million": 45,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute tourism metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Climate impacts on tourism
        temp_increase = world_state.climate_atmosphere.get("temperature_anomaly_c", 0)
        
        # Warmer summers might boost domestic, but extremes hurt
        heat_days = world_state.climate_atmosphere.get("tropical_days", 8)
        
        # International visitor growth
        int_growth = 0.03 - 0.01 * (heat_days > 15)  # Reduced if too hot
        int_visitors = self.baseline["international_visitors_million"] * (1 + int_growth) ** years
        
        # Revenue growth
        revenue_growth = 0.025
        revenue = self.baseline["tourism_revenue_billion"] * (1 + revenue_growth) ** years
        
        return {
            "international_visitors_million": int_visitors,
            "tourism_revenue_billion": revenue,
        }


class IndustrialEconomicModule(BaseModule):
    """
    Industrial & Economic Module
    
    Dependencies: energy_system, transport_mobility
    Outputs to: climate_atmosphere, energy_system, health_social
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("industrial_economic", config)
        
        self.dependencies = ["energy_system", "transport_mobility"]
        
        self.heavy_industry = HeavyIndustry()
        self.manufacturing = ManufacturingLogistics()
        self.services_tech = ServicesTechEconomy()
        self.tourism = Tourism()
        
        self.outputs = [
            "co2_industry_mt", "gdp_services_billion", "employment_million",
            "h2_industry_demand_mt", "tourism_revenue_billion",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.industrial_economic
        module_state.set("co2_industry_mt", 55)
        module_state.set("employment_million", 9.5)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.industrial_economic
        
        for submod in [self.heavy_industry, self.manufacturing, self.services_tech, self.tourism]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.industrial_economic
        return {key: module_state.get(key) for key in self.outputs}
