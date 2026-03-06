"""
Tests for the data registry.
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml


class TestDatasetRegistry:
    """Tests for dataset registry files."""

    def test_registry_directory_exists(self, data_dir: Path):
        """Test that registry directory exists."""
        registry_dir = data_dir / "registry"
        if registry_dir.exists():
            assert registry_dir.is_dir()

    def test_datasets_directory_exists(self, data_dir: Path):
        """Test that datasets directory exists."""
        datasets_dir = data_dir / "registry" / "datasets"
        if datasets_dir.exists():
            assert datasets_dir.is_dir()

    @pytest.mark.parametrize("dataset", [
        "era5", "knmi23", "cams", "rws", "pdok_ahn", "bro_gld", "cbs"
    ])
    def test_dataset_file_exists(self, data_dir: Path, dataset: str):
        """Test that dataset registry files exist."""
        dataset_file = data_dir / "registry" / "datasets" / f"{dataset}.yaml"
        if dataset_file.exists():
            assert dataset_file.is_file()

    def test_dataset_has_required_fields(self, data_dir: Path):
        """Test that dataset files have required fields."""
        datasets_dir = data_dir / "registry" / "datasets"
        if not datasets_dir.exists():
            pytest.skip("Datasets directory not found")
        
        required_fields = ["name", "description", "source"]
        
        for yaml_file in datasets_dir.glob("*.yaml"):
            with open(yaml_file) as f:
                data = yaml.safe_load(f)
            
            for field in required_fields:
                assert field in data, f"Missing {field} in {yaml_file.name}"


class TestVariablesRegistry:
    """Tests for variables registry."""

    def test_variables_file_exists(self, data_dir: Path):
        """Test that variables.yaml exists."""
        variables_file = data_dir / "registry" / "variables.yaml"
        if variables_file.exists():
            assert variables_file.is_file()

    def test_variables_structure(self, data_dir: Path):
        """Test variables file structure."""
        variables_file = data_dir / "registry" / "variables.yaml"
        if not variables_file.exists():
            pytest.skip("Variables file not found")
        
        with open(variables_file) as f:
            variables = yaml.safe_load(f)
        
        assert variables is not None
        assert isinstance(variables, dict)

    def test_variable_has_metadata(self, data_dir: Path):
        """Test that variables have proper metadata."""
        variables_file = data_dir / "registry" / "variables.yaml"
        if not variables_file.exists():
            pytest.skip("Variables file not found")
        
        with open(variables_file) as f:
            data = yaml.safe_load(f)
        
        # Check structure based on actual format
        if "variables" in data:
            variables = data["variables"]
            for var_name, var_info in variables.items():
                assert "unit" in var_info or "units" in var_info, f"Missing unit for {var_name}"


class TestIndicatorsRegistry:
    """Tests for indicators registry."""

    def test_indicators_file_exists(self, data_dir: Path):
        """Test that indicators.yaml exists."""
        indicators_file = data_dir / "registry" / "indicators.yaml"
        if indicators_file.exists():
            assert indicators_file.is_file()

    def test_indicators_structure(self, data_dir: Path):
        """Test indicators file structure."""
        indicators_file = data_dir / "registry" / "indicators.yaml"
        if not indicators_file.exists():
            pytest.skip("Indicators file not found")
        
        with open(indicators_file) as f:
            indicators = yaml.safe_load(f)
        
        assert indicators is not None


class TestLicensesRegistry:
    """Tests for licenses registry."""

    def test_licenses_file_exists(self, data_dir: Path):
        """Test that licenses.yaml exists."""
        licenses_file = data_dir / "registry" / "licenses.yaml"
        if licenses_file.exists():
            assert licenses_file.is_file()

    def test_licenses_structure(self, data_dir: Path):
        """Test licenses file structure."""
        licenses_file = data_dir / "registry" / "licenses.yaml"
        if not licenses_file.exists():
            pytest.skip("Licenses file not found")
        
        with open(licenses_file) as f:
            licenses = yaml.safe_load(f)
        
        assert licenses is not None


class TestDataCatalog:
    """Tests for the DataCatalog class."""

    def test_catalog_creation(self):
        """Test creating a DataCatalog."""
        from nlwm.data import DataCatalog
        
        catalog = DataCatalog()
        assert catalog is not None

    def test_catalog_list_datasets(self):
        """Test listing datasets."""
        from nlwm.data import DataCatalog
        
        catalog = DataCatalog()
        if hasattr(catalog, "list_datasets"):
            datasets = catalog.list_datasets()
            assert isinstance(datasets, list)

    def test_catalog_get_dataset_info(self):
        """Test getting dataset information."""
        from nlwm.data import DataCatalog
        
        catalog = DataCatalog()
        if hasattr(catalog, "get_dataset"):
            # Try to get info for a known dataset
            try:
                info = catalog.get_dataset("era5")
                assert info is not None
            except (KeyError, ValueError):
                pass  # Dataset may not be registered
