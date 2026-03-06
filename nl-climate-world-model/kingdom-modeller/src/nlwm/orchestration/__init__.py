"""
Orchestration Module

Handles simulation orchestration, scenario management, and batch processing.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
from pathlib import Path

from ..core.state import WorldState
from ..core.simulation import Simulation
from ..core.config import Config, ScenarioConfig, PREDEFINED_SCENARIOS


@dataclass
class SimulationRun:
    """Record of a simulation run."""
    id: str
    scenario: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: str = "pending"
    results_path: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)


class ScenarioManager:
    """Manage simulation scenarios."""
    
    def __init__(self, scenarios_dir: Optional[Path] = None):
        self.scenarios_dir = scenarios_dir or Path("scenarios")
        self._scenarios = dict(PREDEFINED_SCENARIOS)
    
    def list_scenarios(self) -> List[str]:
        """List available scenarios."""
        return list(self._scenarios.keys())
    
    def get_scenario(self, name: str) -> Optional[ScenarioConfig]:
        """Get a scenario by name."""
        return self._scenarios.get(name)
    
    def create_scenario(
        self,
        name: str,
        base_scenario: str = "baseline",
        modifications: Dict[str, Any] = None
    ) -> ScenarioConfig:
        """Create a new scenario based on an existing one."""
        base = self._scenarios.get(base_scenario)
        if base is None:
            raise ValueError(f"Base scenario '{base_scenario}' not found")
        
        # Copy base and apply modifications
        new_scenario = ScenarioConfig(
            name=name,
            description=modifications.get("description", f"Based on {base_scenario}"),
            climate_scenario=modifications.get("climate_scenario", base.climate_scenario),
            time_horizon=modifications.get("time_horizon", base.time_horizon),
            policy_levers=dict(base.policy_levers),
            parameters=dict(base.parameters)
        )
        
        if modifications:
            if "policy_levers" in modifications:
                new_scenario.policy_levers.update(modifications["policy_levers"])
            if "parameters" in modifications:
                new_scenario.parameters.update(modifications["parameters"])
        
        self._scenarios[name] = new_scenario
        return new_scenario
    
    def save_scenario(self, scenario: ScenarioConfig, filepath: Path) -> None:
        """Save scenario to file."""
        data = {
            "name": scenario.name,
            "description": scenario.description,
            "climate_scenario": scenario.climate_scenario,
            "time_horizon": scenario.time_horizon,
            "policy_levers": scenario.policy_levers,
            "parameters": scenario.parameters
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_scenario(self, filepath: Path) -> ScenarioConfig:
        """Load scenario from file."""
        with open(filepath) as f:
            data = json.load(f)
        
        scenario = ScenarioConfig(**data)
        self._scenarios[scenario.name] = scenario
        return scenario


class BatchRunner:
    """Run multiple simulations in batch."""
    
    def __init__(self, output_dir: Optional[Path] = None):
        self.output_dir = output_dir or Path("output")
        self.runs: List[SimulationRun] = []
    
    def add_run(
        self,
        scenario: str,
        parameters: Dict[str, Any] = None
    ) -> SimulationRun:
        """Add a run to the batch."""
        run = SimulationRun(
            id=f"run_{len(self.runs):03d}_{scenario}",
            scenario=scenario,
            start_time=datetime.now(),
            parameters=parameters or {}
        )
        self.runs.append(run)
        return run
    
    def execute_batch(
        self,
        scenario_manager: ScenarioManager,
        modules: List,
        progress_callback: Optional[callable] = None
    ) -> List[SimulationRun]:
        """Execute all runs in the batch."""
        
        for i, run in enumerate(self.runs):
            run.status = "running"
            
            if progress_callback:
                progress_callback(i, len(self.runs), run.scenario)
            
            try:
                # Get scenario
                scenario = scenario_manager.get_scenario(run.scenario)
                if scenario is None:
                    raise ValueError(f"Scenario '{run.scenario}' not found")
                
                # Build config
                config = Config(
                    scenario=scenario,
                    start_year=2024,
                    end_year=scenario.time_horizon
                )
                
                # Override with run parameters
                for key, value in run.parameters.items():
                    if hasattr(config, key):
                        setattr(config, key, value)
                
                # Create and run simulation
                sim = Simulation(config, modules)
                results = sim.run()
                
                run.outputs = results
                run.status = "completed"
                run.end_time = datetime.now()
                
                # Save results
                results_path = self.output_dir / f"{run.id}_results.json"
                self._save_results(run, results_path)
                run.results_path = str(results_path)
                
            except Exception as e:
                run.status = "failed"
                run.end_time = datetime.now()
                run.outputs = {"error": str(e)}
        
        return self.runs
    
    def _save_results(self, run: SimulationRun, filepath: Path) -> None:
        """Save run results to file."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            "run_id": run.id,
            "scenario": run.scenario,
            "start_time": run.start_time.isoformat(),
            "end_time": run.end_time.isoformat() if run.end_time else None,
            "status": run.status,
            "parameters": run.parameters,
            "outputs": run.outputs
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get summary of batch runs."""
        return {
            "total_runs": len(self.runs),
            "completed": sum(1 for r in self.runs if r.status == "completed"),
            "failed": sum(1 for r in self.runs if r.status == "failed"),
            "pending": sum(1 for r in self.runs if r.status == "pending"),
            "runs": [
                {
                    "id": r.id,
                    "scenario": r.scenario,
                    "status": r.status,
                    "results_path": r.results_path
                }
                for r in self.runs
            ]
        }


class SensitivityAnalyzer:
    """Analyze sensitivity to parameter changes."""
    
    def __init__(self):
        self.base_results: Optional[Dict[str, Any]] = None
        self.sensitivity_results: Dict[str, Dict[str, Any]] = {}
    
    def run_sensitivity_analysis(
        self,
        base_scenario: str,
        parameter: str,
        values: List[float],
        scenario_manager: ScenarioManager,
        modules: List,
        output_variable: str
    ) -> Dict[str, Any]:
        """
        Run sensitivity analysis varying one parameter.
        
        Args:
            base_scenario: Base scenario name
            parameter: Parameter to vary
            values: List of values to test
            scenario_manager: Scenario manager
            modules: List of modules
            output_variable: Variable to track
        """
        results = {
            "parameter": parameter,
            "values": values,
            "outputs": []
        }
        
        for value in values:
            # Create modified scenario
            scenario_name = f"sensitivity_{parameter}_{value}"
            scenario = scenario_manager.create_scenario(
                name=scenario_name,
                base_scenario=base_scenario,
                modifications={"parameters": {parameter: value}}
            )
            
            # Run simulation
            config = Config(
                scenario=scenario,
                start_year=2024,
                end_year=scenario.time_horizon
            )
            sim = Simulation(config, modules)
            sim_results = sim.run()
            
            # Extract output variable
            output_value = sim_results.get("outputs", {}).get(output_variable)
            results["outputs"].append({
                "value": value,
                "output": output_value
            })
        
        self.sensitivity_results[parameter] = results
        return results
    
    def calculate_elasticity(
        self,
        parameter: str
    ) -> Optional[float]:
        """
        Calculate elasticity of output to parameter.
        
        Elasticity = (% change in output) / (% change in parameter)
        """
        results = self.sensitivity_results.get(parameter)
        if results is None or len(results["outputs"]) < 2:
            return None
        
        outputs = results["outputs"]
        
        # Use first and last points
        p1, o1 = outputs[0]["value"], outputs[0]["output"]
        p2, o2 = outputs[-1]["value"], outputs[-1]["output"]
        
        if p1 == 0 or o1 == 0:
            return None
        
        pct_param_change = (p2 - p1) / p1
        pct_output_change = (o2 - o1) / o1
        
        if pct_param_change == 0:
            return None
        
        return pct_output_change / pct_param_change
