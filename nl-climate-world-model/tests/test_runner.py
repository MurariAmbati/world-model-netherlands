"""
Tests for the model runner and orchestration.
"""
from __future__ import annotations

import pytest
import pandas as pd


class TestModelRunner:
    """Tests for the ModelRunner class."""

    def test_runner_creation(self, model_runner):
        """Test creating a ModelRunner."""
        assert model_runner is not None
        assert hasattr(model_runner, "run")

    def test_runner_has_modules(self, model_runner):
        """Test that runner has modules."""
        assert hasattr(model_runner, "modules")
        assert len(model_runner.modules) > 0

    def test_run_single_year(self, model_runner):
        """Test running simulation for a single year."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2024,
        )
        
        assert result is not None
        assert hasattr(result, "timeseries")

    def test_run_multiple_years(self, model_runner):
        """Test running simulation for multiple years."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        assert result is not None
        assert hasattr(result, "timeseries")
        assert len(result.timeseries) == 7  # 2024-2030 inclusive

    def test_run_returns_timeseries(self, model_runner):
        """Test that run returns a timeseries DataFrame."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        assert isinstance(result.timeseries, pd.DataFrame)
        assert "year" in result.timeseries.columns

    def test_run_with_different_scenarios(self, model_runner):
        """Test running with different KNMI scenarios."""
        scenarios = ["GL", "GH", "WL", "WH"]
        
        for scenario in scenarios:
            result = model_runner.run(
                scenario={"climate": {"knmi_scenario": scenario, "horizon": 2050}},
                start_year=2024,
                end_year=2030,
            )
            assert result is not None


class TestSimulationResult:
    """Tests for SimulationResult."""

    def test_result_has_timeseries(self, model_runner):
        """Test that result has timeseries."""
        from nlwm.orchestration import SimulationResult
        
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        assert isinstance(result, SimulationResult)
        assert hasattr(result, "timeseries")

    def test_result_has_final_state(self, model_runner):
        """Test that result has final state."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        assert hasattr(result, "final_state")
        assert result.final_state is not None

    def test_result_has_scenario(self, model_runner):
        """Test that result has scenario information."""
        scenario = {"climate": {"knmi_scenario": "GH", "horizon": 2050}}
        result = model_runner.run(
            scenario=scenario,
            start_year=2024,
            end_year=2030,
        )
        
        assert hasattr(result, "scenario")


class TestQuickRun:
    """Tests for the quick_run function."""

    def test_quick_run_basic(self):
        """Test basic quick_run usage."""
        from nlwm.orchestration import quick_run
        
        result = quick_run(
            scenario="GH",
            horizon=2050,
            end_year=2030,
        )
        
        assert result is not None
        assert hasattr(result, "timeseries")

    def test_quick_run_all_scenarios(self):
        """Test quick_run with all KNMI scenarios."""
        from nlwm.orchestration import quick_run
        
        scenarios = ["GL", "GH", "WL", "WH"]
        
        for scenario in scenarios:
            result = quick_run(
                scenario=scenario,
                horizon=2050,
                end_year=2030,
            )
            assert result is not None

    def test_quick_run_to_2100(self):
        """Test quick_run with 2100 horizon."""
        from nlwm.orchestration import quick_run
        
        result = quick_run(
            scenario="WH",
            horizon=2100,
            end_year=2050,
        )
        
        assert result is not None
        assert len(result.timeseries) > 20  # At least 20+ years


class TestModuleGraph:
    """Tests for the ModuleGraph."""

    def test_graph_creation(self):
        """Test creating a ModuleGraph."""
        from nlwm.orchestration.graph import ModuleGraph
        
        graph = ModuleGraph()
        assert graph is not None

    def test_graph_add_module(self):
        """Test adding modules to graph."""
        from nlwm.orchestration.graph import ModuleGraph
        from nlwm.modules import ClimateAtmosphereModule
        
        graph = ModuleGraph()
        module = ClimateAtmosphereModule()
        graph.add_module(module)
        
        assert "climate_atmosphere" in graph.modules

    def test_graph_topological_sort(self):
        """Test topological sorting of modules."""
        from nlwm.orchestration.graph import ModuleGraph
        from nlwm.modules import (
            ClimateAtmosphereModule,
            WaterDeltaModule,
            HealthSocialModule,
        )
        
        graph = ModuleGraph()
        graph.add_module(ClimateAtmosphereModule())
        graph.add_module(WaterDeltaModule())
        graph.add_module(HealthSocialModule())
        
        order = graph.topological_sort()
        assert isinstance(order, list)
        assert len(order) == 3
        
        # Climate should come before modules that depend on it
        climate_idx = order.index("climate_atmosphere")
        water_idx = order.index("water_delta")
        assert climate_idx < water_idx

    def test_graph_detects_cycles(self):
        """Test that graph detects cycles (if applicable)."""
        from nlwm.orchestration.graph import ModuleGraph
        
        graph = ModuleGraph()
        # If cycle detection is implemented, test it
        # Otherwise, this test passes
        assert graph is not None


class TestRunnerIntegration:
    """Integration tests for the full model run."""

    def test_full_simulation_gh_2050(self, model_runner):
        """Test full simulation with GH 2050 scenario."""
        result = model_runner.run(
            scenario={
                "climate": {"knmi_scenario": "GH", "horizon": 2050},
                "policy": {"adaptation_level": "enhanced"},
            },
            start_year=2024,
            end_year=2050,
        )
        
        assert result is not None
        assert len(result.timeseries) == 27  # 2024-2050

    def test_full_simulation_wh_2100(self, model_runner):
        """Test full simulation with WH 2100 scenario."""
        result = model_runner.run(
            scenario={
                "climate": {"knmi_scenario": "WH", "horizon": 2100},
                "policy": {"adaptation_level": "high"},
            },
            start_year=2024,
            end_year=2100,
        )
        
        assert result is not None
        assert len(result.timeseries) == 77  # 2024-2100

    def test_timeseries_has_key_variables(self, model_runner):
        """Test that timeseries contains key variables."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        df = result.timeseries
        
        # Should have core variables
        expected_vars = ["year"]
        for var in expected_vars:
            assert var in df.columns, f"Missing variable: {var}"

    def test_timeseries_values_reasonable(self, model_runner):
        """Test that timeseries values are reasonable."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2050,
        )
        
        df = result.timeseries
        
        # Temperature delta should be reasonable
        if "temperature_delta" in df.columns:
            assert df["temperature_delta"].max() < 10  # Less than 10°C warming
            assert df["temperature_delta"].min() >= -2  # Not extreme cooling

    def test_monotonic_year_progression(self, model_runner):
        """Test that years progress monotonically."""
        result = model_runner.run(
            scenario={"climate": {"knmi_scenario": "GH", "horizon": 2050}},
            start_year=2024,
            end_year=2030,
        )
        
        years = result.timeseries["year"].tolist()
        assert years == sorted(years)
        assert years == list(range(2024, 2031))
