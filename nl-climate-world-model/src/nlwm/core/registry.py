"""Dataset and indicator registry loading."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Provider:
    """Data provider information."""
    
    name: str
    url: str | None = None
    contact: str | None = None


@dataclass
class Dataset:
    """Dataset metadata."""
    
    id: str
    title: str
    description: str = ""
    provider: Provider | None = None
    source_url: str | None = None
    license_id: str | None = None
    variables: list[dict[str, Any]] = field(default_factory=list)
    spatial: dict[str, Any] = field(default_factory=dict)
    temporal: dict[str, Any] = field(default_factory=dict)
    processing: dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Dataset":
        """Create Dataset from dictionary."""
        provider = None
        if "provider" in data:
            if isinstance(data["provider"], dict):
                provider = Provider(**data["provider"])
            else:
                provider = Provider(name=str(data["provider"]))
        
        return cls(
            id=data["id"],
            title=data.get("title", data["id"]),
            description=data.get("description", ""),
            provider=provider,
            source_url=data.get("source_url"),
            license_id=data.get("license_id"),
            variables=data.get("variables", []),
            spatial=data.get("spatial", {}),
            temporal=data.get("temporal", {}),
            processing=data.get("processing", {}),
        )


@dataclass
class Indicator:
    """Indicator metadata."""
    
    id: str
    type: str
    units: str
    geography: str
    description: str
    long_description: str = ""
    sources: list[str] = field(default_factory=list)
    module_owner: str = ""
    validation: dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_dict(cls, indicator_id: str, data: dict[str, Any]) -> "Indicator":
        """Create Indicator from dictionary."""
        return cls(
            id=indicator_id,
            type=data.get("type", "timeseries"),
            units=data.get("units", ""),
            geography=data.get("geography", "national"),
            description=data.get("description", ""),
            long_description=data.get("long_description", ""),
            sources=data.get("sources", []),
            module_owner=data.get("module_owner", ""),
            validation=data.get("validation", {}),
        )


def load_dataset_registry(
    registry_dir: Path | None = None,
) -> dict[str, Dataset]:
    """
    Load all dataset metadata from registry.
    
    Parameters
    ----------
    registry_dir : Path, optional
        Path to registry directory
        
    Returns
    -------
    dict
        Dataset ID -> Dataset mapping
    """
    if registry_dir is None:
        registry_dir = Path("data/registry/datasets")
    
    datasets = {}
    
    if not registry_dir.exists():
        return datasets
    
    for yaml_path in registry_dir.glob("*.yaml"):
        with open(yaml_path) as f:
            data = yaml.safe_load(f)
        
        if data and "id" in data:
            datasets[data["id"]] = Dataset.from_dict(data)
    
    return datasets


def load_indicator_registry(
    registry_path: Path | None = None,
) -> dict[str, Indicator]:
    """
    Load indicator definitions from registry.
    
    Parameters
    ----------
    registry_path : Path, optional
        Path to indicators.yaml
        
    Returns
    -------
    dict
        Indicator ID -> Indicator mapping
    """
    if registry_path is None:
        registry_path = Path("data/registry/indicators.yaml")
    
    indicators = {}
    
    if not registry_path.exists():
        return indicators
    
    with open(registry_path) as f:
        data = yaml.safe_load(f) or {}
    
    for indicator_id, indicator_data in data.items():
        if isinstance(indicator_data, dict):
            indicators[indicator_id] = Indicator.from_dict(indicator_id, indicator_data)
    
    return indicators


def load_variable_registry(
    registry_path: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """
    Load variable definitions from registry.
    
    Parameters
    ----------
    registry_path : Path, optional
        Path to variables.yaml
        
    Returns
    -------
    dict
        Variable ID -> metadata mapping
    """
    if registry_path is None:
        registry_path = Path("data/registry/variables.yaml")
    
    if not registry_path.exists():
        return {}
    
    with open(registry_path) as f:
        return yaml.safe_load(f) or {}


def get_dataset(dataset_id: str) -> Dataset | None:
    """Get dataset by ID."""
    datasets = load_dataset_registry()
    return datasets.get(dataset_id)


def get_indicator(indicator_id: str) -> Indicator | None:
    """Get indicator by ID."""
    indicators = load_indicator_registry()
    return indicators.get(indicator_id)
