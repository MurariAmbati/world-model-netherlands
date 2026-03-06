"""
Base Module class for NLWM

All system modules inherit from this base class.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from .state import WorldState, ModuleState


class BaseModule(ABC):
    """
    Abstract base class for all NLWM modules.
    
    Each module represents a major system (climate, water, energy, etc.)
    and must implement initialization, stepping, and output methods.
    """
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        self.name = name
        self.config = config or {}
        self.dependencies: List[str] = []
        self.outputs: List[str] = []
        self._initialized = False
        
    @abstractmethod
    def initialize(self, state: WorldState) -> None:
        """
        Initialize module state with baseline data.
        
        Args:
            state: The world state container
        """
        pass
    
    @abstractmethod
    def step(self, state: WorldState) -> None:
        """
        Advance module by one timestep.
        
        Args:
            state: The world state container
        """
        pass
    
    @abstractmethod
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        """
        Return module outputs for other modules and visualization.
        
        Args:
            state: The world state container
            
        Returns:
            Dictionary of output variables
        """
        pass
    
    def get_dependencies(self) -> List[str]:
        """Return list of modules this module depends on."""
        return self.dependencies
    
    def validate_inputs(self, state: WorldState) -> bool:
        """Check that required inputs from dependencies are available."""
        for dep in self.dependencies:
            dep_module = state.get_module(dep)
            if dep_module is None:
                return False
        return True
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}')"


class SubModule(ABC):
    """
    Abstract base class for sub-modules within a major module.
    
    For example: AtmosphereWeather, ExtremeEvents, AirQuality
    are sub-modules of ClimateAtmosphere.
    """
    
    def __init__(self, name: str, parent_module: str):
        self.name = name
        self.parent_module = parent_module
        
    @abstractmethod
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """
        Compute sub-module outputs.
        
        Args:
            module_state: Parent module's state
            world_state: Full world state for cross-module access
            
        Returns:
            Dictionary of computed variables
        """
        pass
