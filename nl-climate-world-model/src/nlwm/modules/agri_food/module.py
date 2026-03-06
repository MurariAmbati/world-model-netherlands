"""Agriculture & Food module.

Computes agricultural and food-system indicators including:
- Crop yields (arable, horticulture)
- Livestock production and emissions
- Nitrogen surplus
- Food security indices
- Agricultural adaptation (irrigation, crop choice)
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class AgriFoodModule(IndexModule):
    """
    Agriculture and food systems module.

    Models the impact of climate change, water availability and
    policy on Dutch agriculture and food production.

    Outputs
    -------
    - agri.crop_yield_index: Arable crop yield relative to baseline (1.0)
    - agri.horticulture_yield_index: Greenhouse/open horticulture yield index (1.0)
    - agri.livestock_units_k: Livestock units (thousands)
    - agri.livestock_emissions_mt: Livestock CH4 + N2O (Mt CO2eq/yr)
    - agri.nitrogen_surplus_kg_ha: Nitrogen surplus (kg N/ha/yr)
    - agri.farm_income_index: Farm income relative to baseline (1.0)
    - agri.irrigated_area_pct: Share of arable land irrigated (%)
    - agri.food_price_index: Consumer food price index (100 = baseline)
    - agri.farmland_ha: Total agricultural land (ha)
    """

    name = "agri_food"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "water_delta"]
    outputs = [
        "agri.crop_yield_index",
        "agri.horticulture_yield_index",
        "agri.livestock_units_k",
        "agri.livestock_emissions_mt",
        "agri.nitrogen_surplus_kg_ha",
        "agri.farm_income_index",
        "agri.irrigated_area_pct",
        "agri.food_price_index",
        "agri.farmland_ha",
    ]

    # Baseline values (ca. 2020 Netherlands)
    BASELINE = {
        "crop_yield_index": 1.0,
        "horticulture_yield_index": 1.0,
        "livestock_units_k": 4_000,  # thousand livestock units (CBS)
        "livestock_emissions_mt": 19,  # Mt CO2eq/yr
        "nitrogen_surplus_kg_ha": 130,  # kg N/ha/yr (PBL)
        "farm_income_index": 1.0,
        "irrigated_area_pct": 5,  # % of arable land
        "food_price_index": 100,
        "farmland_ha": 1_820_000,  # ha (CBS)
    }

    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """Compute agriculture and food indicators for the given year."""
        # Climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        drought_index = state.ts.get("climate.drought_index", 0.0)
        precip_summer = state.ts.get("climate.precip_summer", 225.0)

        # Water inputs
        groundwater = state.ts.get("water.groundwater_summer", -0.5)
        salt_intrusion = state.ts.get("water.salt_intrusion_km", 25.0)

        # Policy levers
        livestock_reduction = scenario.get("livestock_reduction_rate", 0.0)
        nitrogen_policy = scenario.get("nitrogen_policy_strictness", 1.0)
        urbanisation_rate = scenario.get("urbanisation_rate", 0.003)

        # Crop yields
        crop_yield = self._compute_crop_yield(delta_t, drought_index, precip_summer, salt_intrusion)
        hort_yield = self._compute_horticulture_yield(delta_t)

        # Livestock
        livestock = self._compute_livestock(year, livestock_reduction)
        livestock_emissions = self._compute_livestock_emissions(livestock, nitrogen_policy)
        nitrogen = self._compute_nitrogen_surplus(livestock, nitrogen_policy)

        # Economics
        farm_income = self._compute_farm_income(crop_yield, livestock)
        food_price = self._compute_food_price(crop_yield, delta_t)

        # Irrigation (adaptation)
        irrigated = self._compute_irrigation(drought_index, delta_t)

        # Farmland area
        farmland = self._compute_farmland(year, urbanisation_rate)

        # Store
        state.ts["agri.crop_yield_index"] = crop_yield
        state.ts["agri.horticulture_yield_index"] = hort_yield
        state.ts["agri.livestock_units_k"] = livestock
        state.ts["agri.livestock_emissions_mt"] = livestock_emissions
        state.ts["agri.nitrogen_surplus_kg_ha"] = nitrogen
        state.ts["agri.farm_income_index"] = farm_income
        state.ts["agri.irrigated_area_pct"] = irrigated
        state.ts["agri.food_price_index"] = food_price
        state.ts["agri.farmland_ha"] = farmland

        return state

    # ------------------------------------------------------------------
    # Private computation helpers
    # ------------------------------------------------------------------

    def _compute_crop_yield(
        self,
        delta_t: float,
        drought_index: float,
        precip_summer: float,
        salt_intrusion: float,
    ) -> float:
        """Compute arable crop yield index (1.0 = baseline)."""
        # Moderate warming is beneficial; >2 C starts to hurt
        if delta_t <= 1.5:
            temp_effect = 0.02 * delta_t
        else:
            temp_effect = 0.03 - 0.04 * (delta_t - 1.5)

        # Summer drought is damaging
        drought_effect = 0.05 * drought_index  # negative index -> loss

        # Salt intrusion reduces yields in coastal areas
        salt_effect = -0.002 * max(0, salt_intrusion - 25)

        return float(np.clip(1.0 + temp_effect + drought_effect + salt_effect, 0.4, 1.3))

    def _compute_horticulture_yield(self, delta_t: float) -> float:
        """Compute horticulture yield index (greenhouse + open)."""
        # Greenhouses buffer climate; open horticulture more sensitive
        # CO2 fertilisation effect (minor positive)
        co2_effect = 0.01 * delta_t
        # Heat stress penalty
        heat_penalty = -0.005 * max(0, delta_t - 2) ** 2

        return float(np.clip(1.0 + co2_effect + heat_penalty, 0.6, 1.2))

    def _compute_livestock(self, year: int, reduction_rate: float) -> float:
        """Compute livestock units (thousands)."""
        baseline = self.BASELINE["livestock_units_k"]
        years = max(0, year - 2024)

        # Policy-driven reduction (Nationaal Programma Landelijk Gebied)
        return max(baseline * 0.4, baseline * (1 - reduction_rate) ** years)

    def _compute_livestock_emissions(
        self, livestock_k: float, nitrogen_policy: float
    ) -> float:
        """Compute livestock emissions (Mt CO2eq/yr)."""
        baseline = self.BASELINE["livestock_emissions_mt"]
        stock_ratio = livestock_k / self.BASELINE["livestock_units_k"]

        # Stricter nitrogen policy forces lower-emission practices
        policy_factor = 1 - 0.1 * max(0, nitrogen_policy - 1.0)

        return max(2, baseline * stock_ratio * policy_factor)

    def _compute_nitrogen_surplus(
        self, livestock_k: float, nitrogen_policy: float
    ) -> float:
        """Compute nitrogen surplus (kg N/ha/yr)."""
        baseline = self.BASELINE["nitrogen_surplus_kg_ha"]
        stock_ratio = livestock_k / self.BASELINE["livestock_units_k"]
        policy_factor = 1 / max(0.5, nitrogen_policy)

        return max(30, baseline * stock_ratio * policy_factor)

    def _compute_farm_income(self, crop_yield: float, livestock_k: float) -> float:
        """Compute farm income index relative to baseline."""
        crop_component = 0.4 * crop_yield
        livestock_component = 0.6 * (livestock_k / self.BASELINE["livestock_units_k"])

        return crop_component + livestock_component

    def _compute_food_price(self, crop_yield: float, delta_t: float) -> float:
        """Compute food price index (100 = 2024 baseline)."""
        # Lower yields drive up prices
        supply_factor = 1 / max(0.5, crop_yield)

        # Global climate impact on imports
        global_factor = 1 + 0.01 * delta_t

        return 100 * supply_factor * global_factor

    def _compute_irrigation(self, drought_index: float, delta_t: float) -> float:
        """Compute irrigated share of arable land (%)."""
        baseline = self.BASELINE["irrigated_area_pct"]

        # Farmers irrigate more as drought increases
        drought_pressure = -3 * drought_index  # negative index => more irrigation
        heat_pressure = 1.0 * delta_t

        return float(np.clip(baseline + drought_pressure + heat_pressure, 0, 40))

    def _compute_farmland(self, year: int, urbanisation_rate: float) -> float:
        """Compute total agricultural land (ha)."""
        baseline = self.BASELINE["farmland_ha"]
        years = max(0, year - 2024)

        # Urbanisation and nature restoration eat into farmland
        loss = urbanisation_rate * baseline * years
        return max(baseline * 0.7, baseline - loss)
