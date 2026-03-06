"""Model runner for executing simulations."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import pandas as pd

from nlwm.core.config import ModelConfig, ScenarioConfig, load_config
from nlwm.core.logging import get_logger
from nlwm.core.state import State
from nlwm.modules.base import BaseModule
from nlwm.orchestration.graph import ModuleGraph, build_default_graph

logger = get_logger(__name__)


@dataclass
class SimulationResult:
    """
    Container for simulation results.
    
    Attributes
    ----------
    scenario : str
        Scenario name
    years : list[int]
        Simulated years
    timeseries : pd.DataFrame
        Time series outputs
    final_state : State
        Final model state
    metadata : dict
        Simulation metadata
    """
    
    scenario: str
    years: list[int]
    timeseries: pd.DataFrame
    final_state: State
    metadata: dict = field(default_factory=dict)
    
    def to_parquet(self, path: Path) -> None:
        """Save time series to parquet."""
        self.timeseries.to_parquet(path)
    
    def to_csv(self, path: Path) -> None:
        """Save time series to CSV."""
        self.timeseries.to_csv(path)


class ModelRunner:
    """
    Runs model simulations over time.
    
    Handles:
    - Module execution order via dependency graph
    - Time stepping
    - State management
    - Output collection
    
    Parameters
    ----------
    config : ModelConfig | None
        Model configuration
    modules : list[BaseModule] | None
        Modules to run (uses defaults if not provided)
    """
    
    def __init__(
        self,
        config: ModelConfig | None = None,
        modules: list[BaseModule] | None = None,
    ):
        """Initialize runner."""
        self.config = config or ModelConfig()
        
        # Build module graph
        if modules:
            self.graph = ModuleGraph()
            self.graph.add_modules(modules)
        else:
            self.graph = build_default_graph()
        
        # Validate graph
        errors = self.graph.validate()
        if errors:
            raise ValueError(f"Invalid module graph: {errors}")
        
        # Callbacks
        self._pre_step_callbacks: list[Callable] = []
        self._post_step_callbacks: list[Callable] = []
        self._progress_callback: Callable | None = None
    
    def add_pre_step_callback(
        self,
        callback: Callable[[State, int], None],
    ) -> None:
        """Add callback to run before each time step."""
        self._pre_step_callbacks.append(callback)
    
    def add_post_step_callback(
        self,
        callback: Callable[[State, int], None],
    ) -> None:
        """Add callback to run after each time step."""
        self._post_step_callbacks.append(callback)
    
    def set_progress_callback(
        self,
        callback: Callable[[int, int, int], None],
    ) -> None:
        """Set callback for progress updates: (year, current, total)."""
        self._progress_callback = callback
    
    def run(
        self,
        scenario: ScenarioConfig | dict[str, Any],
        start_year: int | None = None,
        end_year: int | None = None,
        initial_state: State | None = None,
    ) -> SimulationResult:
        """
        Run simulation for a scenario.
        
        Parameters
        ----------
        scenario : ScenarioConfig | dict
            Scenario configuration
        start_year : int | None
            Start year (from config if not provided)
        end_year : int | None
            End year (from config if not provided)
        initial_state : State | None
            Initial state (new state if not provided)
            
        Returns
        -------
        SimulationResult
            Simulation results
        """
        # Parse scenario
        if isinstance(scenario, ScenarioConfig):
            scenario_dict = scenario.to_dict()
            scenario_name = scenario.name
        else:
            scenario_dict = scenario
            scenario_name = scenario.get("name", "unnamed")
        
        # Get time range
        start = start_year or self.config.start_year
        end = end_year or self.config.end_year
        years = list(range(start, end + 1))
        
        logger.info(f"Starting simulation: {scenario_name} ({start}-{end})")
        
        # Initialize state
        state = initial_state or State()
        
        # Get execution order
        modules = self.graph.get_execution_order()
        
        # Initialize modules
        for module in modules:
            state = module.initialize(state)
        
        # Collect outputs
        outputs: list[dict[str, Any]] = []
        
        # Time loop
        for i, year in enumerate(years):
            # Progress callback
            if self._progress_callback:
                self._progress_callback(year, i + 1, len(years))
            
            # Pre-step callbacks
            for callback in self._pre_step_callbacks:
                callback(state, year)
            
            # Run modules
            for module in modules:
                state = module.step(state, year, scenario_dict)
            
            # Post-step callbacks
            for callback in self._post_step_callbacks:
                callback(state, year)
            
            # Collect outputs
            year_output = {"year": year}
            year_output.update(state.ts.copy())
            outputs.append(year_output)
            
            if (i + 1) % 10 == 0:
                logger.debug(f"Completed year {year} ({i + 1}/{len(years)})")
        
        # Finalize modules
        for module in modules:
            state = module.finalize(state)
        
        # Build result
        timeseries = pd.DataFrame(outputs).set_index("year")
        
        metadata = {
            "scenario": scenario_name,
            "start_year": start,
            "end_year": end,
            "modules": [m.name for m in modules],
            "config": self.config.to_dict() if hasattr(self.config, "to_dict") else {},
        }
        
        logger.info(f"Simulation complete: {len(years)} years")
        
        return SimulationResult(
            scenario=scenario_name,
            years=years,
            timeseries=timeseries,
            final_state=state,
            metadata=metadata,
        )
    
    def run_scenarios(
        self,
        scenarios: list[ScenarioConfig | dict[str, Any]],
        **kwargs,
    ) -> dict[str, SimulationResult]:
        """
        Run multiple scenarios.
        
        Parameters
        ----------
        scenarios : list
            List of scenarios to run
        **kwargs
            Additional arguments passed to run()
            
        Returns
        -------
        dict[str, SimulationResult]
            Results keyed by scenario name
        """
        results = {}
        
        for scenario in scenarios:
            result = self.run(scenario, **kwargs)
            results[result.scenario] = result
        
        return results
    
    def run_from_config(
        self,
        config_path: Path,
        scenario_path: Path,
    ) -> SimulationResult:
        """
        Run simulation from config files.
        
        Parameters
        ----------
        config_path : Path
            Path to model config
        scenario_path : Path
            Path to scenario config
            
        Returns
        -------
        SimulationResult
            Simulation results
        """
        model_config = load_config(config_path, ModelConfig)
        scenario_config = load_config(scenario_path, ScenarioConfig)
        
        self.config = model_config
        
        return self.run(scenario_config)


def quick_run(
    scenario: str = "GL",
    horizon: int = 2050,
    start_year: int = 2024,
    end_year: int = 2050,
) -> SimulationResult:
    """
    Quick simulation run with minimal setup.
    
    Parameters
    ----------
    scenario : str
        KNMI scenario (GL/GH/WL/WH)
    horizon : int
        Target horizon year
    start_year : int
        Start year
    end_year : int
        End year
        
    Returns
    -------
    SimulationResult
        Simulation results
    """
    runner = ModelRunner()
    
    scenario_config = {
        "name": f"{scenario}_{horizon}",
        "knmi_scenario": scenario,
        "horizon": horizon,
    }
    
    return runner.run(
        scenario_config,
        start_year=start_year,
        end_year=end_year,
    )
