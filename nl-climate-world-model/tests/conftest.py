"""
Pytest configuration and fixtures for NLWM tests.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
import yaml


# ---------------------------------------------------------------------------
# Path fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def project_root() -> Path:
    """Return the project root directory."""
    return Path(__file__).parent.parent


@pytest.fixture
def configs_dir(project_root: Path) -> Path:
    """Return the configs directory."""
    return project_root / "configs"


@pytest.fixture
def data_dir(project_root: Path) -> Path:
    """Return the data directory."""
    return project_root / "data"


# ---------------------------------------------------------------------------
# Config fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def base_config_dict() -> dict[str, Any]:
    """Return a minimal base configuration dictionary."""
    return {
        "name": "test_model",
        "version": "0.1.0",
        "description": "Test configuration",
        "temporal": {
            "start_year": 2024,
            "end_year": 2030,
            "timestep": "1Y",
        },
        "spatial": {
            "crs": "EPSG:28992",
            "bounds": [10000, 300000, 280000, 625000],
            "resolution": 1000.0,
        },
        "modules": {
            "climate_atmosphere": {"enabled": True},
            "water_delta": {"enabled": True},
            "health_social": {"enabled": True},
            "governance_finance": {"enabled": True},
            "energy": {"enabled": True},
        },
    }


@pytest.fixture
def scenario_config_dict() -> dict[str, Any]:
    """Return a minimal scenario configuration dictionary."""
    return {
        "name": "test_scenario",
        "description": "Test scenario",
        "base_config": "base.yaml",
        "climate": {
            "knmi_scenario": "GH",
            "horizon": 2050,
        },
        "policy": {
            "adaptation_level": "medium",
            "mitigation_effort": 0.5,
        },
    }


@pytest.fixture
def baseline_scenario() -> dict[str, Any]:
    """Return a baseline scenario configuration."""
    return {
        "name": "baseline",
        "description": "Historical baseline",
        "climate": {
            "knmi_scenario": "GL",
            "horizon": 2050,
        },
        "policy": {
            "adaptation_level": "current",
            "mitigation_effort": 0.0,
        },
    }


@pytest.fixture
def gh_2050_scenario() -> dict[str, Any]:
    """Return a GH 2050 scenario configuration."""
    return {
        "name": "knmi23_gh_2050",
        "description": "KNMI'23 GH scenario at 2050",
        "climate": {
            "knmi_scenario": "GH",
            "horizon": 2050,
        },
        "policy": {
            "adaptation_level": "enhanced",
            "mitigation_effort": 0.6,
        },
    }


# ---------------------------------------------------------------------------
# State fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def initial_state_dict() -> dict[str, float]:
    """Return initial state values."""
    return {
        # Climate
        "temperature_delta": 0.0,
        "precipitation_delta": 0.0,
        "sea_level_rise": 0.0,
        
        # Water
        "groundwater_level": 0.0,
        "flood_risk_index": 0.5,
        "drought_risk_index": 0.3,
        
        # Health
        "heat_mortality_rate": 1.0,
        "air_quality_index": 50.0,
        "vector_disease_risk": 0.01,
        
        # Economy
        "adaptation_investment": 0.0,
        "damage_costs": 0.0,
        "gdp_impact": 0.0,
        
        # Energy
        "heating_demand_change": 0.0,
        "cooling_demand_change": 0.0,
        "renewable_share": 0.15,
        "emissions_mt": 150.0,
    }


@pytest.fixture
def sample_state():
    """Create a sample State object."""
    from nlwm.core import State
    
    return State(
        year=2024,
        temperature_delta=0.0,
        precipitation_delta=0.0,
        sea_level_rise=0.0,
        groundwater_level=0.0,
        flood_risk_index=0.5,
        drought_risk_index=0.3,
    )


@pytest.fixture
def future_state():
    """Create a future State object with climate change impacts."""
    from nlwm.core import State
    
    return State(
        year=2050,
        temperature_delta=2.0,
        precipitation_delta=0.05,
        sea_level_rise=0.25,
        groundwater_level=-0.3,
        flood_risk_index=0.7,
        drought_risk_index=0.5,
    )


# ---------------------------------------------------------------------------
# Module fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def climate_module():
    """Create a ClimateAtmosphereModule instance."""
    from nlwm.modules import ClimateAtmosphereModule
    return ClimateAtmosphereModule()


@pytest.fixture
def water_module():
    """Create a WaterDeltaModule instance."""
    from nlwm.modules import WaterDeltaModule
    return WaterDeltaModule()


@pytest.fixture
def health_module():
    """Create a HealthSocialModule instance."""
    from nlwm.modules import HealthSocialModule
    return HealthSocialModule()


@pytest.fixture
def governance_module():
    """Create a GovernanceFinanceModule instance."""
    from nlwm.modules import GovernanceFinanceModule
    return GovernanceFinanceModule()


@pytest.fixture
def energy_module():
    """Create an EnergyModule instance."""
    from nlwm.modules import EnergyModule
    return EnergyModule()


@pytest.fixture
def land_module():
    """Create a LandEcosystemsModule instance."""
    from nlwm.modules import LandEcosystemsModule
    return LandEcosystemsModule()


@pytest.fixture
def built_module():
    """Create a BuiltEnvironmentModule instance."""
    from nlwm.modules import BuiltEnvironmentModule
    return BuiltEnvironmentModule()


@pytest.fixture
def transport_module():
    """Create a TransportMobilityModule instance."""
    from nlwm.modules import TransportMobilityModule
    return TransportMobilityModule()


@pytest.fixture
def agri_module():
    """Create an AgriFoodModule instance."""
    from nlwm.modules import AgriFoodModule
    return AgriFoodModule()


@pytest.fixture
def industry_module():
    """Create an IndustryEconomyModule instance."""
    from nlwm.modules import IndustryEconomyModule
    return IndustryEconomyModule()


@pytest.fixture
def all_modules(
    climate_module,
    water_module,
    health_module,
    governance_module,
    energy_module,
    land_module,
    built_module,
    transport_module,
    agri_module,
    industry_module,
):
    """Return a list of all module instances."""
    return [
        climate_module,
        water_module,
        health_module,
        governance_module,
        energy_module,
        land_module,
        built_module,
        transport_module,
        agri_module,
        industry_module,
    ]


# ---------------------------------------------------------------------------
# Data fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_timeseries() -> pd.DataFrame:
    """Create sample timeseries data."""
    years = range(2024, 2051)
    return pd.DataFrame({
        "year": years,
        "temperature_delta": np.linspace(0, 2.0, len(years)),
        "sea_level_rise": np.linspace(0, 0.25, len(years)),
        "flood_risk_index": np.linspace(0.5, 0.7, len(years)),
        "heat_mortality_rate": np.linspace(1.0, 1.3, len(years)),
        "gdp_impact": np.linspace(0, -0.01, len(years)),
    })


@pytest.fixture
def sample_spatial_data() -> dict[str, Any]:
    """Create sample spatial data."""
    return {
        "municipalities": ["Amsterdam", "Rotterdam", "Den Haag", "Utrecht"],
        "population": [900000, 660000, 550000, 360000],
        "area_km2": [219, 325, 98, 99],
        "flood_risk": [0.6, 0.7, 0.5, 0.4],
    }


# ---------------------------------------------------------------------------
# Runner fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def model_runner():
    """Create a ModelRunner instance with default modules."""
    from nlwm.orchestration import ModelRunner
    return ModelRunner()


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def assert_state_valid(state) -> None:
    """Assert that a state object is valid."""
    from nlwm.core import State
    
    assert isinstance(state, State)
    assert hasattr(state, "year")
    assert isinstance(state.year, int)
    assert state.year >= 1900
    assert state.year <= 2200


def assert_timeseries_valid(df: pd.DataFrame, min_years: int = 1) -> None:
    """Assert that a timeseries DataFrame is valid."""
    assert isinstance(df, pd.DataFrame)
    assert len(df) >= min_years
    assert "year" in df.columns
    assert df["year"].is_monotonic_increasing
