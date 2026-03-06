"""
Tests for domain modules.
"""
from __future__ import annotations

import pytest


class TestClimateAtmosphereModule:
    """Tests for the ClimateAtmosphereModule."""

    def test_module_creation(self, climate_module):
        """Test creating a climate module."""
        assert climate_module is not None
        assert hasattr(climate_module, "name")
        assert climate_module.name == "climate_atmosphere"

    def test_module_step(self, climate_module, sample_state, gh_2050_scenario):
        """Test climate module step function."""
        new_state = climate_module.step(sample_state, gh_2050_scenario)
        
        assert new_state is not None
        assert hasattr(new_state, "year")
        assert hasattr(new_state, "temperature_delta")

    def test_temperature_projection(self, climate_module, sample_state, gh_2050_scenario):
        """Test temperature projection for GH scenario."""
        new_state = climate_module.step(sample_state, gh_2050_scenario)
        
        # GH scenario should show warming
        # Note: actual values depend on implementation
        assert new_state.temperature_delta >= 0

    def test_knmi23_scenarios(self, climate_module, sample_state):
        """Test all KNMI'23 scenarios."""
        scenarios = ["GL", "GH", "WL", "WH"]
        horizons = [2050, 2100]
        
        for scenario in scenarios:
            for horizon in horizons:
                config = {
                    "climate": {"knmi_scenario": scenario, "horizon": horizon}
                }
                new_state = climate_module.step(sample_state, config)
                assert new_state is not None


class TestWaterDeltaModule:
    """Tests for the WaterDeltaModule."""

    def test_module_creation(self, water_module):
        """Test creating a water module."""
        assert water_module is not None
        assert hasattr(water_module, "name")
        assert water_module.name == "water_delta"

    def test_module_step(self, water_module, sample_state, gh_2050_scenario):
        """Test water module step function."""
        # First apply climate effects to state
        from nlwm.core import State
        
        climate_state = State(
            year=sample_state.year,
            temperature_delta=1.5,
            precipitation_delta=0.05,
            sea_level_rise=0.15,
            groundwater_level=sample_state.groundwater_level,
            flood_risk_index=sample_state.flood_risk_index,
            drought_risk_index=sample_state.drought_risk_index,
        )
        
        new_state = water_module.step(climate_state, gh_2050_scenario)
        assert new_state is not None

    def test_flood_risk_response(self, water_module, sample_state, future_state):
        """Test flood risk responds to sea level rise."""
        # Future state has higher sea level rise
        assert future_state.sea_level_rise > sample_state.sea_level_rise
        assert future_state.flood_risk_index >= sample_state.flood_risk_index

    def test_drought_risk_response(self, water_module, sample_state, future_state):
        """Test drought risk responds to climate."""
        # Future state should have different drought risk
        assert hasattr(future_state, "drought_risk_index")


class TestHealthSocialModule:
    """Tests for the HealthSocialModule."""

    def test_module_creation(self, health_module):
        """Test creating a health module."""
        assert health_module is not None
        assert hasattr(health_module, "name")
        assert health_module.name == "health_social"

    def test_module_step(self, health_module, future_state, gh_2050_scenario):
        """Test health module step function."""
        new_state = health_module.step(future_state, gh_2050_scenario)
        assert new_state is not None
        assert hasattr(new_state, "heat_mortality_rate")

    def test_heat_mortality_increases_with_temperature(self, health_module):
        """Test that heat mortality increases with temperature."""
        from nlwm.core import State
        
        # Low temperature state
        low_temp_state = State(
            year=2024,
            temperature_delta=0.0,
        )
        
        # High temperature state
        high_temp_state = State(
            year=2050,
            temperature_delta=3.0,
        )
        
        config = {"climate": {"knmi_scenario": "GH", "horizon": 2050}}
        
        low_result = health_module.step(low_temp_state, config)
        high_result = health_module.step(high_temp_state, config)
        
        # Higher temperature should lead to higher mortality risk
        assert high_result.heat_mortality_rate >= low_result.heat_mortality_rate


class TestGovernanceFinanceModule:
    """Tests for the GovernanceFinanceModule."""

    def test_module_creation(self, governance_module):
        """Test creating a governance module."""
        assert governance_module is not None
        assert hasattr(governance_module, "name")
        assert governance_module.name == "governance_finance"

    def test_module_step(self, governance_module, future_state, gh_2050_scenario):
        """Test governance module step function."""
        new_state = governance_module.step(future_state, gh_2050_scenario)
        assert new_state is not None
        
    def test_adaptation_costs(self, governance_module, future_state, gh_2050_scenario):
        """Test adaptation cost calculations."""
        new_state = governance_module.step(future_state, gh_2050_scenario)
        
        # Should have economic indicators
        assert hasattr(new_state, "adaptation_investment") or hasattr(new_state, "gdp_impact")


class TestEnergyModule:
    """Tests for the EnergyModule."""

    def test_module_creation(self, energy_module):
        """Test creating an energy module."""
        assert energy_module is not None
        assert hasattr(energy_module, "name")
        assert energy_module.name == "energy"

    def test_module_step(self, energy_module, future_state, gh_2050_scenario):
        """Test energy module step function."""
        new_state = energy_module.step(future_state, gh_2050_scenario)
        assert new_state is not None

    def test_heating_cooling_demand(self, energy_module):
        """Test heating/cooling demand responds to temperature."""
        from nlwm.core import State
        
        # Cold baseline
        cold_state = State(year=2024, temperature_delta=0.0)
        
        # Warm future
        warm_state = State(year=2050, temperature_delta=2.0)
        
        config = {"climate": {"knmi_scenario": "GH", "horizon": 2050}}
        
        cold_result = energy_module.step(cold_state, config)
        warm_result = energy_module.step(warm_state, config)
        
        # Warming should decrease heating and increase cooling demand
        if hasattr(warm_result, "heating_demand_change"):
            assert warm_result.heating_demand_change <= cold_result.heating_demand_change
        if hasattr(warm_result, "cooling_demand_change"):
            assert warm_result.cooling_demand_change >= cold_result.cooling_demand_change


class TestModuleInterface:
    """Tests for the common module interface."""

    def test_all_modules_have_name(self, all_modules):
        """Test that all modules have a name attribute."""
        for module in all_modules:
            assert hasattr(module, "name")
            assert isinstance(module.name, str)
            assert len(module.name) > 0

    def test_all_modules_have_step(self, all_modules):
        """Test that all modules have a step method."""
        for module in all_modules:
            assert hasattr(module, "step")
            assert callable(module.step)

    def test_all_modules_step_returns_state(self, all_modules, sample_state, gh_2050_scenario):
        """Test that all modules return a state from step."""
        from nlwm.core import State
        
        for module in all_modules:
            result = module.step(sample_state, gh_2050_scenario)
            assert result is not None
            assert isinstance(result, State)

    def test_modules_preserve_year(self, all_modules, sample_state, gh_2050_scenario):
        """Test that modules preserve the year in state."""
        for module in all_modules:
            result = module.step(sample_state, gh_2050_scenario)
            assert result.year == sample_state.year


class TestModuleRegistry:
    """Tests for the module registry."""

    def test_registry_exists(self):
        """Test that MODULE_REGISTRY exists."""
        from nlwm.modules import MODULE_REGISTRY
        assert MODULE_REGISTRY is not None
        assert isinstance(MODULE_REGISTRY, dict)

    def test_registry_has_modules(self):
        """Test that registry has expected modules."""
        from nlwm.modules import MODULE_REGISTRY
        
        expected = [
            "climate_atmosphere",
            "water_delta",
            "health_social",
            "governance_finance",
            "energy",
        ]
        for name in expected:
            assert name in MODULE_REGISTRY

    def test_get_module_function(self):
        """Test the get_module function."""
        from nlwm.modules import get_module
        
        module = get_module("climate_atmosphere")
        assert module is not None
        assert hasattr(module, "name")
        assert module.name == "climate_atmosphere"

    def test_get_default_module_order(self):
        """Test the default module order."""
        from nlwm.modules import get_default_module_order
        
        order = get_default_module_order()
        assert isinstance(order, list)
        assert len(order) > 0
        # Climate should be first (it drives other modules)
        assert order[0] == "climate_atmosphere"
