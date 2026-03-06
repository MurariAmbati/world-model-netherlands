"""Data catalog for resolving dataset IDs to paths."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from nlwm.core.registry import load_dataset_registry, Dataset


@dataclass
class DataAsset:
    """Reference to a data asset."""
    
    kind: str
    path: Path
    dataset_id: str
    variables: list[str] | None = None
    
    def exists(self) -> bool:
        """Check if asset exists on disk."""
        return self.path.exists()


class DataCatalog:
    """
    Catalog for resolving dataset references to file paths.
    
    Provides a unified interface for accessing data regardless of
    whether it's raw, interim, or processed.
    """
    
    def __init__(
        self,
        data_dir: Path | None = None,
        use_samples: bool = False,
    ):
        """
        Initialize catalog.
        
        Parameters
        ----------
        data_dir : Path, optional
            Base data directory
        use_samples : bool
            Whether to use sample data
        """
        self.data_dir = data_dir or Path("data")
        self.use_samples = use_samples
        self._registry = load_dataset_registry()
    
    @property
    def raw_dir(self) -> Path:
        """Raw data directory."""
        return self.data_dir / "raw"
    
    @property
    def interim_dir(self) -> Path:
        """Interim data directory."""
        return self.data_dir / "interim"
    
    @property
    def processed_dir(self) -> Path:
        """Processed data directory."""
        return self.data_dir / "processed"
    
    @property
    def samples_dir(self) -> Path:
        """Sample data directory."""
        return self.data_dir / "samples"
    
    def get_dataset(self, dataset_id: str) -> Dataset | None:
        """Get dataset metadata."""
        return self._registry.get(dataset_id)
    
    def get_processed_path(self, dataset_id: str) -> Path | None:
        """
        Get path to processed dataset.
        
        Parameters
        ----------
        dataset_id : str
            Dataset identifier
            
        Returns
        -------
        Path or None
            Path to processed data if exists
        """
        dataset = self.get_dataset(dataset_id)
        if not dataset:
            return None
        
        processing = dataset.processing
        if "processed_assets" in processing:
            for asset in processing["processed_assets"]:
                path = Path(asset["path"])
                if path.exists():
                    return path
        
        return None
    
    def get_asset(
        self,
        dataset_id: str,
        stage: str = "processed",
    ) -> DataAsset | None:
        """
        Get data asset for a dataset.
        
        Parameters
        ----------
        dataset_id : str
            Dataset identifier
        stage : str
            Data stage: "raw", "interim", or "processed"
            
        Returns
        -------
        DataAsset or None
        """
        dataset = self.get_dataset(dataset_id)
        if not dataset:
            return None
        
        processing = dataset.processing
        asset_key = f"{stage}_assets"
        
        if asset_key in processing:
            for asset_info in processing[asset_key]:
                path = Path(asset_info["path"])
                
                # Check samples first if enabled
                if self.use_samples:
                    sample_path = self.samples_dir / path.name
                    if sample_path.exists():
                        return DataAsset(
                            kind=asset_info.get("kind", "unknown"),
                            path=sample_path,
                            dataset_id=dataset_id,
                        )
                
                if path.exists():
                    return DataAsset(
                        kind=asset_info.get("kind", "unknown"),
                        path=path,
                        dataset_id=dataset_id,
                    )
        
        return None
    
    def list_datasets(self) -> list[str]:
        """List all registered dataset IDs."""
        return list(self._registry.keys())
    
    def list_available(self) -> list[str]:
        """List datasets with available processed data."""
        return [
            ds_id for ds_id in self._registry
            if self.get_processed_path(ds_id) is not None
        ]


# Default catalog instance
_catalog: DataCatalog | None = None


def get_catalog() -> DataCatalog:
    """Get the default catalog instance."""
    global _catalog
    if _catalog is None:
        _catalog = DataCatalog()
    return _catalog


def set_catalog(catalog: DataCatalog) -> None:
    """Set the default catalog instance."""
    global _catalog
    _catalog = catalog
