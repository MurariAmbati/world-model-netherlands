"""Configuration loading and validation."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class SpatialConfig(BaseModel):
    """Spatial configuration."""
    
    crs_national: str = "EPSG:28992"
    crs_global: str = "EPSG:4326"
    grid_resolution_km: int = 1
    admin_levels: list[str] = Field(default_factory=lambda: [
        "country", "province", "municipality"
    ])


class TimeConfig(BaseModel):
    """Time configuration."""
    
    calendar: str = "standard"
    timestep: str = "year"
    reference_period: dict[str, int] = Field(default_factory=lambda: {
        "start": 1991, "end": 2020
    })


class SimulationConfig(BaseModel):
    """Simulation time range."""
    
    start: int = 2020
    end: int = 2100


class TimeFullConfig(TimeConfig):
    """Full time configuration with simulation range."""
    
    simulation: SimulationConfig = Field(default_factory=SimulationConfig)


class ModulesConfig(BaseModel):
    """Module configuration."""
    
    enabled: list[str] = Field(default_factory=list)
    parallel: bool = False
    strict_dependencies: bool = True
    skip_validation: bool = False
    use_simple_models: bool = False


class OutputConfig(BaseModel):
    """Output configuration."""
    
    formats: dict[str, str] = Field(default_factory=lambda: {
        "tables": "parquet",
        "grids": "zarr",
        "vectors": "gpkg",
    })
    save_intermediate: bool = True
    save_grids: bool = True
    compression: bool = True


class PolicyConfig(BaseModel):
    """Policy scenario configuration."""
    
    carbon_price: dict[str, Any] = Field(default_factory=dict)
    adaptation_ambition: float = 0.5
    mitigation_ambition: float = 0.5


class ClimateScenarioConfig(BaseModel):
    """Climate scenario configuration."""
    
    mode: str = "projection"
    translator: str = "knmi23_lookup"
    scenario: str = "GH"
    target_year: int = 2050
    multipliers_dataset: str = "knmi23_racmo_userfriendly"


class ScenarioConfig(BaseModel):
    """Full scenario configuration."""
    
    id: str
    label: str = ""
    description: str = ""
    years: dict[str, int] = Field(default_factory=dict)
    climate: ClimateScenarioConfig = Field(default_factory=ClimateScenarioConfig)
    policy: PolicyConfig = Field(default_factory=PolicyConfig)
    levers: dict[str, Any] = Field(default_factory=dict)


class ModelConfig(BaseModel):
    """Complete model configuration."""
    
    name: str = "Netherlands World Model"
    version: str = "0.1.0"
    mode: str = "production"
    
    spatial: SpatialConfig = Field(default_factory=SpatialConfig)
    time: TimeFullConfig = Field(default_factory=TimeFullConfig)
    modules: ModulesConfig = Field(default_factory=ModulesConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    
    # Scenario-specific (merged in)
    scenario: ScenarioConfig | None = None


def load_yaml(path: Path) -> dict[str, Any]:
    """Load YAML file."""
    with open(path) as f:
        return yaml.safe_load(f) or {}


def merge_configs(*configs: dict[str, Any]) -> dict[str, Any]:
    """Deep merge multiple configurations."""
    result: dict[str, Any] = {}
    
    for config in configs:
        for key, value in config.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = merge_configs(result[key], value)
            else:
                result[key] = value
    
    return result


def load_config(
    config_path: Path | str,
    scenario_id: str | None = None,
) -> ModelConfig:
    """
    Load and validate model configuration.
    
    Parameters
    ----------
    config_path : Path or str
        Path to model config YAML
    scenario_id : str, optional
        Scenario ID to load
        
    Returns
    -------
    ModelConfig
        Validated configuration
    """
    config_path = Path(config_path)
    
    # Load base config
    base_path = config_path.parent / "base.yaml"
    base_config = load_yaml(base_path) if base_path.exists() else {}
    
    # Load specified config
    config = load_yaml(config_path)
    
    # Check for extends
    if "extends" in config:
        extends_path = config_path.parent / config.pop("extends")
        extends_config = load_yaml(extends_path)
        config = merge_configs(extends_config, config)
    
    # Merge with base
    config = merge_configs(base_config, config)
    
    # Load scenario if specified
    if scenario_id:
        scenario_path = config_path.parent.parent / "scenarios" / f"{scenario_id}.yaml"
        if scenario_path.exists():
            scenario_config = load_yaml(scenario_path)
            config["scenario"] = scenario_config
            
            # Apply scenario time settings
            if "years" in scenario_config:
                if "time" not in config:
                    config["time"] = {}
                if "simulation" not in config["time"]:
                    config["time"]["simulation"] = {}
                config["time"]["simulation"]["start"] = scenario_config["years"].get(
                    "start", config["time"]["simulation"].get("start", 2020)
                )
                config["time"]["simulation"]["end"] = scenario_config["years"].get(
                    "end", config["time"]["simulation"].get("end", 2100)
                )
    
    return ModelConfig(**config)


def load_module_config(module_name: str, config_dir: Path | None = None) -> dict[str, Any]:
    """Load module-specific configuration."""
    if config_dir is None:
        config_dir = Path("configs/modules")
    
    module_path = config_dir / f"{module_name}.yaml"
    if module_path.exists():
        return load_yaml(module_path)
    return {}
