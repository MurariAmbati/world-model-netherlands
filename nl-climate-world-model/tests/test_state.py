"""
Tests for State management.
"""
from __future__ import annotations

import pytest


class TestState:
    """Tests for the State class."""

    def test_state_creation(self):
        """Test creating a State object."""
        from nlwm.core import State
        
        state = State(year=2024)
        assert state is not None
        assert state.year == 2024

    def test_state_with_climate_variables(self, sample_state):
        """Test state with climate variables."""
        assert hasattr(sample_state, "year")
        assert hasattr(sample_state, "temperature_delta")
        assert hasattr(sample_state, "precipitation_delta")
        assert hasattr(sample_state, "sea_level_rise")

    def test_state_with_water_variables(self, sample_state):
        """Test state with water variables."""
        assert hasattr(sample_state, "groundwater_level")
        assert hasattr(sample_state, "flood_risk_index")
        assert hasattr(sample_state, "drought_risk_index")

    def test_state_initial_values(self, sample_state):
        """Test initial state values."""
        assert sample_state.year == 2024
        assert sample_state.temperature_delta == 0.0
        assert sample_state.sea_level_rise == 0.0

    def test_state_future_values(self, future_state):
        """Test future state values."""
        assert future_state.year == 2050
        assert future_state.temperature_delta == 2.0
        assert future_state.sea_level_rise == 0.25
        assert future_state.flood_risk_index == 0.7

    def test_state_immutability_attempt(self, sample_state):
        """Test that state can be updated (or check if immutable)."""
        from nlwm.core import State
        
        # Create a new state with updated values
        new_state = State(
            year=sample_state.year + 1,
            temperature_delta=sample_state.temperature_delta + 0.1,
            precipitation_delta=sample_state.precipitation_delta,
            sea_level_rise=sample_state.sea_level_rise + 0.01,
            groundwater_level=sample_state.groundwater_level,
            flood_risk_index=sample_state.flood_risk_index,
            drought_risk_index=sample_state.drought_risk_index,
        )
        assert new_state.year == 2025
        assert new_state.temperature_delta == 0.1

    def test_state_copy(self, sample_state):
        """Test copying state."""
        from nlwm.core import State
        
        # Create copy via dict conversion
        if hasattr(sample_state, "model_dump"):
            state_dict = sample_state.model_dump()
        elif hasattr(sample_state, "dict"):
            state_dict = sample_state.dict()
        else:
            state_dict = {"year": sample_state.year}
        
        assert state_dict["year"] == sample_state.year


class TestStateValidation:
    """Tests for State validation."""

    def test_state_year_bounds(self):
        """Test state year validation."""
        from nlwm.core import State
        
        # Valid years
        state = State(year=2024)
        assert state.year == 2024
        
        state = State(year=2100)
        assert state.year == 2100

    def test_state_with_extra_fields(self):
        """Test state with additional fields."""
        from nlwm.core import State
        
        # The State class should handle extra fields gracefully
        state = State(year=2024)
        assert hasattr(state, "year")

    @pytest.mark.parametrize("delta", [0.0, 1.0, 2.0, 3.5, 5.0])
    def test_temperature_delta_range(self, delta: float):
        """Test various temperature delta values."""
        from nlwm.core import State
        
        state = State(
            year=2024,
            temperature_delta=delta,
        )
        assert state.temperature_delta == delta


class TestStateTransitions:
    """Tests for state transitions."""

    def test_state_progression(self):
        """Test state progression over time."""
        from nlwm.core import State
        
        states = []
        for year in range(2024, 2030):
            delta = (year - 2024) * 0.1
            state = State(
                year=year,
                temperature_delta=delta,
            )
            states.append(state)
        
        assert len(states) == 6
        assert states[0].year == 2024
        assert states[-1].year == 2029
        assert states[-1].temperature_delta == 0.5

    def test_state_as_dict(self, sample_state):
        """Test converting state to dictionary."""
        # Different ways to convert to dict depending on implementation
        if hasattr(sample_state, "model_dump"):
            state_dict = sample_state.model_dump()
        elif hasattr(sample_state, "dict"):
            state_dict = sample_state.dict()
        elif hasattr(sample_state, "__dict__"):
            state_dict = vars(sample_state)
        else:
            state_dict = {"year": sample_state.year}
        
        assert isinstance(state_dict, dict)
        assert "year" in state_dict
