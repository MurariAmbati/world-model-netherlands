"""Tests for the five new domain modules.

Uses the real State (ts dict) and module step(state, year, scenario) interface.
"""
from __future__ import annotations

import pytest

from nlwm.core.state import State
from nlwm.modules.land_ecosystems import LandEcosystemsModule
from nlwm.modules.built_environment import BuiltEnvironmentModule
from nlwm.modules.transport_mobility import TransportMobilityModule
from nlwm.modules.agri_food import AgriFoodModule
from nlwm.modules.industry_economy import IndustryEconomyModule


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_state(year: int = 2024, **ts_overrides) -> State:
    """Create a State pre-populated with typical climate/water outputs."""
    ts = {
        "climate.delta_t": 0.0,
        "climate.t_mean": 10.5,
        "climate.heatwave_days": 8,
        "climate.frost_days": 55,
        "climate.precip_annual": 850,
        "climate.precip_summer": 225,
        "climate.drought_index": 0.0,
        "climate.aqi": 5.0,
        "water.sea_level_rise_cm": 0,
        "water.groundwater_summer": -0.5,
        "water.subsidence_rate_mm_yr": 5,
        "water.rhine_discharge_summer": 1500,
        "water.salt_intrusion_km": 25,
        "energy.renewable_share": 0.35,
        "energy.emissions_mt_co2": 45,
    }
    ts.update(ts_overrides)
    return State(ts=ts, year=year)


DEFAULT_SCENARIO: dict = {
    "knmi_scenario": "GL",
    "horizon": 2050,
}


# ===================================================================
# LandEcosystemsModule
# ===================================================================


class TestLandEcosystemsModule:
    def test_creation(self):
        mod = LandEcosystemsModule()
        assert mod.name == "land_ecosystems"

    def test_step_returns_state(self):
        mod = LandEcosystemsModule()
        state = _make_state()
        result = mod.step(state, 2024, DEFAULT_SCENARIO)
        assert isinstance(result, State)

    def test_all_outputs_set(self):
        mod = LandEcosystemsModule()
        state = mod.step(_make_state(), 2040, DEFAULT_SCENARIO)
        for key in mod.outputs:
            assert key in state.ts, f"Missing output: {key}"

    def test_msa_degrades_with_warming(self):
        mod = LandEcosystemsModule()
        base = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        warm = mod.step(_make_state(year=2050, **{"climate.delta_t": 3.0}), 2050, DEFAULT_SCENARIO)
        assert warm.ts["land.msa_index"] < base.ts["land.msa_index"]

    def test_peat_emissions_reduce_with_rewetting(self):
        mod = LandEcosystemsModule()
        no_rewet = mod.step(_make_state(), 2040, {"peat_rewetting_fraction": 0.0})
        rewet = mod.step(_make_state(), 2040, {"peat_rewetting_fraction": 0.8})
        assert rewet.ts["land.peat_co2_mt"] < no_rewet.ts["land.peat_co2_mt"]


# ===================================================================
# BuiltEnvironmentModule
# ===================================================================


class TestBuiltEnvironmentModule:
    def test_creation(self):
        mod = BuiltEnvironmentModule()
        assert mod.name == "built_environment"

    def test_step_returns_state(self):
        mod = BuiltEnvironmentModule()
        result = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        assert isinstance(result, State)

    def test_all_outputs_set(self):
        mod = BuiltEnvironmentModule()
        state = mod.step(_make_state(), 2040, DEFAULT_SCENARIO)
        for key in mod.outputs:
            assert key in state.ts, f"Missing output: {key}"

    def test_housing_stock_grows(self):
        mod = BuiltEnvironmentModule()
        now = mod.step(_make_state(), 2024, {"new_build_per_year_k": 75})
        later = mod.step(_make_state(year=2040), 2040, {"new_build_per_year_k": 75})
        assert later.ts["built.housing_stock_k"] > now.ts["built.housing_stock_k"]

    def test_uhi_increases_with_warming(self):
        mod = BuiltEnvironmentModule()
        cool = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        warm = mod.step(_make_state(**{"climate.delta_t": 3.0}), 2050, DEFAULT_SCENARIO)
        assert warm.ts["built.uhi_delta_c"] > cool.ts["built.uhi_delta_c"]

    def test_green_roof_grows(self):
        mod = BuiltEnvironmentModule()
        now = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        later = mod.step(_make_state(year=2050), 2050, DEFAULT_SCENARIO)
        assert later.ts["built.green_roof_pct"] > now.ts["built.green_roof_pct"]


# ===================================================================
# TransportMobilityModule
# ===================================================================


class TestTransportMobilityModule:
    def test_creation(self):
        mod = TransportMobilityModule()
        assert mod.name == "transport_mobility"

    def test_step_returns_state(self):
        mod = TransportMobilityModule()
        result = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        assert isinstance(result, State)

    def test_all_outputs_set(self):
        mod = TransportMobilityModule()
        state = mod.step(_make_state(), 2040, DEFAULT_SCENARIO)
        for key in mod.outputs:
            assert key in state.ts, f"Missing output: {key}"

    def test_ev_share_increases(self):
        mod = TransportMobilityModule()
        now = mod.step(_make_state(), 2024, {"energy_transition_speed": 1.0})
        later = mod.step(_make_state(year=2050), 2050, {"energy_transition_speed": 1.0})
        assert later.ts["transport.ev_share"] > now.ts["transport.ev_share"]

    def test_emissions_decrease(self):
        mod = TransportMobilityModule()
        now = mod.step(_make_state(), 2024, {"energy_transition_speed": 1.0})
        later = mod.step(_make_state(year=2060), 2060, {"energy_transition_speed": 1.0})
        assert later.ts["transport.emissions_mt_co2"] < now.ts["transport.emissions_mt_co2"]


# ===================================================================
# AgriFoodModule
# ===================================================================


class TestAgriFoodModule:
    def test_creation(self):
        mod = AgriFoodModule()
        assert mod.name == "agri_food"

    def test_step_returns_state(self):
        mod = AgriFoodModule()
        result = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        assert isinstance(result, State)

    def test_all_outputs_set(self):
        mod = AgriFoodModule()
        state = mod.step(_make_state(), 2040, DEFAULT_SCENARIO)
        for key in mod.outputs:
            assert key in state.ts, f"Missing output: {key}"

    def test_livestock_reduces_with_policy(self):
        mod = AgriFoodModule()
        no_policy = mod.step(_make_state(year=2050), 2050, {"livestock_reduction_rate": 0.0})
        policy = mod.step(_make_state(year=2050), 2050, {"livestock_reduction_rate": 0.05})
        assert policy.ts["agri.livestock_units_k"] < no_policy.ts["agri.livestock_units_k"]

    def test_crop_yield_responds_to_drought(self):
        mod = AgriFoodModule()
        normal = mod.step(_make_state(), 2030, DEFAULT_SCENARIO)
        drought = mod.step(
            _make_state(**{"climate.drought_index": -2.0, "climate.precip_summer": 150}),
            2030,
            DEFAULT_SCENARIO,
        )
        assert drought.ts["agri.crop_yield_index"] < normal.ts["agri.crop_yield_index"]


# ===================================================================
# IndustryEconomyModule
# ===================================================================


class TestIndustryEconomyModule:
    def test_creation(self):
        mod = IndustryEconomyModule()
        assert mod.name == "industry_economy"

    def test_step_returns_state(self):
        mod = IndustryEconomyModule()
        result = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        assert isinstance(result, State)

    def test_all_outputs_set(self):
        mod = IndustryEconomyModule()
        state = mod.step(_make_state(), 2040, DEFAULT_SCENARIO)
        for key in mod.outputs:
            assert key in state.ts, f"Missing output: {key}"

    def test_emissions_decrease_with_carbon_price(self):
        mod = IndustryEconomyModule()
        low = mod.step(_make_state(year=2050), 2050, {"carbon_price_eur": 40, "energy_transition_speed": 1.0})
        high = mod.step(_make_state(year=2050), 2050, {"carbon_price_eur": 200, "energy_transition_speed": 1.0})
        assert high.ts["industry.emissions_mt_co2"] < low.ts["industry.emissions_mt_co2"]

    def test_circular_rate_improves(self):
        mod = IndustryEconomyModule()
        now = mod.step(_make_state(), 2024, {"circular_economy_ambition": 1.0})
        later = mod.step(_make_state(year=2050), 2050, {"circular_economy_ambition": 1.0})
        assert later.ts["industry.circular_rate"] > now.ts["industry.circular_rate"]

    def test_climate_damage_increases_with_warming(self):
        mod = IndustryEconomyModule()
        cool = mod.step(_make_state(), 2024, DEFAULT_SCENARIO)
        warm = mod.step(_make_state(**{"climate.delta_t": 3.0, "climate.heatwave_days": 25}), 2050, DEFAULT_SCENARIO)
        assert warm.ts["industry.climate_damage_gdp_pct"] > cool.ts["industry.climate_damage_gdp_pct"]


# ===================================================================
# Module Registry (extended)
# ===================================================================


class TestExtendedRegistry:
    """Verify all 10 modules are registered."""

    def test_all_ten_modules_registered(self):
        from nlwm.modules import MODULE_REGISTRY

        expected = [
            "climate_atmosphere",
            "climate_atmosphere_grid",
            "water_delta",
            "energy",
            "land_ecosystems",
            "built_environment",
            "transport_mobility",
            "agri_food",
            "health_social",
            "industry_economy",
            "governance_finance",
        ]
        for name in expected:
            assert name in MODULE_REGISTRY, f"Missing from registry: {name}"

    def test_default_order_has_all_modules(self):
        from nlwm.modules import get_default_module_order

        order = get_default_module_order()
        assert len(order) == 10
        assert order[0] == "climate_atmosphere"
        assert order[-1] == "governance_finance"

    def test_get_module_for_new_modules(self):
        from nlwm.modules import get_module

        for name in ["land_ecosystems", "built_environment", "transport_mobility", "agri_food", "industry_economy"]:
            mod = get_module(name)
            assert mod.name == name
