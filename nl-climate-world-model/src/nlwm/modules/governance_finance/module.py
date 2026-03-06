"""Governance & Finance module.

Computes governance and financial indicators including:
- Climate adaptation costs
- Flood defense investments
- Insurance and damage costs
- Policy effectiveness metrics
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class GovernanceFinanceModule(IndexModule):
    """
    Governance and finance module.
    
    Computes economic and governance indicators based on climate
    impacts and policy choices. Includes:
    - Climate adaptation costs
    - Flood defense and water management costs
    - Climate damage estimates
    - Insurance and risk transfer
    - Policy effectiveness metrics
    
    Outputs
    -------
    - governance.adaptation_cost_eur: Annual adaptation spending (EUR)
    - governance.flood_defense_cost_eur: Flood defense investment (EUR)
    - governance.climate_damage_eur: Climate-related damages (EUR)
    - governance.insurance_payouts_eur: Insurance payouts (EUR)
    - governance.gdp_impact_pct: GDP impact of climate change (%)
    - governance.policy_effectiveness: Policy effectiveness index (0-1)
    """
    
    name = "governance_finance"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "water_delta", "health_social"]
    outputs = [
        "governance.adaptation_cost_eur",
        "governance.flood_defense_cost_eur",
        "governance.water_management_cost_eur",
        "governance.health_cost_eur",
        "governance.climate_damage_eur",
        "governance.insurance_payouts_eur",
        "governance.gdp_eur",
        "governance.gdp_impact_pct",
        "governance.adaptation_gap_eur",
        "governance.policy_effectiveness",
        "governance.stranded_assets_risk",
    ]
    
    # Economic parameters (2024 EUR)
    ECONOMIC = {
        "gdp_2024": 1_000_000_000_000,  # 1 trillion EUR
        "gdp_growth_rate": 0.015,  # 1.5% annual growth
        "flood_defense_baseline": 1_500_000_000,  # 1.5B EUR/year (Delta Programme)
        "water_management_baseline": 500_000_000,  # 500M EUR/year
        "health_spending_share": 0.11,  # 11% of GDP
    }
    
    # Cost parameters
    COST_PARAMS = {
        "slr_cost_per_cm": 100_000_000,  # 100M EUR per cm SLR
        "heatwave_cost_per_day": 50_000_000,  # 50M EUR per heatwave day
        "drought_cost_per_day": 30_000_000,  # 30M EUR per drought day
        "aq_cost_per_death": 3_000_000,  # 3M EUR value of statistical life
        "flood_damage_per_event": 10_000_000_000,  # 10B EUR per major flood
    }
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute governance and finance indicators for the given year.
        
        Parameters
        ----------
        state : State
            Current model state
        year : int
            Simulation year
        scenario : dict
            Scenario parameters including policy levers
            
        Returns
        -------
        State
            Updated state with governance indicators
        """
        # Get climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        heatwave_days = state.ts.get("climate.heatwave_days", 8)
        drought_index = state.ts.get("climate.drought_index", 0.0)
        
        # Get water inputs
        slr_cm = state.ts.get("water.sea_level_rise_cm", 0.0)
        flood_risk = state.ts.get("water.flood_risk_index", 0.1)
        drought_risk = state.ts.get("water.drought_risk_index", 0.1)
        
        # Get health inputs
        heat_mortality = state.ts.get("health.heat_mortality", 0)
        aq_mortality = state.ts.get("health.aq_mortality", 0)
        aq_dalys = state.ts.get("health.aq_dalys", 0)
        
        # Get scenario parameters (policy levers)
        flood_adaptation = scenario.get("flood_adaptation_investment", 1.0)
        health_adaptation = scenario.get("health_adaptation", 1.0)
        carbon_price = scenario.get("carbon_price_eur", 80)
        
        # Compute GDP
        gdp = self._compute_gdp(year)
        
        # Compute costs
        flood_defense_cost = self._compute_flood_defense_cost(
            slr_cm, flood_risk, flood_adaptation
        )
        water_management_cost = self._compute_water_management_cost(
            drought_risk, slr_cm
        )
        health_cost = self._compute_health_cost(
            heat_mortality, aq_mortality, aq_dalys, health_adaptation
        )
        
        # Total adaptation cost
        adaptation_cost = flood_defense_cost + water_management_cost + health_cost
        
        # Compute damages
        climate_damage = self._compute_climate_damage(
            heatwave_days, drought_index, flood_risk
        )
        
        # Insurance payouts
        insurance_payouts = self._compute_insurance_payouts(
            climate_damage, flood_risk
        )
        
        # GDP impact
        gdp_impact = self._compute_gdp_impact(
            climate_damage, adaptation_cost, gdp
        )
        
        # Adaptation gap
        adaptation_gap = self._compute_adaptation_gap(
            slr_cm, delta_t, adaptation_cost
        )
        
        # Policy effectiveness
        policy_effectiveness = self._compute_policy_effectiveness(
            adaptation_cost,
            climate_damage,
            flood_adaptation,
            health_adaptation,
        )
        
        # Stranded assets risk
        stranded_assets_risk = self._compute_stranded_assets_risk(
            carbon_price, year
        )
        
        # Store in state
        state.ts["governance.adaptation_cost_eur"] = adaptation_cost
        state.ts["governance.flood_defense_cost_eur"] = flood_defense_cost
        state.ts["governance.water_management_cost_eur"] = water_management_cost
        state.ts["governance.health_cost_eur"] = health_cost
        state.ts["governance.climate_damage_eur"] = climate_damage
        state.ts["governance.insurance_payouts_eur"] = insurance_payouts
        state.ts["governance.gdp_eur"] = gdp
        state.ts["governance.gdp_impact_pct"] = gdp_impact
        state.ts["governance.adaptation_gap_eur"] = adaptation_gap
        state.ts["governance.policy_effectiveness"] = policy_effectiveness
        state.ts["governance.stranded_assets_risk"] = stranded_assets_risk
        
        return state
    
    def _compute_gdp(self, year: int) -> float:
        """Compute GDP for given year."""
        baseline_year = 2024
        growth_rate = self.ECONOMIC["gdp_growth_rate"]
        
        years = year - baseline_year
        return self.ECONOMIC["gdp_2024"] * (1 + growth_rate) ** years
    
    def _compute_flood_defense_cost(
        self,
        slr_cm: float,
        flood_risk: float,
        investment_factor: float,
    ) -> float:
        """Compute flood defense investment needs."""
        baseline = self.ECONOMIC["flood_defense_baseline"]
        
        # Additional cost scales with SLR
        slr_cost = self.COST_PARAMS["slr_cost_per_cm"] * slr_cm
        
        # Risk-responsive investment
        risk_factor = 1 + flood_risk
        
        return (baseline + slr_cost) * investment_factor * risk_factor
    
    def _compute_water_management_cost(
        self,
        drought_risk: float,
        slr_cm: float,
    ) -> float:
        """Compute water management costs."""
        baseline = self.ECONOMIC["water_management_baseline"]
        
        # Drought adaptation costs
        drought_cost = baseline * drought_risk
        
        # Salt intrusion management
        salt_cost = slr_cm * 10_000_000  # 10M EUR per cm SLR
        
        return baseline + drought_cost + salt_cost
    
    def _compute_health_cost(
        self,
        heat_mortality: float,
        aq_mortality: float,
        aq_dalys: float,
        health_adaptation: float,
    ) -> float:
        """Compute health-related costs."""
        # Value of statistical life
        vsl = self.COST_PARAMS["aq_cost_per_death"]
        
        # Mortality costs
        mortality_cost = (heat_mortality + aq_mortality) * vsl
        
        # DALY costs (approximately 50k EUR per DALY)
        daly_cost = aq_dalys * 50_000
        
        # Adaptation reduces future health costs
        adaptation_savings = 0.1 * mortality_cost * (health_adaptation - 1)
        
        return mortality_cost + daly_cost - adaptation_savings
    
    def _compute_climate_damage(
        self,
        heatwave_days: float,
        drought_index: float,
        flood_risk: float,
    ) -> float:
        """Compute total climate damages."""
        # Heatwave damages
        heatwave_damage = heatwave_days * self.COST_PARAMS["heatwave_cost_per_day"]
        
        # Drought damages (negative index = drier)
        drought_days = max(0, -drought_index * 30)
        drought_damage = drought_days * self.COST_PARAMS["drought_cost_per_day"]
        
        # Expected flood damage
        flood_damage = flood_risk * self.COST_PARAMS["flood_damage_per_event"]
        
        return heatwave_damage + drought_damage + flood_damage
    
    def _compute_insurance_payouts(
        self,
        climate_damage: float,
        flood_risk: float,
    ) -> float:
        """Compute expected insurance payouts."""
        # Assume 30% of damages are insured
        insured_fraction = 0.3
        
        # Flood-specific insurance
        flood_insurance = flood_risk * 500_000_000  # 500M EUR risk pool
        
        return climate_damage * insured_fraction + flood_insurance
    
    def _compute_gdp_impact(
        self,
        climate_damage: float,
        adaptation_cost: float,
        gdp: float,
    ) -> float:
        """Compute GDP impact as percentage."""
        total_cost = climate_damage + adaptation_cost
        return (total_cost / gdp) * 100
    
    def _compute_adaptation_gap(
        self,
        slr_cm: float,
        delta_t: float,
        current_spending: float,
    ) -> float:
        """Compute gap between needed and current adaptation."""
        # Estimated needed adaptation (rough approximation)
        needed_flood = slr_cm * 200_000_000  # 200M EUR per cm SLR
        needed_other = delta_t * 500_000_000  # 500M EUR per °C
        
        needed_total = needed_flood + needed_other + 2_000_000_000  # Base need
        
        return max(0, needed_total - current_spending)
    
    def _compute_policy_effectiveness(
        self,
        adaptation_cost: float,
        damage: float,
        flood_investment: float,
        health_investment: float,
    ) -> float:
        """Compute policy effectiveness index (0-1)."""
        # Ratio of prevented damage to spending
        if adaptation_cost == 0:
            return 0.5
        
        # Assume adaptation prevents 50% of baseline damage
        baseline_damage = damage * 2  # Counterfactual without adaptation
        prevented_damage = baseline_damage - damage
        
        # Cost-benefit ratio
        cb_ratio = prevented_damage / adaptation_cost
        
        # Investment levels boost effectiveness
        investment_boost = 0.1 * (flood_investment + health_investment - 2) / 2
        
        effectiveness = min(1.0, 0.4 + 0.3 * np.tanh(cb_ratio) + investment_boost)
        
        return effectiveness
    
    def _compute_stranded_assets_risk(
        self,
        carbon_price: float,
        year: int,
    ) -> float:
        """Compute stranded assets risk from transition."""
        # Higher carbon price and later transition = higher risk
        
        # Transition progress (0 to 1 by 2050)
        if year <= 2024:
            transition = 0.0
        elif year >= 2050:
            transition = 1.0
        else:
            transition = (year - 2024) / (2050 - 2024)
        
        # Carbon price effect
        price_factor = carbon_price / 100  # Normalized to 100 EUR/t
        
        # Risk peaks in middle of transition
        peak_risk = 4 * transition * (1 - transition)
        
        return peak_risk * price_factor
