"""
Governance, Policy & Finance Module

Sub-modules:
- National Policy: Klimaatakkoord, Deltaprogramma, NPNL
- Regional & Municipal: Provinces, gemeenten, RES
- Water Boards: Waterschappen governance
- Finance & Incentives: SDE++, carbon pricing, subsidies

Data Sources:
- Rijksoverheid policy documents
- CBS government finance
- PBL policy evaluations
- UvW water board data

Models:
- Policy simulation frameworks
- Economic assessment tools
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class NationalPolicy(SubModule):
    """National climate and environmental policy."""
    
    def __init__(self):
        super().__init__("national_policy", "governance_finance")
        
        # Key policy targets
        self.klimaatakkoord = {
            "co2_reduction_2030": 0.55,  # 55% vs 1990
            "co2_reduction_2050": 0.95,  # Near zero
            "renewable_electricity_2030": 0.80,
        }
        
        self.deltaprogramma = {
            "flood_safety_standard": "1:10000",  # Central Holland
            "adaptation_budget_billion": 1.5,  # Per year
        }
        
        self.npnl = {  # Nationaal Programma Landelijk Gebied
            "nitrogen_reduction_2030": 0.50,
            "nature_target_2030_ha": 700_000,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute policy implementation progress."""
        
        year = world_state.current_year
        
        # Get actual emissions from modules
        co2_energy = world_state.energy_system.get("co2_energy_mt", 60)
        co2_transport = world_state.transport_mobility.get("co2_transport_total_mt", 50)
        co2_industry = world_state.industrial_economic.get("co2_industry_mt", 55)
        co2_agri = world_state.agri_food.get("co2_agriculture_mt", 25)
        
        total_co2 = co2_energy + co2_transport + co2_industry + co2_agri
        
        # 1990 baseline ~220 Mt
        baseline_1990 = 220
        current_reduction = 1 - total_co2 / baseline_1990
        
        # Target progress
        if year <= 2030:
            target = self.klimaatakkoord["co2_reduction_2030"] * (year - 2023) / 7
        else:
            target = self.klimaatakkoord["co2_reduction_2030"] + \
                    (self.klimaatakkoord["co2_reduction_2050"] - self.klimaatakkoord["co2_reduction_2030"]) * \
                    (year - 2030) / 20
        
        # Policy effectiveness index
        policy_effectiveness = min(1.5, current_reduction / max(0.1, target))
        
        # Nitrogen progress
        nh3_kt = world_state.agri_food.get("nh3_kt", 100)
        nitrogen_reduction = 1 - nh3_kt / 100
        
        return {
            "co2_total_mt": total_co2,
            "co2_reduction_vs_1990": current_reduction,
            "target_reduction": target,
            "policy_effectiveness": policy_effectiveness,
            "nitrogen_reduction": nitrogen_reduction,
        }


class RegionalMunicipal(SubModule):
    """Regional and municipal governance."""
    
    def __init__(self):
        super().__init__("regional", "governance_finance")
        
        # RES (Regional Energy Strategy) regions
        self.res_regions = 30
        
        # Municipal data
        self.baseline = {
            "municipalities": 342,
            "provinces": 12,
            "climate_plans_share": 0.70,  # Share with climate adaptation plan
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute regional implementation."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Climate plans adoption
        plans_growth = 0.05
        plans_share = min(1.0, self.baseline["climate_plans_share"] + plans_growth * years)
        
        # RES progress (RE deployment)
        re_share = world_state.energy_system.get("renewable_share", 0.40)
        res_progress = min(1.0, re_share / 0.80)  # Fraction of 80% target
        
        # Local implementation capacity (improves with experience)
        implementation_capacity = min(1.0, 0.6 + 0.03 * years)
        
        return {
            "climate_plans_share": plans_share,
            "res_progress": res_progress,
            "implementation_capacity": implementation_capacity,
        }


class WaterBoards(SubModule):
    """Water board governance."""
    
    def __init__(self):
        super().__init__("water_boards", "governance_finance")
        
        # 21 water boards
        self.baseline = {
            "water_boards": 21,
            "annual_investment_billion": 3.0,
            "levee_km_managed": 18_000,
            "pumping_stations": 3_500,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute water governance metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Investment needs grow with climate change
        slr = world_state.water_delta.get("sea_level_rise_cm", 0)
        investment_multiplier = 1 + slr / 50 * 0.3  # 30% more investment per 50cm SLR
        
        investment = self.baseline["annual_investment_billion"] * investment_multiplier
        
        # Flood defense condition
        infra_condition = world_state.water_delta.get("flood_defence_condition", 0.85)
        
        # Emergency preparedness
        preparedness = min(1.0, 0.7 + 0.02 * years)
        
        return {
            "water_board_investment_billion": investment,
            "flood_defence_condition": infra_condition,
            "emergency_preparedness": preparedness,
        }


class FinanceIncentives(SubModule):
    """Climate finance and incentives."""
    
    def __init__(self):
        super().__init__("finance", "governance_finance")
        
        # Baseline (2023)
        self.baseline = {
            "sde_budget_billion": 13,  # SDE++ annual
            "carbon_price_eur": 80,  # EU ETS
            "climate_fund_billion": 35,  # National Climate Fund
            "private_investment_billion": 20,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute finance metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Carbon price trajectory (EU ETS)
        carbon_growth = 0.05  # 5% per year
        carbon_price = self.baseline["carbon_price_eur"] * (1 + carbon_growth) ** years
        carbon_price = min(200, carbon_price)  # Cap at €200
        
        # SDE++ budget
        sde_growth = 0.03
        sde_budget = self.baseline["sde_budget_billion"] * (1 + sde_growth) ** years
        
        # Private investment (follows policy certainty)
        policy_effectiveness = module_state.get("policy_effectiveness", 1.0)
        private_inv = self.baseline["private_investment_billion"] * (1 + 0.05 * years) * policy_effectiveness
        
        # Total climate investment
        total_investment = sde_budget + private_inv + self.baseline["climate_fund_billion"] / 10
        
        # Stranded asset risk (fossil infrastructure)
        re_share = world_state.energy_system.get("renewable_share", 0.40)
        stranded_risk = max(0, (1 - re_share) * 50)  # €50B at risk baseline
        
        return {
            "carbon_price_eur": carbon_price,
            "sde_budget_billion": sde_budget,
            "total_climate_investment_billion": total_investment,
            "stranded_asset_risk_billion": stranded_risk,
        }


class GovernanceFinanceModule(BaseModule):
    """
    Governance, Policy & Finance Module
    
    Dependencies: All other modules (for assessment)
    Outputs to: All modules (policy drivers)
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("governance_finance", config)
        
        # This module depends on all others for assessment
        self.dependencies = [
            "energy_system", "transport_mobility", "industrial_economic",
            "agri_food", "water_delta", "health_social"
        ]
        
        self.national = NationalPolicy()
        self.regional = RegionalMunicipal()
        self.water_boards = WaterBoards()
        self.finance = FinanceIncentives()
        
        self.outputs = [
            "co2_total_mt", "co2_reduction_vs_1990", "policy_effectiveness",
            "carbon_price_eur", "total_climate_investment_billion",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.governance_finance
        module_state.set("co2_total_mt", 180)
        module_state.set("co2_reduction_vs_1990", 0.18)
        module_state.set("carbon_price_eur", 80)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.governance_finance
        
        for submod in [self.national, self.regional, self.water_boards, self.finance]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.governance_finance
        return {key: module_state.get(key) for key in self.outputs}
