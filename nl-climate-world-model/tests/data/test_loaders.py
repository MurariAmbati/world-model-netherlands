"""Tests for data loaders (new: BAG, NDW, RIVM, WUR).

These tests verify that the loader functions are importable and
have correct signatures. They do NOT require real data files.
"""
from __future__ import annotations

import importlib
import inspect

import pytest


LOADER_MODULES = [
    "nlwm.data.loaders.bag",
    "nlwm.data.loaders.ndw",
    "nlwm.data.loaders.rivm",
    "nlwm.data.loaders.wur",
]


@pytest.mark.parametrize("module_name", LOADER_MODULES)
class TestLoaderImports:
    def test_module_importable(self, module_name):
        mod = importlib.import_module(module_name)
        assert mod is not None

    def test_has_parquet_loader(self, module_name):
        mod = importlib.import_module(module_name)
        short = module_name.rsplit(".", 1)[-1]
        fn_name = f"load_{short}_parquet"
        assert hasattr(mod, fn_name), f"{module_name} missing {fn_name}"

    def test_has_csv_loader(self, module_name):
        mod = importlib.import_module(module_name)
        short = module_name.rsplit(".", 1)[-1]
        fn_name = f"load_{short}_csv"
        assert hasattr(mod, fn_name), f"{module_name} missing {fn_name}"


class TestBAGLoaderFunctions:
    def test_building_age_distribution_sig(self):
        from nlwm.data.loaders.bag import compute_building_age_distribution
        sig = inspect.signature(compute_building_age_distribution)
        assert "df" in sig.parameters

    def test_energy_label_distribution_sig(self):
        from nlwm.data.loaders.bag import compute_energy_label_distribution
        sig = inspect.signature(compute_energy_label_distribution)
        assert "df" in sig.parameters


class TestNDWLoaderFunctions:
    def test_congestion_hours_sig(self):
        from nlwm.data.loaders.ndw import compute_congestion_hours
        sig = inspect.signature(compute_congestion_hours)
        assert "df" in sig.parameters

    def test_disruption_days_sig(self):
        from nlwm.data.loaders.ndw import compute_weather_disruption_days
        sig = inspect.signature(compute_weather_disruption_days)
        assert "df" in sig.parameters


class TestRIVMLoaderFunctions:
    def test_heat_mortality_sig(self):
        from nlwm.data.loaders.rivm import compute_heat_mortality
        sig = inspect.signature(compute_heat_mortality)
        assert "mortality_df" in sig.parameters
        assert "temperature_df" in sig.parameters

    def test_vector_disease_risk_sig(self):
        from nlwm.data.loaders.rivm import compute_vector_disease_risk
        sig = inspect.signature(compute_vector_disease_risk)
        assert "temperature_df" in sig.parameters


class TestWURLoaderFunctions:
    def test_yield_anomaly_sig(self):
        from nlwm.data.loaders.wur import compute_yield_anomaly
        sig = inspect.signature(compute_yield_anomaly)
        assert "df" in sig.parameters

    def test_livestock_emissions_sig(self):
        from nlwm.data.loaders.wur import compute_livestock_emissions
        sig = inspect.signature(compute_livestock_emissions)
        assert "df" in sig.parameters
