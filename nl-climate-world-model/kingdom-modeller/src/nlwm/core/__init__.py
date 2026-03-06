"""
Core infrastructure for the Netherlands Climate World Model.

This module provides:
- State management (system-wide state container)
- Module base classes
- Time stepping and simulation control
- Inter-module coupling
- Configuration management
"""

from .state import WorldState, ModuleState
from .base_module import BaseModule
from .simulation import Simulation, TimeStep
from .coupling import ModuleCoupling, DataExchange
from .config import Config, ScenarioConfig
