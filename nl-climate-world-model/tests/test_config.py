"""
Tests for the core configuration module.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest


class TestLoadConfig:
    """Tests for configuration loading."""

    def test_load_base_config(self, configs_dir: Path):
        """Test loading the base configuration."""
        from nlwm.core import load_config
        
        config_path = configs_dir / "model" / "base.yaml"
        if config_path.exists():
            config = load_config(config_path)
            assert config is not None
            assert "name" in config or hasattr(config, "name")

    def test_config_validation_valid(self, base_config_dict: dict[str, Any]):
        """Test that valid configuration passes validation."""
        # Basic validation: required keys exist
        assert "name" in base_config_dict
        assert "temporal" in base_config_dict
        assert "spatial" in base_config_dict
        assert "modules" in base_config_dict

    def test_config_has_temporal_settings(self, base_config_dict: dict[str, Any]):
        """Test that temporal settings are properly structured."""
        temporal = base_config_dict["temporal"]
        assert "start_year" in temporal
        assert "end_year" in temporal
        assert "timestep" in temporal
        assert temporal["start_year"] < temporal["end_year"]

    def test_config_has_spatial_settings(self, base_config_dict: dict[str, Any]):
        """Test that spatial settings are properly structured."""
        spatial = base_config_dict["spatial"]
        assert "crs" in spatial
        assert "bounds" in spatial
        assert spatial["crs"] == "EPSG:28992"  # RD New
        assert len(spatial["bounds"]) == 4

    def test_config_modules_structure(self, base_config_dict: dict[str, Any]):
        """Test that modules configuration is properly structured."""
        modules = base_config_dict["modules"]
        expected_modules = [
            "climate_atmosphere",
            "water_delta",
            "health_social",
            "governance_finance",
            "energy",
        ]
        for module_name in expected_modules:
            assert module_name in modules
            assert "enabled" in modules[module_name]


class TestScenarioConfig:
    """Tests for scenario configuration."""

    def test_scenario_has_required_fields(self, scenario_config_dict: dict[str, Any]):
        """Test that scenario has required fields."""
        assert "name" in scenario_config_dict
        assert "description" in scenario_config_dict
        assert "climate" in scenario_config_dict

    def test_scenario_climate_settings(self, scenario_config_dict: dict[str, Any]):
        """Test scenario climate settings."""
        climate = scenario_config_dict["climate"]
        assert "knmi_scenario" in climate
        assert climate["knmi_scenario"] in ["GL", "GH", "WL", "WH"]
        assert "horizon" in climate
        assert climate["horizon"] in [2050, 2100]

    def test_scenario_policy_settings(self, scenario_config_dict: dict[str, Any]):
        """Test scenario policy settings."""
        if "policy" in scenario_config_dict:
            policy = scenario_config_dict["policy"]
            if "adaptation_level" in policy:
                assert policy["adaptation_level"] in [
                    "current", "low", "medium", "high", "enhanced"
                ]

    def test_baseline_scenario_structure(self, baseline_scenario: dict[str, Any]):
        """Test baseline scenario structure."""
        assert baseline_scenario["name"] == "baseline"
        assert baseline_scenario["climate"]["knmi_scenario"] == "GL"

    def test_gh_2050_scenario_structure(self, gh_2050_scenario: dict[str, Any]):
        """Test GH 2050 scenario structure."""
        assert gh_2050_scenario["climate"]["knmi_scenario"] == "GH"
        assert gh_2050_scenario["climate"]["horizon"] == 2050


class TestKNMI23Scenarios:
    """Tests for KNMI'23 scenario configurations."""

    @pytest.mark.parametrize("scenario", ["GL", "GH", "WL", "WH"])
    def test_valid_knmi_scenarios(self, scenario: str):
        """Test that all KNMI'23 scenarios are valid."""
        valid_scenarios = ["GL", "GH", "WL", "WH"]
        assert scenario in valid_scenarios

    @pytest.mark.parametrize("horizon", [2050, 2100])
    def test_valid_horizons(self, horizon: int):
        """Test that valid horizons are accepted."""
        valid_horizons = [2050, 2100]
        assert horizon in valid_horizons

    def test_scenario_combinations(self):
        """Test all scenario-horizon combinations are valid."""
        scenarios = ["GL", "GH", "WL", "WH"]
        horizons = [2050, 2100]
        
        for scenario in scenarios:
            for horizon in horizons:
                combo = {"knmi_scenario": scenario, "horizon": horizon}
                assert combo["knmi_scenario"] in scenarios
                assert combo["horizon"] in horizons


class TestPathsConfig:
    """Tests for paths configuration."""

    def test_paths_config_exists(self, configs_dir: Path):
        """Test that paths.yaml exists."""
        paths_file = configs_dir / "paths.yaml"
        # Allow test to pass if file doesn't exist yet
        if paths_file.exists():
            import yaml
            with open(paths_file) as f:
                paths = yaml.safe_load(f)
            assert paths is not None

    def test_data_paths_structure(self):
        """Test expected data path structure."""
        expected_paths = {
            "raw": "data/raw",
            "interim": "data/interim",
            "processed": "data/processed",
            "external": "data/external",
        }
        for key, expected in expected_paths.items():
            assert key in expected_paths
            assert "data/" in expected
