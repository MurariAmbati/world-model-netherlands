"""Land Use & Ecosystems module.

Computes land and ecosystem indicators including:
- Biodiversity indices (MSA, habitat quality)
- Forest health and carbon stocks
- Peatland degradation and emissions
- Natura 2000 area condition
- Green/blue infrastructure coverage
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class LandEcosystemsModule(IndexModule):
    """
    Land use and ecosystems module.

    Computes indicators for biodiversity, habitat condition,
    peatland degradation, and land-use change driven by climate
    and policy scenarios.

    Outputs
    -------
    - land.msa_index: Mean Species Abundance (0-1)
    - land.natura2000_condition: Favourable conservation status share (0-1)
    - land.forest_area_ha: Total forest area (ha)
    - land.forest_carbon_mt: Forest carbon stock (Mt C)
    - land.peat_area_ha: Remaining peatland area (ha)
    - land.peat_co2_mt: Peatland CO2 emissions (Mt CO2/yr)
    - land.urban_green_pct: Urban green space share (%)
    - land.soil_sealing_pct: Sealed soil share (%)
    - land.wetland_area_ha: Wetland area (ha)
    """

    name = "land_ecosystems"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "water_delta"]
    outputs = [
        "land.msa_index",
        "land.natura2000_condition",
        "land.forest_area_ha",
        "land.forest_carbon_mt",
        "land.peat_area_ha",
        "land.peat_co2_mt",
        "land.urban_green_pct",
        "land.soil_sealing_pct",
        "land.wetland_area_ha",
    ]

    # Baseline values (ca. 2020 Netherlands)
    BASELINE = {
        "msa_index": 0.40,  # Mean Species Abundance (PBL/GLOBIO)
        "natura2000_condition": 0.25,  # 25% favourable status (WUR/CBS)
        "forest_area_ha": 370_000,  # ha (CBS)
        "forest_carbon_mt": 60,  # Mt C
        "peat_area_ha": 290_000,  # ha remaining peat (PBL)
        "peat_co2_mt": 7.0,  # Mt CO2/yr (PBL)
        "urban_green_pct": 20,  # % urban area that is green
        "soil_sealing_pct": 13,  # % total NL sealed
        "wetland_area_ha": 55_000,  # ha
    }

    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """Compute land and ecosystem indicators for the given year."""
        # Climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        drought_index = state.ts.get("climate.drought_index", 0.0)

        # Water inputs
        groundwater = state.ts.get(
            "water.groundwater_summer", self.BASELINE["msa_index"]
        )
        subsidence = state.ts.get("water.subsidence_rate_mm_yr", 5.0)

        # Policy levers
        nature_investment = scenario.get("nature_investment", 1.0)
        peat_rewetting = scenario.get("peat_rewetting_fraction", 0.0)
        urbanisation_rate = scenario.get("urbanisation_rate", 0.003)

        # Biodiversity
        msa = self._compute_msa(delta_t, drought_index, nature_investment)
        natura2000 = self._compute_natura2000(delta_t, nature_investment)

        # Forests
        forest_area = self._compute_forest_area(year, urbanisation_rate)
        forest_carbon = self._compute_forest_carbon(forest_area, delta_t)

        # Peatlands
        peat_area = self._compute_peat_area(year, peat_rewetting, subsidence)
        peat_co2 = self._compute_peat_emissions(peat_area, groundwater, peat_rewetting)

        # Urban green and soil sealing
        urban_green = self._compute_urban_green(year, nature_investment, urbanisation_rate)
        soil_sealing = self._compute_soil_sealing(year, urbanisation_rate)

        # Wetlands
        wetland_area = self._compute_wetland_area(delta_t, groundwater, nature_investment)

        # Store in state
        state.ts["land.msa_index"] = msa
        state.ts["land.natura2000_condition"] = natura2000
        state.ts["land.forest_area_ha"] = forest_area
        state.ts["land.forest_carbon_mt"] = forest_carbon
        state.ts["land.peat_area_ha"] = peat_area
        state.ts["land.peat_co2_mt"] = peat_co2
        state.ts["land.urban_green_pct"] = urban_green
        state.ts["land.soil_sealing_pct"] = soil_sealing
        state.ts["land.wetland_area_ha"] = wetland_area

        return state

    # ------------------------------------------------------------------
    # Private computation helpers
    # ------------------------------------------------------------------

    def _compute_msa(
        self, delta_t: float, drought_index: float, investment: float
    ) -> float:
        """Compute Mean Species Abundance index (0-1)."""
        baseline = self.BASELINE["msa_index"]

        # Climate pressure: ~2 % loss per degree
        climate_effect = -0.02 * delta_t

        # Drought pressure (negative drought_index = drier)
        drought_effect = 0.01 * drought_index

        # Nature policy investment (>1 = more investment)
        policy_effect = 0.02 * max(0, investment - 1.0)

        return float(np.clip(baseline + climate_effect + drought_effect + policy_effect, 0.0, 1.0))

    def _compute_natura2000(self, delta_t: float, investment: float) -> float:
        """Compute Natura 2000 favourable conservation status share."""
        baseline = self.BASELINE["natura2000_condition"]

        # Warming degrades habitat, investment improves it
        climate_effect = -0.015 * delta_t
        policy_effect = 0.03 * max(0, investment - 1.0)

        return float(np.clip(baseline + climate_effect + policy_effect, 0.0, 1.0))

    def _compute_forest_area(self, year: int, urbanisation: float) -> float:
        """Compute forest area (ha)."""
        baseline = self.BASELINE["forest_area_ha"]
        years = max(0, year - 2024)

        # Slow net loss from urbanisation, countered by planting targets
        loss = urbanisation * baseline * years
        gain = 1000 * years  # National planting ~1000 ha/yr target

        return max(baseline * 0.8, baseline - loss + gain)

    def _compute_forest_carbon(self, forest_area: float, delta_t: float) -> float:
        """Compute forest carbon stock (Mt C)."""
        baseline = self.BASELINE["forest_carbon_mt"]
        area_ratio = forest_area / self.BASELINE["forest_area_ha"]

        # Moderate warming aids growth; severe warming increases stress
        growth_bonus = 0.005 * delta_t if delta_t < 2 else -0.01 * (delta_t - 2)

        return baseline * area_ratio * (1 + growth_bonus)

    def _compute_peat_area(
        self, year: int, rewetting: float, subsidence: float
    ) -> float:
        """Compute remaining peatland area (ha)."""
        baseline = self.BASELINE["peat_area_ha"]
        years = max(0, year - 2024)

        # Subsidence and oxidation reduce area unless rewetted
        loss_rate = 0.005 * (1 - rewetting)  # 0.5 %/yr without rewetting
        # Higher subsidence accelerates loss
        subsidence_factor = subsidence / 5.0

        return max(baseline * 0.5, baseline * (1 - loss_rate * subsidence_factor) ** years)

    def _compute_peat_emissions(
        self, peat_area: float, groundwater: float, rewetting: float
    ) -> float:
        """Compute peatland CO2 emissions (Mt CO2/yr)."""
        baseline = self.BASELINE["peat_co2_mt"]
        area_ratio = peat_area / self.BASELINE["peat_area_ha"]

        # Lower groundwater = more oxidation
        gw_deviation = self.BASELINE.get("groundwater_summer", -0.5) - groundwater
        gw_effect = 1 + gw_deviation * 2  # 2 Mt extra per m lower

        # Rewetting reduces emissions
        rewet_factor = 1 - 0.8 * rewetting

        return max(0, baseline * area_ratio * gw_effect * rewet_factor)

    def _compute_urban_green(
        self, year: int, investment: float, urbanisation: float
    ) -> float:
        """Compute urban green-space share (%)."""
        baseline = self.BASELINE["urban_green_pct"]
        years = max(0, year - 2024)

        # Urbanisation pressure reduces green, investment increases it
        urbanisation_loss = -0.1 * urbanisation * years * 100
        policy_gain = 0.15 * max(0, investment - 1.0) * years

        return float(np.clip(baseline + urbanisation_loss + policy_gain, 5, 50))

    def _compute_soil_sealing(self, year: int, urbanisation: float) -> float:
        """Compute sealed soil share (%)."""
        baseline = self.BASELINE["soil_sealing_pct"]
        years = max(0, year - 2024)

        return float(np.clip(baseline + urbanisation * 100 * years * 0.05, baseline, 25))

    def _compute_wetland_area(
        self, delta_t: float, groundwater: float, investment: float
    ) -> float:
        """Compute wetland area (ha)."""
        baseline = self.BASELINE["wetland_area_ha"]

        # Warming and lower groundwater reduce wetlands
        climate_effect = -0.01 * delta_t * baseline
        gw_deviation = groundwater - (-0.5)
        gw_effect = gw_deviation * 5000  # 5000 ha per m change

        # Restoration investment
        policy_effect = 2000 * max(0, investment - 1.0)

        return max(20_000, baseline + climate_effect + gw_effect + policy_effect)
