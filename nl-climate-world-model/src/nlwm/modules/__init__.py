"""Model modules for the Netherlands World Model.

All ten domain modules are registered here and exposed via
:func:`get_module` and :data:`MODULE_REGISTRY`.
"""

from nlwm.modules.base import BaseModule, CompositeModule, IndexModule

# --- existing modules (now sub-packages) --------------------------------
from nlwm.modules.climate_atmosphere import (
    ClimateAtmosphereGridModule,
    ClimateAtmosphereModule,
)
from nlwm.modules.water_delta import WaterDeltaModule
from nlwm.modules.energy import EnergyModule
from nlwm.modules.health_social import HealthSocialModule
from nlwm.modules.governance_finance import GovernanceFinanceModule

# --- new modules ---------------------------------------------------------
from nlwm.modules.land_ecosystems import LandEcosystemsModule
from nlwm.modules.built_environment import BuiltEnvironmentModule
from nlwm.modules.transport_mobility import TransportMobilityModule
from nlwm.modules.agri_food import AgriFoodModule
from nlwm.modules.industry_economy import IndustryEconomyModule

# Module registry
MODULE_REGISTRY: dict[str, type[BaseModule]] = {
    "climate_atmosphere": ClimateAtmosphereModule,
    "climate_atmosphere_grid": ClimateAtmosphereGridModule,
    "water_delta": WaterDeltaModule,
    "energy": EnergyModule,
    "land_ecosystems": LandEcosystemsModule,
    "built_environment": BuiltEnvironmentModule,
    "transport_mobility": TransportMobilityModule,
    "agri_food": AgriFoodModule,
    "health_social": HealthSocialModule,
    "industry_economy": IndustryEconomyModule,
    "governance_finance": GovernanceFinanceModule,
}


def get_module(name: str, config: dict | None = None) -> BaseModule:
    """
    Get module instance by name.

    Parameters
    ----------
    name : str
        Module name
    config : dict | None
        Module configuration

    Returns
    -------
    BaseModule
        Module instance
    """
    if name not in MODULE_REGISTRY:
        raise KeyError(
            f"Unknown module: {name}. Available: {list(MODULE_REGISTRY.keys())}"
        )

    return MODULE_REGISTRY[name](config)


def get_default_module_order() -> list[str]:
    """
    Get default module execution order.

    Modules are ordered so that dependencies are satisfied:
    climate first, then water/energy, then land/built/transport/agri,
    then health/industry, and finally governance (aggregator).

    Returns
    -------
    list[str]
        Ordered module names
    """
    return [
        "climate_atmosphere",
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


__all__ = [
    # Base classes
    "BaseModule",
    "IndexModule",
    "CompositeModule",
    # Modules
    "ClimateAtmosphereModule",
    "ClimateAtmosphereGridModule",
    "WaterDeltaModule",
    "EnergyModule",
    "LandEcosystemsModule",
    "BuiltEnvironmentModule",
    "TransportMobilityModule",
    "AgriFoodModule",
    "HealthSocialModule",
    "IndustryEconomyModule",
    "GovernanceFinanceModule",
    # Registry
    "MODULE_REGISTRY",
    "get_module",
    "get_default_module_order",
]
