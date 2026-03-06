"""Climate & Atmosphere module.

Computes climate indicators and projections including:
- Temperature indices (mean, extremes, heatwaves)
- Precipitation indices (totals, extremes, dry spells)
- Air quality indices
"""

from typing import Any

import numpy as np
import pandas as pd

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class ClimateAtmosphereModule(IndexModule):
    """
    Climate and atmosphere module.
    
    Computes climate indicators from baseline data and applies
    scenario deltas (KNMI'23) to project future conditions.
    
    Outputs
    -------
    - climate.t_mean: Mean temperature (°C)
    - climate.t_max: Maximum temperature (°C)
    - climate.t_min: Minimum temperature (°C)
    - climate.precip_annual: Annual precipitation (mm)
    - climate.heatwave_days: Heatwave days per year
    - climate.frost_days: Frost days per year
    - climate.drought_index: Drought index (SPI-based)
    - climate.aqi: Air quality index
    """
    
    name = "climate_atmosphere"
    version = "0.1.0"
    dependencies = []  # No dependencies - this is a forcing module
    outputs = [
        "climate.t_mean",
        "climate.t_max",
        "climate.t_min",
        "climate.precip_annual",
        "climate.precip_summer",
        "climate.precip_winter",
        "climate.heatwave_days",
        "climate.frost_days",
        "climate.tropical_nights",
        "climate.drought_index",
        "climate.aqi",
    ]
    
    # KNMI'23 deltas (illustrative defaults)
    KNMI23_DELTAS = {
        ("GL", 2050): {"delta_t": 1.0, "precip_summer": 0.95, "precip_winter": 1.03},
        ("GL", 2100): {"delta_t": 1.2, "precip_summer": 0.90, "precip_winter": 1.05},
        ("GH", 2050): {"delta_t": 1.4, "precip_summer": 0.90, "precip_winter": 1.05},
        ("GH", 2100): {"delta_t": 2.0, "precip_summer": 0.85, "precip_winter": 1.10},
        ("WL", 2050): {"delta_t": 1.8, "precip_summer": 0.85, "precip_winter": 1.08},
        ("WL", 2100): {"delta_t": 2.8, "precip_summer": 0.75, "precip_winter": 1.15},
        ("WH", 2050): {"delta_t": 2.2, "precip_summer": 0.80, "precip_winter": 1.12},
        ("WH", 2100): {"delta_t": 4.0, "precip_summer": 0.65, "precip_winter": 1.25},
    }
    
    # Baseline values (1991-2020 NL averages)
    BASELINE = {
        "t_mean": 10.5,  # °C
        "t_max_summer": 22.0,  # °C
        "t_min_winter": 0.5,  # °C
        "precip_annual": 850,  # mm
        "precip_summer": 225,  # mm
        "precip_winter": 220,  # mm
        "heatwave_days": 8,  # days
        "frost_days": 55,  # days
        "tropical_nights": 2,  # days
    }
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute climate indicators for the given year.
        
        Parameters
        ----------
        state : State
            Current model state
        year : int
            Simulation year
        scenario : dict
            Scenario parameters including:
            - knmi_scenario: KNMI'23 scenario (GL/GH/WL/WH)
            - horizon: Target year (2050/2100)
            
        Returns
        -------
        State
            Updated state with climate indicators
        """
        # Get scenario parameters
        knmi_scenario = scenario.get("knmi_scenario", "GL")
        horizon = scenario.get("horizon", 2050)
        
        # Interpolate deltas for current year
        deltas = self._interpolate_deltas(year, knmi_scenario, horizon)
        
        # Compute temperature indicators
        t_mean = self.BASELINE["t_mean"] + deltas["delta_t"]
        t_max_summer = self.BASELINE["t_max_summer"] + deltas["delta_t"] * 1.1  # Higher increase in summer
        t_min_winter = self.BASELINE["t_min_winter"] + deltas["delta_t"] * 0.9
        
        # Compute precipitation indicators
        precip_summer = self.BASELINE["precip_summer"] * deltas["precip_summer"]
        precip_winter = self.BASELINE["precip_winter"] * deltas["precip_winter"]
        precip_annual = precip_summer + precip_winter + 400  # Spring + autumn
        
        # Compute extreme indices
        heatwave_days = self._compute_heatwave_days(deltas["delta_t"])
        frost_days = self._compute_frost_days(deltas["delta_t"])
        tropical_nights = self._compute_tropical_nights(deltas["delta_t"])
        
        # Compute drought index (simplified SPI-like)
        drought_index = self._compute_drought_index(
            precip_summer,
            self.BASELINE["precip_summer"],
        )
        
        # Air quality (simplified - assume slight improvement over time)
        aqi = self._compute_aqi(year)
        
        # Store in state
        state.ts["climate.year"] = year
        state.ts["climate.t_mean"] = t_mean
        state.ts["climate.t_max_summer"] = t_max_summer
        state.ts["climate.t_min_winter"] = t_min_winter
        state.ts["climate.precip_annual"] = precip_annual
        state.ts["climate.precip_summer"] = precip_summer
        state.ts["climate.precip_winter"] = precip_winter
        state.ts["climate.heatwave_days"] = heatwave_days
        state.ts["climate.frost_days"] = frost_days
        state.ts["climate.tropical_nights"] = tropical_nights
        state.ts["climate.drought_index"] = drought_index
        state.ts["climate.aqi"] = aqi
        state.ts["climate.delta_t"] = deltas["delta_t"]
        
        return state
    
    def _interpolate_deltas(
        self,
        year: int,
        scenario: str,
        horizon: int,
    ) -> dict[str, float]:
        """Interpolate deltas for intermediate years."""
        baseline_year = 2005  # KNMI'23 baseline
        
        if year <= baseline_year:
            return {"delta_t": 0.0, "precip_summer": 1.0, "precip_winter": 1.0}
        
        # Get 2050 and 2100 deltas
        key_2050 = (scenario, 2050)
        key_2100 = (scenario, 2100)
        
        deltas_2050 = self.KNMI23_DELTAS.get(key_2050, {"delta_t": 1.0, "precip_summer": 0.95, "precip_winter": 1.05})
        deltas_2100 = self.KNMI23_DELTAS.get(key_2100, {"delta_t": 2.0, "precip_summer": 0.85, "precip_winter": 1.10})
        
        # Linear interpolation
        if year <= 2050:
            frac = (year - baseline_year) / (2050 - baseline_year)
            return {
                "delta_t": deltas_2050["delta_t"] * frac,
                "precip_summer": 1.0 + (deltas_2050["precip_summer"] - 1.0) * frac,
                "precip_winter": 1.0 + (deltas_2050["precip_winter"] - 1.0) * frac,
            }
        else:
            frac = (year - 2050) / (2100 - 2050)
            return {
                "delta_t": deltas_2050["delta_t"] + (deltas_2100["delta_t"] - deltas_2050["delta_t"]) * frac,
                "precip_summer": deltas_2050["precip_summer"] + (deltas_2100["precip_summer"] - deltas_2050["precip_summer"]) * frac,
                "precip_winter": deltas_2050["precip_winter"] + (deltas_2100["precip_winter"] - deltas_2050["precip_winter"]) * frac,
            }
    
    def _compute_heatwave_days(self, delta_t: float) -> float:
        """Compute heatwave days based on temperature change."""
        # Exponential increase with warming
        baseline = self.BASELINE["heatwave_days"]
        return baseline * np.exp(0.3 * delta_t)
    
    def _compute_frost_days(self, delta_t: float) -> float:
        """Compute frost days based on temperature change."""
        # Linear decrease with warming
        baseline = self.BASELINE["frost_days"]
        return max(0, baseline - 5 * delta_t)
    
    def _compute_tropical_nights(self, delta_t: float) -> float:
        """Compute tropical nights (T_min > 20°C) based on temperature change."""
        baseline = self.BASELINE["tropical_nights"]
        return baseline * np.exp(0.5 * delta_t)
    
    def _compute_drought_index(
        self,
        precip_summer: float,
        baseline_precip: float,
    ) -> float:
        """Compute drought index (negative = drier)."""
        # Simplified SPI-like index
        return (precip_summer - baseline_precip) / (baseline_precip * 0.2)
    
    def _compute_aqi(self, year: int) -> float:
        """Compute air quality index (1-12 Dutch scale, lower = better)."""
        # Assume gradual improvement from 5 (2020) to 3 (2050)
        if year <= 2020:
            return 5.0
        elif year >= 2050:
            return 3.0
        else:
            return 5.0 - 2.0 * (year - 2020) / (2050 - 2020)


class ClimateAtmosphereGridModule(ClimateAtmosphereModule):
    """
    Gridded version of climate module.
    
    Produces spatially-resolved climate indicators on the NL grid.
    """
    
    name = "climate_atmosphere_grid"
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute gridded climate indicators.
        
        Falls back to national averages if no grid data available.
        """
        # First compute national averages
        state = super().step(state, year, scenario)
        
        # If grid data is available, compute spatial variations
        if "grid.nl_mask" in state.grid:
            # Placeholder for spatial variation
            # In production, would load ERA5/KNMI grid data
            pass
        
        return state
