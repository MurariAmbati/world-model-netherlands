"""State container for model simulation."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import geopandas as gpd
import pandas as pd
import xarray as xr


@dataclass
class State:
    """
    State container holding all model data.
    
    Attributes
    ----------
    ts : dict
        Time series data (indicator_id -> Series/DataFrame)
    grid : dict
        Grid/raster data (layer_id -> DataArray)
    vec : dict
        Vector data (layer_id -> GeoDataFrame)
    params : dict
        Runtime parameters
    year : int
        Current simulation year
    """
    
    ts: dict[str, pd.Series | pd.DataFrame] = field(default_factory=dict)
    grid: dict[str, xr.DataArray] = field(default_factory=dict)
    vec: dict[str, gpd.GeoDataFrame] = field(default_factory=dict)
    params: dict[str, Any] = field(default_factory=dict)
    year: int = 2020
    
    def get_indicator(self, indicator_id: str) -> pd.Series | None:
        """Get indicator time series."""
        return self.ts.get(indicator_id)
    
    def set_indicator(
        self,
        indicator_id: str,
        value: float | pd.Series,
        year: int | None = None,
    ) -> None:
        """
        Set indicator value.
        
        Parameters
        ----------
        indicator_id : str
            Indicator identifier
        value : float or Series
            Value to set
        year : int, optional
            Year to set (defaults to current year)
        """
        if year is None:
            year = self.year
        
        if indicator_id not in self.ts:
            self.ts[indicator_id] = pd.Series(dtype=float, name=indicator_id)
        
        if isinstance(value, (int, float)):
            self.ts[indicator_id].loc[year] = value
        else:
            self.ts[indicator_id] = value
    
    def get_grid(self, layer_id: str) -> xr.DataArray | None:
        """Get grid layer."""
        return self.grid.get(layer_id)
    
    def set_grid(self, layer_id: str, data: xr.DataArray) -> None:
        """Set grid layer."""
        self.grid[layer_id] = data
    
    def get_vector(self, layer_id: str) -> gpd.GeoDataFrame | None:
        """Get vector layer."""
        return self.vec.get(layer_id)
    
    def set_vector(self, layer_id: str, data: gpd.GeoDataFrame) -> None:
        """Set vector layer."""
        self.vec[layer_id] = data
    
    def get_param(self, key: str, default: Any = None) -> Any:
        """Get runtime parameter."""
        return self.params.get(key, default)
    
    def set_param(self, key: str, value: Any) -> None:
        """Set runtime parameter."""
        self.params[key] = value
    
    def advance_year(self) -> None:
        """Advance to next simulation year."""
        self.year += 1
    
    def to_dataframe(self) -> pd.DataFrame:
        """Convert all time series to single DataFrame."""
        if not self.ts:
            return pd.DataFrame()
        
        # Combine all series
        df = pd.DataFrame(self.ts)
        df.index.name = "year"
        return df
    
    def save(self, output_dir: Path) -> None:
        """Save state to disk."""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save time series
        if self.ts:
            df = self.to_dataframe()
            df.to_parquet(output_dir / "indicators.parquet")
            df.to_csv(output_dir / "indicators.csv")
        
        # Save grids
        for layer_id, data in self.grid.items():
            grid_dir = output_dir / "grids"
            grid_dir.mkdir(exist_ok=True)
            data.to_zarr(grid_dir / f"{layer_id}.zarr", mode="w")
        
        # Save vectors
        for layer_id, data in self.vec.items():
            vec_dir = output_dir / "vectors"
            vec_dir.mkdir(exist_ok=True)
            data.to_file(vec_dir / f"{layer_id}.gpkg", driver="GPKG")
    
    @classmethod
    def load(cls, input_dir: Path) -> "State":
        """Load state from disk."""
        state = cls()
        
        # Load time series
        indicators_path = input_dir / "indicators.parquet"
        if indicators_path.exists():
            df = pd.read_parquet(indicators_path)
            for col in df.columns:
                state.ts[col] = df[col]
        
        # Load grids
        grids_dir = input_dir / "grids"
        if grids_dir.exists():
            for zarr_path in grids_dir.glob("*.zarr"):
                layer_id = zarr_path.stem
                state.grid[layer_id] = xr.open_zarr(zarr_path)
        
        # Load vectors
        vec_dir = input_dir / "vectors"
        if vec_dir.exists():
            for gpkg_path in vec_dir.glob("*.gpkg"):
                layer_id = gpkg_path.stem
                state.vec[layer_id] = gpd.read_file(gpkg_path)
        
        return state
