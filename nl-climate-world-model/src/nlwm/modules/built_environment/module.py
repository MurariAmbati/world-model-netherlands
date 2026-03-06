"""Built Environment module.

Computes built-environment indicators including:
- Housing stock and energy performance
- Urban heat island effect
- Pluvial and fluvial flood exposure
- Infrastructure vulnerability
- Green roof / adaptation uptake
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class BuiltEnvironmentModule(IndexModule):
    """
    Built environment module.

    Computes indicators for buildings, infrastructure and urban
    climate-resilience, driven by climate forcing and adaptation
    policy.

    Outputs
    -------
    - built.housing_stock_k: Total dwellings (thousands)
    - built.housing_energy_label_avg: Average energy label (A=1 .. G=7)
    - built.uhi_delta_c: Urban heat island intensity (deg C)
    - built.pluvial_flood_exposure_k: Dwellings exposed to pluvial flooding (thousands)
    - built.flood_damage_eur: Annual expected flood damage (EUR)
    - built.heat_discomfort_days: Days with indoor overheating
    - built.green_roof_pct: Green-roof coverage in cities (%)
    - built.infra_damage_index: Infrastructure climate-damage index (0-1)
    """

    name = "built_environment"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "water_delta"]
    outputs = [
        "built.housing_stock_k",
        "built.housing_energy_label_avg",
        "built.uhi_delta_c",
        "built.pluvial_flood_exposure_k",
        "built.flood_damage_eur",
        "built.heat_discomfort_days",
        "built.green_roof_pct",
        "built.infra_damage_index",
    ]

    # Baseline values (ca. 2024 Netherlands)
    BASELINE = {
        "housing_stock_k": 8_100,  # thousand dwellings (CBS)
        "housing_energy_label_avg": 4.0,  # D-label average
        "uhi_delta_c": 2.0,  # typical UHI for NL cities (deg C)
        "pluvial_flood_exposure_k": 350,  # thousand dwellings
        "flood_damage_eur": 200_000_000,  # EUR/yr (PBL/Deltares)
        "heat_discomfort_days": 10,  # days/yr with indoor overheating
        "green_roof_pct": 2.0,  # %
        "infra_damage_index": 0.05,  # 0-1
    }

    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """Compute built-environment indicators for the given year."""
        # Climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        heatwave_days = state.ts.get("climate.heatwave_days", 8.0)
        precip_annual = state.ts.get("climate.precip_annual", 850.0)

        # Water inputs
        slr_cm = state.ts.get("water.sea_level_rise_cm", 0.0)
        subsidence = state.ts.get("water.subsidence_rate_mm_yr", 5.0)

        # Policy levers
        renovation_rate = scenario.get("building_renovation_rate", 0.02)
        green_adaptation = scenario.get("green_adaptation_investment", 1.0)
        new_build_per_year = scenario.get("new_build_per_year_k", 75)

        # Housing stock
        housing_stock = self._compute_housing_stock(year, new_build_per_year)
        energy_label = self._compute_energy_label(year, renovation_rate)

        # Urban heat
        uhi = self._compute_uhi(delta_t, green_adaptation)
        heat_discomfort = self._compute_heat_discomfort(delta_t, heatwave_days, energy_label)

        # Flooding
        pluvial_exposure = self._compute_pluvial_exposure(precip_annual, housing_stock)
        flood_damage = self._compute_flood_damage(
            slr_cm, precip_annual, subsidence, green_adaptation
        )

        # Green roofs
        green_roof = self._compute_green_roof(year, green_adaptation)

        # Infrastructure damage
        infra_damage = self._compute_infra_damage(delta_t, precip_annual, subsidence)

        # Store
        state.ts["built.housing_stock_k"] = housing_stock
        state.ts["built.housing_energy_label_avg"] = energy_label
        state.ts["built.uhi_delta_c"] = uhi
        state.ts["built.pluvial_flood_exposure_k"] = pluvial_exposure
        state.ts["built.flood_damage_eur"] = flood_damage
        state.ts["built.heat_discomfort_days"] = heat_discomfort
        state.ts["built.green_roof_pct"] = green_roof
        state.ts["built.infra_damage_index"] = infra_damage

        return state

    # ------------------------------------------------------------------
    # Private computation helpers
    # ------------------------------------------------------------------

    def _compute_housing_stock(self, year: int, new_build_k: float) -> float:
        """Compute total housing stock (thousands)."""
        baseline = self.BASELINE["housing_stock_k"]
        years = max(0, year - 2024)
        return baseline + new_build_k * years

    def _compute_energy_label(self, year: int, renovation_rate: float) -> float:
        """Compute average energy label (1=A .. 7=G)."""
        baseline = self.BASELINE["housing_energy_label_avg"]
        years = max(0, year - 2024)

        # Each year, renovation_rate fraction moves one label better
        improvement = renovation_rate * years
        return max(1.0, baseline - improvement)

    def _compute_uhi(self, delta_t: float, green_invest: float) -> float:
        """Compute urban heat island intensity (deg C above rural)."""
        baseline = self.BASELINE["uhi_delta_c"]

        # UHI amplifies background warming
        warming_effect = 0.3 * delta_t

        # Green infrastructure mitigates
        green_effect = -0.2 * max(0, green_invest - 1.0)

        return max(0.5, baseline + warming_effect + green_effect)

    def _compute_heat_discomfort(
        self, delta_t: float, heatwave_days: float, energy_label: float
    ) -> float:
        """Compute indoor heat-discomfort days/yr."""
        baseline = self.BASELINE["heat_discomfort_days"]

        # More heatwave days => more discomfort
        hw_effect = (heatwave_days - 8) * 0.5

        # Better-insulated homes may overheat more (double-edged)
        insulation_penalty = max(0, (4 - energy_label) * 1.5)

        return max(0, baseline + hw_effect + insulation_penalty)

    def _compute_pluvial_exposure(
        self, precip_annual: float, housing_k: float
    ) -> float:
        """Compute dwellings exposed to pluvial flooding (thousands)."""
        baseline = self.BASELINE["pluvial_flood_exposure_k"]
        precip_ratio = precip_annual / 850
        stock_ratio = housing_k / self.BASELINE["housing_stock_k"]

        return baseline * precip_ratio * stock_ratio

    def _compute_flood_damage(
        self,
        slr_cm: float,
        precip: float,
        subsidence: float,
        adaptation: float,
    ) -> float:
        """Compute annual expected flood damage (EUR)."""
        baseline = self.BASELINE["flood_damage_eur"]

        slr_factor = 1 + slr_cm * 0.015
        precip_factor = precip / 850
        subsidence_factor = 1 + (subsidence - 5) * 0.02
        adaptation_factor = 1 / max(0.5, adaptation)

        return baseline * slr_factor * precip_factor * subsidence_factor * adaptation_factor

    def _compute_green_roof(self, year: int, investment: float) -> float:
        """Compute green-roof coverage in cities (%)."""
        baseline = self.BASELINE["green_roof_pct"]
        years = max(0, year - 2024)

        # Annual uptake accelerated by investment
        annual_gain = 0.3 * investment
        return min(30, baseline + annual_gain * years)

    def _compute_infra_damage(
        self, delta_t: float, precip: float, subsidence: float
    ) -> float:
        """Compute infrastructure climate-damage index (0-1)."""
        baseline = self.BASELINE["infra_damage_index"]

        temp_effect = 0.01 * delta_t
        precip_effect = 0.005 * (precip / 850 - 1)
        subsidence_effect = 0.005 * max(0, subsidence - 5)

        return float(np.clip(baseline + temp_effect + precip_effect + subsidence_effect, 0, 1))
