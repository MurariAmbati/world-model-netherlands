"""
Netherlands World Model (NLWM)

An integrated climate impact assessment model for the Netherlands,
connecting climate → water → land use → energy → transport → health → governance.

Quick Start
-----------
>>> from nlwm import quick_run
>>> result = quick_run(scenario="GH", horizon=2050, end_year=2050)
>>> print(result.timeseries.tail())

Full Simulation
---------------
>>> from nlwm.orchestration import ModelRunner
>>> from nlwm.modules import ClimateAtmosphereModule, WaterDeltaModule, HealthSocialModule
>>> 
>>> runner = ModelRunner()
>>> result = runner.run(
...     scenario={"knmi_scenario": "WH", "horizon": 2100},
...     start_year=2024,
...     end_year=2100,
... )

Visualization
-------------
>>> from nlwm.visualization import plot_climate_dashboard
>>> fig = plot_climate_dashboard(result.timeseries, scenario_name="WH_2100")
"""

__version__ = "0.1.0"
__author__ = "NLWM Team"

# Core imports
from nlwm.core.config import load_config
from nlwm.core.state import State
from nlwm.modules.base import BaseModule, IndexModule

# Orchestration imports
from nlwm.orchestration import quick_run, ModelRunner, SimulationResult

# Module imports
from nlwm.modules import (
    ClimateAtmosphereModule,
    WaterDeltaModule,
    EnergyModule,
    LandEcosystemsModule,
    BuiltEnvironmentModule,
    TransportMobilityModule,
    AgriFoodModule,
    HealthSocialModule,
    IndustryEconomyModule,
    GovernanceFinanceModule,
)

__all__ = [
    # Version
    "__version__",
    # Core
    "load_config",
    "State",
    "BaseModule",
    "IndexModule",
    # Orchestration
    "quick_run",
    "ModelRunner",
    "SimulationResult",
    # Modules
    "ClimateAtmosphereModule",
    "WaterDeltaModule",
    "EnergyModule",
    "LandEcosystemsModule",
    "BuiltEnvironmentModule",
    "TransportMobilityModule",
    "AgriFoodModule",
    "HealthSocialModule",
    "IndustryEconomyModule",
    "GovernanceFinanceModule",
]
