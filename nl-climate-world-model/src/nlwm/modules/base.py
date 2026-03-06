"""Base module interface for all NLWM modules."""

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

from nlwm.core.state import State


class BaseModule(ABC):
    """
    Abstract base class for all NLWM domain modules.
    
    Each module represents a domain (climate, water, health, etc.) and
    implements the step() method to transform state based on inputs and
    scenario parameters.
    
    Modules should be:
    - Stateless: All state is passed in and returned
    - Deterministic: Same inputs produce same outputs
    - Documented: Clear docstrings and type hints
    
    Attributes
    ----------
    name : str
        Module identifier
    version : str
        Module version
    dependencies : list[str]
        List of module names this module depends on
    outputs : list[str]
        List of state keys this module produces
    """
    
    name: str = "base"
    version: str = "0.1.0"
    dependencies: list[str] = []
    outputs: list[str] = []
    
    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize module with configuration.
        
        Parameters
        ----------
        config : dict | None
            Module-specific configuration
        """
        self.config = config or {}
    
    @abstractmethod
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Execute one time step of the module.
        
        Parameters
        ----------
        state : State
            Current model state
        year : int
            Current simulation year
        scenario : dict
            Scenario parameters
            
        Returns
        -------
        State
            Updated model state
        """
        pass
    
    def initialize(self, state: State) -> State:
        """
        Initialize module state before simulation.
        
        Override in subclasses if needed.
        
        Parameters
        ----------
        state : State
            Initial state
            
        Returns
        -------
        State
            Initialized state
        """
        return state
    
    def finalize(self, state: State) -> State:
        """
        Finalize module state after simulation.
        
        Override in subclasses if needed.
        
        Parameters
        ----------
        state : State
            Final state
            
        Returns
        -------
        State
            Finalized state
        """
        return state
    
    def validate_inputs(self, state: State) -> bool:
        """
        Validate that required inputs are present in state.
        
        Parameters
        ----------
        state : State
            Current state
            
        Returns
        -------
        bool
            True if all required inputs present
        """
        # Override in subclasses to check for specific inputs
        return True
    
    def get_metadata(self) -> dict[str, Any]:
        """
        Get module metadata.
        
        Returns
        -------
        dict
            Module metadata
        """
        return {
            "name": self.name,
            "version": self.version,
            "dependencies": self.dependencies,
            "outputs": self.outputs,
            "config": self.config,
        }
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', version='{self.version}')"


class IndexModule(BaseModule):
    """
    Simple index-based module using response functions.
    
    These modules use multipliers and simple response functions to
    compute outputs. They can be swapped for more complex physics-based
    models later.
    """
    
    def apply_response_function(
        self,
        baseline: float | pd.Series,
        driver: float | pd.Series,
        response_type: str = "linear",
        params: dict[str, float] | None = None,
    ) -> float | pd.Series:
        """
        Apply response function to compute output.
        
        Parameters
        ----------
        baseline : float | pd.Series
            Baseline value
        driver : float | pd.Series
            Driver variable (e.g., temperature change)
        response_type : str
            Type of response (linear, exponential, threshold)
        params : dict | None
            Response function parameters
            
        Returns
        -------
        float | pd.Series
            Response value
        """
        if params is None:
            params = {}
        
        if response_type == "linear":
            # y = baseline + slope * driver
            slope = params.get("slope", 1.0)
            return baseline + slope * driver
        
        elif response_type == "exponential":
            # y = baseline * exp(rate * driver)
            import numpy as np
            rate = params.get("rate", 0.1)
            return baseline * np.exp(rate * driver)
        
        elif response_type == "threshold":
            # y = baseline if driver < threshold else baseline + effect
            threshold = params.get("threshold", 0.0)
            effect = params.get("effect", 1.0)
            if isinstance(driver, pd.Series):
                return baseline + (driver > threshold).astype(float) * effect
            else:
                return baseline + effect if driver > threshold else baseline
        
        elif response_type == "logistic":
            # S-curve response
            import numpy as np
            k = params.get("k", 1.0)  # Steepness
            x0 = params.get("x0", 0.0)  # Midpoint
            L = params.get("L", 1.0)  # Maximum
            return L / (1 + np.exp(-k * (driver - x0)))
        
        else:
            raise ValueError(f"Unknown response type: {response_type}")
    
    def apply_delta(
        self,
        baseline: float | pd.Series,
        delta: float,
        delta_type: str = "additive",
    ) -> float | pd.Series:
        """
        Apply scenario delta to baseline.
        
        Parameters
        ----------
        baseline : float | pd.Series
            Baseline value
        delta : float
            Delta value
        delta_type : str
            Type of delta (additive, multiplicative, percentage)
            
        Returns
        -------
        float | pd.Series
            Modified value
        """
        if delta_type == "additive":
            return baseline + delta
        elif delta_type == "multiplicative":
            return baseline * delta
        elif delta_type == "percentage":
            return baseline * (1 + delta / 100)
        else:
            raise ValueError(f"Unknown delta type: {delta_type}")


class CompositeModule(BaseModule):
    """
    Module composed of multiple sub-modules.
    
    Useful for grouping related modules or creating module hierarchies.
    """
    
    def __init__(
        self,
        submodules: list[BaseModule],
        config: dict[str, Any] | None = None,
    ):
        """
        Initialize with sub-modules.
        
        Parameters
        ----------
        submodules : list[BaseModule]
            List of sub-modules
        config : dict | None
            Composite module configuration
        """
        super().__init__(config)
        self.submodules = submodules
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Execute all sub-modules in order.
        
        Parameters
        ----------
        state : State
            Current state
        year : int
            Current year
        scenario : dict
            Scenario parameters
            
        Returns
        -------
        State
            Updated state
        """
        for module in self.submodules:
            state = module.step(state, year, scenario)
        return state
    
    def initialize(self, state: State) -> State:
        """Initialize all sub-modules."""
        for module in self.submodules:
            state = module.initialize(state)
        return state
    
    def finalize(self, state: State) -> State:
        """Finalize all sub-modules."""
        for module in self.submodules:
            state = module.finalize(state)
        return state
