"""
Simulation controller for NLWM.

Manages the time-stepping loop and module coordination.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import logging

from .state import WorldState
from .base_module import BaseModule

logger = logging.getLogger(__name__)


@dataclass
class TimeStep:
    """Represents a single simulation timestep."""
    year: int
    step_number: int
    dt_years: float = 1.0
    
    
class Simulation:
    """
    Main simulation controller.
    
    Coordinates all modules and manages the time-stepping loop.
    """
    
    def __init__(
        self,
        state: WorldState,
        modules: List[BaseModule],
        callbacks: List[Callable[[WorldState, int], None]] = None
    ):
        self.state = state
        self.modules = {m.name: m for m in modules}
        self.callbacks = callbacks or []
        self._step_count = 0
        self._execution_order: List[str] = []
        
    def _resolve_execution_order(self) -> List[str]:
        """
        Topologically sort modules by dependencies.
        
        Returns:
            Ordered list of module names
        """
        # Simple topological sort
        visited = set()
        order = []
        
        def visit(name: str):
            if name in visited:
                return
            visited.add(name)
            module = self.modules.get(name)
            if module:
                for dep in module.get_dependencies():
                    visit(dep)
                order.append(name)
        
        for name in self.modules:
            visit(name)
            
        return order
    
    def initialize(self) -> None:
        """Initialize all modules."""
        self._execution_order = self._resolve_execution_order()
        logger.info(f"Module execution order: {self._execution_order}")
        
        for name in self._execution_order:
            module = self.modules[name]
            logger.info(f"Initializing module: {name}")
            module.initialize(self.state)
            
    def step(self) -> TimeStep:
        """
        Execute one simulation timestep.
        
        Returns:
            TimeStep object with current step info
        """
        timestep = TimeStep(
            year=self.state.current_year,
            step_number=self._step_count,
            dt_years=self.state.timestep_years
        )
        
        # Execute modules in dependency order
        for name in self._execution_order:
            module = self.modules[name]
            if module.validate_inputs(self.state):
                module.step(self.state)
            else:
                logger.warning(f"Module {name} missing dependencies, skipping")
        
        # Run callbacks (e.g., for visualization, logging)
        for callback in self.callbacks:
            callback(self.state, self._step_count)
        
        # Advance time
        self._step_count += 1
        self.state.advance_time()
        
        return timestep
    
    def run(
        self,
        start_year: Optional[int] = None,
        end_year: Optional[int] = None,
        progress_callback: Optional[Callable[[int, int], None]] = None
    ) -> Dict[str, Any]:
        """
        Run the full simulation.
        
        Args:
            start_year: Override start year
            end_year: Override end year
            progress_callback: Called with (current_step, total_steps)
            
        Returns:
            Dictionary with simulation results
        """
        if start_year:
            self.state.current_year = start_year
        if end_year:
            self.state.end_year = end_year
            
        total_steps = (self.state.end_year - self.state.current_year) // self.state.timestep_years
        
        logger.info(f"Starting simulation: {self.state.current_year} -> {self.state.end_year}")
        
        while self.state.current_year < self.state.end_year:
            timestep = self.step()
            
            if progress_callback:
                progress_callback(self._step_count, total_steps)
                
        logger.info(f"Simulation complete: {self._step_count} steps")
        
        return self.get_results()
    
    def get_results(self) -> Dict[str, Any]:
        """Collect results from all modules."""
        results = {
            'metadata': {
                'scenario': self.state.scenario_name,
                'climate_scenario': self.state.climate_scenario,
                'total_steps': self._step_count,
                'end_year': self.state.current_year
            },
            'modules': {}
        }
        
        for name, module in self.modules.items():
            results['modules'][name] = module.get_outputs(self.state)
            
        return results
