"""
Data Loading and Management Module

Handles loading, caching, and accessing data from various sources:
- CBS StatLine
- KNMI
- PDOK
- Rijkswaterstaat
- RIVM
- BRO
"""

from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from pathlib import Path
import json


@dataclass
class DataSource:
    """Metadata for a data source."""
    name: str
    provider: str
    url: str
    format: str
    update_frequency: str
    license: str
    description: str = ""


# Registry of data sources
DATA_SOURCES = {
    # CBS
    "cbs_population": DataSource(
        name="CBS Population",
        provider="CBS",
        url="https://opendata.cbs.nl",
        format="JSON/CSV",
        update_frequency="Annual",
        license="CC-BY-4.0",
        description="Population statistics by municipality, age, gender"
    ),
    "cbs_energy": DataSource(
        name="CBS Energy Balance",
        provider="CBS",
        url="https://opendata.cbs.nl",
        format="JSON/CSV",
        update_frequency="Annual",
        license="CC-BY-4.0",
        description="National energy balance, supply and consumption"
    ),
    "cbs_agriculture": DataSource(
        name="CBS Agricultural Census",
        provider="CBS",
        url="https://opendata.cbs.nl",
        format="JSON/CSV",
        update_frequency="Annual",
        license="CC-BY-4.0",
        description="Farm counts, livestock, crop areas"
    ),
    
    # KNMI
    "knmi_daily": DataSource(
        name="KNMI Daily Weather",
        provider="KNMI",
        url="https://daggegevens.knmi.nl",
        format="CSV",
        update_frequency="Daily",
        license="Open",
        description="Daily weather observations from stations"
    ),
    "knmi23_scenarios": DataSource(
        name="KNMI'23 Climate Scenarios",
        provider="KNMI",
        url="https://www.knmi.nl/kennis-en-datacentrum/achtergrond/knmi-23-klimaatscenario-s",
        format="NetCDF",
        update_frequency="Decadal",
        license="Open",
        description="Climate projections GL, GH, WL, WH"
    ),
    
    # PDOK
    "bag": DataSource(
        name="BAG Buildings",
        provider="PDOK",
        url="https://www.pdok.nl/introductie/-/article/basisregistratie-adressen-en-gebouwen-bag-",
        format="GeoJSON/WFS",
        update_frequency="Monthly",
        license="CC0",
        description="All buildings and addresses in Netherlands"
    ),
    "ahn": DataSource(
        name="AHN Elevation",
        provider="PDOK",
        url="https://www.pdok.nl/introductie/-/article/actueel-hoogtebestand-nederland-ahn",
        format="GeoTIFF/WCS",
        update_frequency="5-yearly",
        license="CC0",
        description="High-resolution elevation model"
    ),
    
    # Water
    "rws_waterinfo": DataSource(
        name="Waterinfo",
        provider="Rijkswaterstaat",
        url="https://waterinfo.rws.nl",
        format="API/CSV",
        update_frequency="Real-time",
        license="Open",
        description="Water levels, discharge, quality"
    ),
    "liwo": DataSource(
        name="LIWO Flood Scenarios",
        provider="Rijkswaterstaat",
        url="https://www.liwo.nl",
        format="GeoJSON/WMS",
        update_frequency="As needed",
        license="Open",
        description="Flood scenario maps"
    ),
    
    # Emissions
    "nea_emissions": DataSource(
        name="NEa Emissions Registry",
        provider="NEa",
        url="https://www.emissieautoriteit.nl",
        format="Excel/CSV",
        update_frequency="Annual",
        license="Open",
        description="Industrial CO2 emissions under EU ETS"
    ),
    "rivm_emissions": DataSource(
        name="RIVM Emissions",
        provider="RIVM",
        url="https://www.emissieregistratie.nl",
        format="CSV/API",
        update_frequency="Annual",
        license="Open",
        description="National emission inventory"
    ),
}


@dataclass
class DataCache:
    """In-memory cache for loaded data."""
    cache: Dict[str, Any] = field(default_factory=dict)
    
    def get(self, key: str) -> Optional[Any]:
        return self.cache.get(key)
    
    def set(self, key: str, value: Any) -> None:
        self.cache[key] = value
    
    def clear(self) -> None:
        self.cache.clear()


class DataLoader:
    """Load and manage data from various sources."""
    
    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path("data")
        self.cache = DataCache()
        
    def list_sources(self) -> List[str]:
        """List available data sources."""
        return list(DATA_SOURCES.keys())
    
    def get_source_info(self, source: str) -> Optional[DataSource]:
        """Get metadata about a data source."""
        return DATA_SOURCES.get(source)
    
    def load_json(self, filepath: Path) -> Dict[str, Any]:
        """Load JSON data file."""
        with open(filepath) as f:
            return json.load(f)
    
    def load_csv(self, filepath: Path) -> List[Dict[str, Any]]:
        """Load CSV data file."""
        import csv
        with open(filepath) as f:
            reader = csv.DictReader(f)
            return list(reader)
    
    def load_timeseries(
        self, 
        source: str, 
        variable: str, 
        start_year: int, 
        end_year: int
    ) -> Dict[int, float]:
        """Load time series data for a variable."""
        cache_key = f"{source}_{variable}_{start_year}_{end_year}"
        
        if cached := self.cache.get(cache_key):
            return cached
        
        # Placeholder - would load from actual data sources
        # Return synthetic data for now
        data = {
            year: 0.0 for year in range(start_year, end_year + 1)
        }
        
        self.cache.set(cache_key, data)
        return data
    
    def load_spatial(
        self,
        source: str,
        layer: str,
        bbox: Optional[tuple] = None
    ) -> Dict[str, Any]:
        """Load spatial data (GeoJSON)."""
        # Netherlands bounding box default
        if bbox is None:
            bbox = (3.37, 50.75, 7.21, 53.47)
        
        cache_key = f"{source}_{layer}_{bbox}"
        
        if cached := self.cache.get(cache_key):
            return cached
        
        # Placeholder - would load from WFS/GeoJSON
        data = {
            "type": "FeatureCollection",
            "features": []
        }
        
        self.cache.set(cache_key, data)
        return data


class DataRegistry:
    """Registry mapping module variables to data sources."""
    
    VARIABLE_SOURCES = {
        # Climate
        "temperature_mean": ("knmi_daily", "TG"),
        "precipitation_sum": ("knmi_daily", "RH"),
        "temperature_scenario": ("knmi23_scenarios", "tas"),
        
        # Population
        "total_population": ("cbs_population", "bevolking"),
        "population_by_age": ("cbs_population", "leeftijd"),
        
        # Energy
        "electricity_production": ("cbs_energy", "elektriciteit_productie"),
        "gas_consumption": ("cbs_energy", "aardgas_verbruik"),
        
        # Agriculture
        "dairy_cattle": ("cbs_agriculture", "rundvee_melk"),
        "arable_area": ("cbs_agriculture", "akkerbouw_oppervlakte"),
        
        # Water
        "lobith_discharge": ("rws_waterinfo", "Q_LOBITH"),
        "sea_level_ijmuiden": ("rws_waterinfo", "WATHTE_IJMD"),
        
        # Emissions
        "co2_industry": ("nea_emissions", "CO2_verified"),
        "nh3_total": ("rivm_emissions", "NH3"),
    }
    
    @classmethod
    def get_source(cls, variable: str) -> Optional[tuple]:
        """Get the data source for a variable."""
        return cls.VARIABLE_SOURCES.get(variable)
    
    @classmethod
    def list_variables(cls) -> List[str]:
        """List all registered variables."""
        return list(cls.VARIABLE_SOURCES.keys())
