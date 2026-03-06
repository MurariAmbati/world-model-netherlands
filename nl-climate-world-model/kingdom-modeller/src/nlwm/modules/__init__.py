"""
NLWM Modules Package

All major system modules for the Netherlands Climate World Model.
"""

from typing import List

from .climate_atmosphere import ClimateAtmosphereModule
from .water_delta import WaterDeltaModule
from .land_ecosystems import LandEcosystemsModule
from .energy_system import EnergySystemModule
from .transport_mobility import TransportMobilityModule
from .built_environment import BuiltEnvironmentModule
from .agri_food import AgriFoodModule
from .industrial_economic import IndustrialEconomicModule
from .health_social import HealthSocialModule
from .governance_finance import GovernanceFinanceModule

__all__ = [
    "ClimateAtmosphereModule",
    "WaterDeltaModule",
    "LandEcosystemsModule",
    "EnergySystemModule",
    "TransportMobilityModule",
    "BuiltEnvironmentModule",
    "AgriFoodModule",
    "IndustrialEconomicModule",
    "HealthSocialModule",
    "GovernanceFinanceModule",
    "get_all_modules",
]


def get_all_modules() -> List:
    """
    Get instances of all modules in dependency order.
    
    Returns:
        List of module instances ready for simulation
    """
    return [
        ClimateAtmosphereModule(),
        WaterDeltaModule(),
        LandEcosystemsModule(),
        EnergySystemModule(),
        BuiltEnvironmentModule(),
        TransportMobilityModule(),
        AgriFoodModule(),
        IndustrialEconomicModule(),
        HealthSocialModule(),
        GovernanceFinanceModule(),
    ]

