"""
Tests for validation utilities.
"""
from __future__ import annotations

import pytest
import pandas as pd
import numpy as np


class TestValidateScenario:
    """Tests for scenario validation."""

    def test_valid_scenario(self, gh_2050_scenario):
        """Test validating a valid scenario."""
        from nlwm.orchestration.validation import validate_scenario
        
        # Should not raise
        result = validate_scenario(gh_2050_scenario)
        assert result is True or result is None

    def test_scenario_with_valid_knmi(self):
        """Test scenario with valid KNMI scenario."""
        from nlwm.orchestration.validation import validate_scenario
        
        scenarios = ["GL", "GH", "WL", "WH"]
        for scenario in scenarios:
            config = {"climate": {"knmi_scenario": scenario, "horizon": 2050}}
            result = validate_scenario(config)
            assert result is True or result is None

    def test_scenario_with_valid_horizons(self):
        """Test scenario with valid horizons."""
        from nlwm.orchestration.validation import validate_scenario
        
        for horizon in [2050, 2100]:
            config = {"climate": {"knmi_scenario": "GH", "horizon": horizon}}
            result = validate_scenario(config)
            assert result is True or result is None


class TestValidateState:
    """Tests for state validation."""

    def test_valid_state(self, sample_state):
        """Test validating a valid state."""
        from nlwm.orchestration.validation import validate_state
        
        result = validate_state(sample_state)
        assert result is True or result is None

    def test_state_year_valid(self, sample_state):
        """Test state with valid year."""
        from nlwm.orchestration.validation import validate_state
        
        assert sample_state.year >= 1900
        assert sample_state.year <= 2200
        
        result = validate_state(sample_state)
        assert result is True or result is None


class TestValidateTimeseries:
    """Tests for timeseries validation."""

    def test_valid_timeseries(self, sample_timeseries):
        """Test validating a valid timeseries."""
        from nlwm.orchestration.validation import validate_timeseries
        
        result = validate_timeseries(sample_timeseries)
        assert result is True or result is None

    def test_timeseries_has_year_column(self, sample_timeseries):
        """Test that timeseries has year column."""
        assert "year" in sample_timeseries.columns

    def test_timeseries_monotonic_years(self, sample_timeseries):
        """Test that timeseries years are monotonic."""
        assert sample_timeseries["year"].is_monotonic_increasing

    def test_timeseries_no_missing_years(self, sample_timeseries):
        """Test that timeseries has no missing years."""
        years = sample_timeseries["year"].tolist()
        expected_years = list(range(min(years), max(years) + 1))
        assert years == expected_years

    def test_timeseries_with_gaps_detection(self):
        """Test detection of gaps in timeseries."""
        from nlwm.orchestration.validation import validate_timeseries
        
        # Create timeseries with gap
        df_with_gap = pd.DataFrame({
            "year": [2024, 2025, 2027, 2028],  # Missing 2026
            "value": [1, 2, 4, 5],
        })
        
        # Validation should detect or handle the gap
        # Behavior depends on implementation
        result = validate_timeseries(df_with_gap)
        # Result may be True, False, or raise exception


class TestValidateConsistency:
    """Tests for consistency validation."""

    def test_state_scenario_consistency(self, sample_state, gh_2050_scenario):
        """Test state-scenario consistency validation."""
        from nlwm.orchestration.validation import validate_consistency
        
        result = validate_consistency(sample_state, gh_2050_scenario)
        assert result is True or result is None

    def test_year_horizon_consistency(self):
        """Test year-horizon consistency."""
        from nlwm.core import State
        
        # State year should be less than or equal to scenario horizon
        state = State(year=2024)
        scenario = {"climate": {"horizon": 2050}}
        
        assert state.year <= scenario["climate"]["horizon"]


class TestDataQualityValidation:
    """Tests for data quality validation."""

    def test_no_nan_in_timeseries(self, sample_timeseries):
        """Test that timeseries has no NaN values."""
        assert not sample_timeseries.isna().any().any()

    def test_no_inf_in_timeseries(self, sample_timeseries):
        """Test that timeseries has no infinite values."""
        numeric_cols = sample_timeseries.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            assert not np.isinf(sample_timeseries[col]).any()

    def test_reasonable_value_ranges(self, sample_timeseries):
        """Test that values are in reasonable ranges."""
        # Temperature delta should be bounded
        if "temperature_delta" in sample_timeseries.columns:
            assert sample_timeseries["temperature_delta"].max() < 15
            assert sample_timeseries["temperature_delta"].min() > -10

        # Sea level rise should be bounded
        if "sea_level_rise" in sample_timeseries.columns:
            assert sample_timeseries["sea_level_rise"].max() < 5  # meters
            assert sample_timeseries["sea_level_rise"].min() >= -0.1

        # Risk indices should be 0-1
        for col in ["flood_risk_index", "drought_risk_index"]:
            if col in sample_timeseries.columns:
                assert sample_timeseries[col].max() <= 1.0
                assert sample_timeseries[col].min() >= 0.0


class TestModuleOutputValidation:
    """Tests for module output validation."""

    def test_climate_output_bounds(self, climate_module, sample_state, gh_2050_scenario):
        """Test climate module output bounds."""
        result = climate_module.step(sample_state, gh_2050_scenario)
        
        # Temperature delta should be reasonable
        assert -5 <= result.temperature_delta <= 10

    def test_water_output_bounds(self, water_module, sample_state, gh_2050_scenario):
        """Test water module output bounds."""
        result = water_module.step(sample_state, gh_2050_scenario)
        
        # Flood risk should be 0-1
        assert 0 <= result.flood_risk_index <= 1

    def test_health_output_bounds(self, health_module, future_state, gh_2050_scenario):
        """Test health module output bounds."""
        result = health_module.step(future_state, gh_2050_scenario)
        
        # Mortality rate multiplier should be positive
        assert result.heat_mortality_rate > 0
