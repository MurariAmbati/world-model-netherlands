"""
World State Container for NLWM

Manages the complete state of the Netherlands world model,
including all module states and their interconnections.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from datetime import datetime
import numpy as np


@dataclass
class ModuleState:
    """State container for a single module."""
    
    name: str
    variables: Dict[str, Any] = field(default_factory=dict)
    indices: Dict[str, float] = field(default_factory=dict)
    time_series: Dict[str, list] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a state variable."""
        return self.variables.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set a state variable."""
        self.variables[key] = value
        
    def record(self, key: str, value: Any) -> None:
        """Record a value in time series."""
        if key not in self.time_series:
            self.time_series[key] = []
        self.time_series[key].append(value)


@dataclass
class WorldState:
    """
    Complete state container for the Netherlands World Model.
    
    Organizes state by module and provides cross-module access.
    """
    
    # Time management
    current_year: int = 2024
    base_year: int = 1990
    end_year: int = 2100
    timestep_years: int = 1
    
    # Scenario
    scenario_name: str = "baseline"
    climate_scenario: str = "KNMI23_GL"  # GL, GH, WL, WH
    policy_scenario: str = "current_policy"
    
    # Module states
    climate_atmosphere: ModuleState = field(default_factory=lambda: ModuleState("climate_atmosphere"))
    water_delta: ModuleState = field(default_factory=lambda: ModuleState("water_delta"))
    land_ecosystems: ModuleState = field(default_factory=lambda: ModuleState("land_ecosystems"))
    energy_system: ModuleState = field(default_factory=lambda: ModuleState("energy_system"))
    transport_mobility: ModuleState = field(default_factory=lambda: ModuleState("transport_mobility"))
    built_environment: ModuleState = field(default_factory=lambda: ModuleState("built_environment"))
    agricultural_food: ModuleState = field(default_factory=lambda: ModuleState("agricultural_food"))
    industrial_economic: ModuleState = field(default_factory=lambda: ModuleState("industrial_economic"))
    health_social: ModuleState = field(default_factory=lambda: ModuleState("health_social"))
    governance_finance: ModuleState = field(default_factory=lambda: ModuleState("governance_finance"))
    
    # Global indices (cross-cutting)
    global_indices: Dict[str, float] = field(default_factory=dict)
    
    def get_module(self, name: str) -> Optional[ModuleState]:
        """Get a module state by name."""
        return getattr(self, name, None)
    
    def advance_time(self) -> bool:
        """Advance simulation by one timestep. Returns False if at end."""
        self.current_year += self.timestep_years
        return self.current_year <= self.end_year
    
    def years_from_base(self) -> int:
        """Years elapsed since base year."""
        return self.current_year - self.base_year
    
    def to_dict(self) -> Dict[str, Any]:
        """Export state to dictionary."""
        return {
            'current_year': self.current_year,
            'scenario_name': self.scenario_name,
            'climate_scenario': self.climate_scenario,
            'modules': {
                'climate_atmosphere': self.climate_atmosphere.variables,
                'water_delta': self.water_delta.variables,
                'land_ecosystems': self.land_ecosystems.variables,
                'energy_system': self.energy_system.variables,
                'transport_mobility': self.transport_mobility.variables,
                'built_environment': self.built_environment.variables,
                'agricultural_food': self.agricultural_food.variables,
                'industrial_economic': self.industrial_economic.variables,
                'health_social': self.health_social.variables,
                'governance_finance': self.governance_finance.variables,
            },
            'global_indices': self.global_indices
        }
