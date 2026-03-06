"""Industry & Economy module.

Computes industry and macroeconomic indicators including:
- Industrial emissions and energy use
- Circular-economy metrics
- Employment and labour productivity
- Trade balance effects
- Climate-damage costs to industry
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class IndustryEconomyModule(IndexModule):
    """
    Industry and economy module.

    Models the interaction between climate change, energy transition
    and the Dutch industrial sector and wider economy.

    Outputs
    -------
    - industry.emissions_mt_co2: Industrial CO2 emissions (Mt CO2/yr)
    - industry.energy_use_pj: Industrial final energy use (PJ/yr)
    - industry.circular_rate: Circular material use rate (0-1)
    - industry.employment_m: Total employed persons (million)
    - industry.labour_productivity_index: Labour productivity index (1.0)
    - industry.climate_damage_gdp_pct: Climate-damage as % of GDP
    - industry.trade_balance_bn_eur: Goods trade balance (billion EUR/yr)
    - industry.green_patents_index: Green-technology patents index (1.0)
    """

    name = "industry_economy"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "energy"]
    outputs = [
        "industry.emissions_mt_co2",
        "industry.energy_use_pj",
        "industry.circular_rate",
        "industry.employment_m",
        "industry.labour_productivity_index",
        "industry.climate_damage_gdp_pct",
        "industry.trade_balance_bn_eur",
        "industry.green_patents_index",
    ]

    # Baseline values (ca. 2024 Netherlands)
    BASELINE = {
        "emissions_mt_co2": 55,  # Mt CO2/yr (industry + refineries, CBS)
        "energy_use_pj": 1_200,  # PJ/yr final energy
        "circular_rate": 0.13,  # 13 % (CBS/PBL)
        "employment_m": 9.5,  # million employed (CBS)
        "labour_productivity_index": 1.0,
        "climate_damage_gdp_pct": 0.3,  # % of GDP
        "trade_balance_bn_eur": 80,  # billion EUR/yr
        "green_patents_index": 1.0,
    }

    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """Compute industry and economy indicators for the given year."""
        # Climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        heatwave_days = state.ts.get("climate.heatwave_days", 8.0)

        # Energy inputs
        renewable_share = state.ts.get("energy.renewable_share", 0.35)
        energy_emissions = state.ts.get("energy.emissions_mt_co2", 45.0)

        # Policy levers
        carbon_price = scenario.get("carbon_price_eur", 80)
        circular_policy = scenario.get("circular_economy_ambition", 1.0)
        transition_speed = scenario.get("energy_transition_speed", 1.0)

        # Industrial emissions
        ind_emissions = self._compute_industrial_emissions(
            year, carbon_price, transition_speed
        )
        energy_use = self._compute_energy_use(year, carbon_price, transition_speed)

        # Circular economy
        circular = self._compute_circular_rate(year, circular_policy)

        # Labour market
        employment = self._compute_employment(year, delta_t, transition_speed)
        productivity = self._compute_productivity(delta_t, heatwave_days)

        # Climate damage
        damage = self._compute_climate_damage(delta_t, heatwave_days)

        # Trade
        trade = self._compute_trade_balance(year, delta_t, transition_speed)

        # Innovation
        green_patents = self._compute_green_patents(year, carbon_price, transition_speed)

        # Store
        state.ts["industry.emissions_mt_co2"] = ind_emissions
        state.ts["industry.energy_use_pj"] = energy_use
        state.ts["industry.circular_rate"] = circular
        state.ts["industry.employment_m"] = employment
        state.ts["industry.labour_productivity_index"] = productivity
        state.ts["industry.climate_damage_gdp_pct"] = damage
        state.ts["industry.trade_balance_bn_eur"] = trade
        state.ts["industry.green_patents_index"] = green_patents

        return state

    # ------------------------------------------------------------------
    # Private computation helpers
    # ------------------------------------------------------------------

    def _compute_industrial_emissions(
        self, year: int, carbon_price: float, transition: float
    ) -> float:
        """Compute industrial CO2 emissions (Mt CO2/yr)."""
        baseline = self.BASELINE["emissions_mt_co2"]
        years = max(0, year - 2024)

        # Carbon-price drives abatement (log response)
        price_factor = 1 - 0.1 * np.log1p(carbon_price / 80)
        transition_factor = max(0.2, 1 - 0.02 * transition * years)

        return max(5, baseline * price_factor * transition_factor)

    def _compute_energy_use(
        self, year: int, carbon_price: float, transition: float
    ) -> float:
        """Compute industrial final energy use (PJ/yr)."""
        baseline = self.BASELINE["energy_use_pj"]
        years = max(0, year - 2024)

        # Efficiency improvement + electrification
        efficiency_gain = 0.01 * transition * years
        return max(400, baseline * (1 - efficiency_gain))

    def _compute_circular_rate(self, year: int, ambition: float) -> float:
        """Compute circular material-use rate (0-1)."""
        baseline = self.BASELINE["circular_rate"]
        years = max(0, year - 2024)

        # NL target: 50 % circular by 2030
        growth = 0.02 * ambition  # 2 pp/yr at ambition=1
        return float(np.clip(baseline + growth * years, 0, 0.8))

    def _compute_employment(
        self, year: int, delta_t: float, transition: float
    ) -> float:
        """Compute total employment (million)."""
        baseline = self.BASELINE["employment_m"]
        years = max(0, year - 2024)

        # Slow demographic growth plus green jobs
        demographic = 0.002 * years
        green_jobs = 0.005 * transition * years * 0.1
        climate_loss = -0.001 * delta_t * years * 0.01

        return max(8.0, baseline + demographic + green_jobs + climate_loss)

    def _compute_productivity(self, delta_t: float, heatwave_days: float) -> float:
        """Compute labour productivity index (1.0 = baseline)."""
        # Heatwaves reduce outdoor and even indoor productivity
        heat_penalty = -0.002 * max(0, heatwave_days - 8)
        chronic_effect = -0.005 * max(0, delta_t - 1.5)

        return max(0.85, 1.0 + heat_penalty + chronic_effect)

    def _compute_climate_damage(self, delta_t: float, heatwave_days: float) -> float:
        """Compute climate damage as % of GDP."""
        baseline = self.BASELINE["climate_damage_gdp_pct"]

        # Quadratic damage function
        damage = baseline + 0.1 * delta_t ** 2
        heat_extra = 0.01 * max(0, heatwave_days - 15)

        return damage + heat_extra

    def _compute_trade_balance(
        self, year: int, delta_t: float, transition: float
    ) -> float:
        """Compute goods trade balance (billion EUR/yr)."""
        baseline = self.BASELINE["trade_balance_bn_eur"]
        years = max(0, year - 2024)

        # Energy transition reduces fossil imports, adds tech exports
        fossil_import_saving = 1 * transition * years * 0.1
        # Climate disruption hurts global supply chains
        climate_disruption = -0.5 * delta_t

        return baseline + fossil_import_saving + climate_disruption

    def _compute_green_patents(
        self, year: int, carbon_price: float, transition: float
    ) -> float:
        """Compute green-technology patents index (1.0 = baseline year)."""
        years = max(0, year - 2024)

        # Innovation responds to carbon price and policy ambition
        growth = 0.05 * transition + 0.02 * np.log1p(carbon_price / 80)
        return 1.0 + growth * years
