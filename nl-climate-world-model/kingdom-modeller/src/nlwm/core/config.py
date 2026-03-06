"""
Configuration management for NLWM.

Handles scenario configuration, module parameters, and data paths.
"""

from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from pathlib import Path
import yaml
import json


@dataclass
class ScenarioConfig:
    """Configuration for a simulation scenario."""
    
    name: str
    description: str = ""
    
    # Time settings
    start_year: int = 2024
    end_year: int = 2100
    timestep_years: int = 1
    
    # Climate scenario (KNMI'23)
    climate_scenario: str = "GL"  # GL, GH, WL, WH
    global_warming_level: float = 1.5  # °C above pre-industrial
    
    # Policy assumptions
    policy_scenario: str = "current_policy"  # current_policy, planned_policy, ambitious
    
    # Sector-specific overrides
    energy_params: Dict[str, Any] = field(default_factory=dict)
    water_params: Dict[str, Any] = field(default_factory=dict)
    land_params: Dict[str, Any] = field(default_factory=dict)
    transport_params: Dict[str, Any] = field(default_factory=dict)
    agriculture_params: Dict[str, Any] = field(default_factory=dict)
    industry_params: Dict[str, Any] = field(default_factory=dict)
    
    # Policy levers (0-1 scale)
    policy_levers: Dict[str, float] = field(default_factory=dict)


@dataclass  
class Config:
    """Main configuration container."""
    
    # Paths
    data_dir: Path = Path("data")
    output_dir: Path = Path("output")
    cache_dir: Path = Path("cache")
    
    # Active scenario
    scenario: ScenarioConfig = field(default_factory=ScenarioConfig)
    
    # Data source configurations
    data_sources: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # Module enable/disable
    enabled_modules: List[str] = field(default_factory=lambda: [
        "climate_atmosphere",
        "water_delta",
        "land_ecosystems",
        "energy_system",
        "transport_mobility",
        "built_environment",
        "agricultural_food",
        "industrial_economic",
        "health_social",
        "governance_finance"
    ])
    
    # Spatial settings
    grid_resolution_km: float = 1.0
    use_spatial: bool = True
    
    # Netherlands bounding box
    nl_bbox: Dict[str, float] = field(default_factory=lambda: {
        "min_lat": 50.75,
        "max_lat": 53.47,
        "min_lon": 3.37,
        "max_lon": 7.21
    })
    
    @classmethod
    def from_yaml(cls, path: Path) -> "Config":
        """Load configuration from YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls._from_dict(data)
    
    @classmethod
    def from_json(cls, path: Path) -> "Config":
        """Load configuration from JSON file."""
        with open(path) as f:
            data = json.load(f)
        return cls._from_dict(data)
    
    @classmethod
    def _from_dict(cls, data: Dict[str, Any]) -> "Config":
        """Create Config from dictionary."""
        config = cls()
        
        if "data_dir" in data:
            config.data_dir = Path(data["data_dir"])
        if "output_dir" in data:
            config.output_dir = Path(data["output_dir"])
        if "scenario" in data:
            config.scenario = ScenarioConfig(**data["scenario"])
        if "enabled_modules" in data:
            config.enabled_modules = data["enabled_modules"]
        if "grid_resolution_km" in data:
            config.grid_resolution_km = data["grid_resolution_km"]
            
        return config
    
    def to_yaml(self, path: Path) -> None:
        """Save configuration to YAML file."""
        data = self._to_dict()
        with open(path, 'w') as f:
            yaml.dump(data, f, default_flow_style=False)
    
    def _to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "data_dir": str(self.data_dir),
            "output_dir": str(self.output_dir),
            "scenario": {
                "name": self.scenario.name,
                "description": self.scenario.description,
                "start_year": self.scenario.start_year,
                "end_year": self.scenario.end_year,
                "climate_scenario": self.scenario.climate_scenario,
                "policy_scenario": self.scenario.policy_scenario,
            },
            "enabled_modules": self.enabled_modules,
            "grid_resolution_km": self.grid_resolution_km,
            "nl_bbox": self.nl_bbox
        }


# Predefined scenarios
SCENARIOS = {
    "baseline": ScenarioConfig(
        name="baseline",
        description="Baseline scenario with current policies",
        climate_scenario="GL",
        policy_scenario="current_policy"
    ),
    
    "knmi23_gl_2050": ScenarioConfig(
        name="knmi23_gl_2050",
        description="KNMI'23 GL scenario (low warming)",
        end_year=2050,
        climate_scenario="GL",
        global_warming_level=1.5
    ),
    
    "knmi23_wh_2100": ScenarioConfig(
        name="knmi23_wh_2100",
        description="KNMI'23 WH scenario (high warming, wet)",
        end_year=2100,
        climate_scenario="WH",
        global_warming_level=3.0
    ),
    
    "ambitious_adaptation": ScenarioConfig(
        name="ambitious_adaptation",
        description="Ambitious climate adaptation scenario",
        climate_scenario="WH",
        policy_scenario="ambitious",
        policy_levers={
            "delta_investment": 0.9,
            "nature_based_solutions": 0.8,
            "building_adaptation": 0.7,
            "heat_action_plan": 0.9
        }
    )
}
