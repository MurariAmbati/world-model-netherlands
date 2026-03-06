"""
Climate & Atmosphere Module

Sub-modules:
- Atmosphere & Weather: Baseline climate, temperature, precipitation, wind
- Extreme Events: Heatwaves, heavy rainfall, storms, drought
- Air Quality: NO2, PM2.5, PM10, O3 concentrations

Data Sources:
- ERA5 / ERA5-Land reanalysis
- KNMI'23 climate scenarios (RACMO)
- CAMS European air quality reanalyses
- World Bank Climate Knowledge Portal

Open-source model references:
- LOTOS-EUROS (chemical transport model)
"""

from typing import Dict, Any, List
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class AtmosphereWeather(SubModule):
    """
    Atmosphere & Weather sub-module.
    
    Computes baseline climate variables and changes under scenarios.
    Uses KNMI'23 scenario multipliers applied to ERA5 baseline.
    """
    
    def __init__(self):
        super().__init__("atmosphere_weather", "climate_atmosphere")
        
        # KNMI'23 scenario parameters (approximate)
        # Format: {scenario: {variable: {2050: delta, 2100: delta}}}
        self.knmi23_deltas = {
            "GL": {  # Low warming
                "temperature": {"2050": 1.0, "2100": 1.5},
                "precipitation_winter": {"2050": 0.04, "2100": 0.06},
                "precipitation_summer": {"2050": -0.05, "2100": -0.08},
            },
            "GH": {  # High warming, dry
                "temperature": {"2050": 1.4, "2100": 2.3},
                "precipitation_winter": {"2050": 0.06, "2100": 0.10},
                "precipitation_summer": {"2050": -0.12, "2100": -0.20},
            },
            "WL": {  # Low warming, wet
                "temperature": {"2050": 1.0, "2100": 1.5},
                "precipitation_winter": {"2050": 0.06, "2100": 0.10},
                "precipitation_summer": {"2050": 0.03, "2100": 0.05},
            },
            "WH": {  # High warming, wet
                "temperature": {"2050": 1.4, "2100": 2.3},
                "precipitation_winter": {"2050": 0.10, "2100": 0.18},
                "precipitation_summer": {"2050": 0.05, "2100": 0.08},
            }
        }
        
        # Baseline values (1991-2020 average for NL)
        self.baseline = {
            "temperature_mean": 10.5,  # °C
            "temperature_summer": 17.5,  # °C
            "temperature_winter": 4.0,   # °C
            "precipitation_annual": 850,  # mm
            "wind_speed_mean": 4.5,  # m/s
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute atmosphere/weather variables for current timestep."""
        
        year = world_state.current_year
        scenario = world_state.climate_scenario
        
        # Interpolate delta based on year
        if year <= 2024:
            factor = 0.0
        elif year <= 2050:
            factor = (year - 2024) / (2050 - 2024)
            delta_t = self.knmi23_deltas.get(scenario, {}).get("temperature", {}).get("2050", 1.0)
        else:
            factor = (year - 2050) / (2100 - 2050)
            delta_t_2050 = self.knmi23_deltas.get(scenario, {}).get("temperature", {}).get("2050", 1.0)
            delta_t_2100 = self.knmi23_deltas.get(scenario, {}).get("temperature", {}).get("2100", 2.0)
            delta_t = delta_t_2050 + factor * (delta_t_2100 - delta_t_2050)
        
        # Compute current climate
        temp_mean = self.baseline["temperature_mean"] + delta_t * factor
        
        return {
            "temperature_mean": temp_mean,
            "temperature_delta": delta_t * factor,
            "precipitation_annual": self.baseline["precipitation_annual"],  # TODO: apply scenario
            "wind_speed_mean": self.baseline["wind_speed_mean"],
            "heating_degree_days": max(0, (18 - temp_mean) * 365 * 0.7),
            "cooling_degree_days": max(0, (temp_mean - 18) * 365 * 0.3),
        }


class ExtremeEvents(SubModule):
    """
    Extreme Events sub-module.
    
    Computes indices for:
    - Heatwaves (tropical days, tropical nights)
    - Heavy precipitation events
    - Drought severity
    - Storm intensity
    """
    
    def __init__(self):
        super().__init__("extreme_events", "climate_atmosphere")
        
        # Baseline extreme event frequencies (1991-2020)
        self.baseline = {
            "tropical_days": 5,        # Days > 30°C
            "tropical_nights": 1,      # Nights > 20°C
            "frost_days": 45,          # Days < 0°C
            "heavy_rain_days": 8,      # Days > 20mm
            "drought_days": 30,        # Potential drought days
            "storm_days": 5,           # Days with gusts > 75 km/h
        }
        
        # Scaling factors per °C warming
        self.scaling_per_degree = {
            "tropical_days": 3.0,      # +3 days per °C
            "tropical_nights": 1.5,    # +1.5 nights per °C
            "frost_days": -5.0,        # -5 days per °C
            "heavy_rain_days": 1.0,    # +1 day per °C
            "drought_days": 4.0,       # +4 days per °C (in dry scenarios)
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute extreme event indices."""
        
        # Get temperature delta from atmosphere module
        temp_delta = module_state.get("temperature_delta", 0)
        scenario = world_state.climate_scenario
        
        # Compute extreme indices
        tropical_days = max(0, self.baseline["tropical_days"] + 
                          temp_delta * self.scaling_per_degree["tropical_days"])
        tropical_nights = max(0, self.baseline["tropical_nights"] + 
                            temp_delta * self.scaling_per_degree["tropical_nights"])
        frost_days = max(0, self.baseline["frost_days"] + 
                        temp_delta * self.scaling_per_degree["frost_days"])
        
        # Heavy rain increases in all scenarios
        heavy_rain = self.baseline["heavy_rain_days"] + temp_delta * self.scaling_per_degree["heavy_rain_days"]
        
        # Drought depends on scenario (G = dry, W = wet)
        drought_multiplier = 1.5 if scenario.startswith("G") else 0.8
        drought_days = self.baseline["drought_days"] + temp_delta * self.scaling_per_degree["drought_days"] * drought_multiplier
        
        # Heatwave index (composite)
        heatwave_index = (tropical_days / 30 + tropical_nights / 10) / 2
        
        return {
            "tropical_days": tropical_days,
            "tropical_nights": tropical_nights,
            "frost_days": frost_days,
            "heavy_rain_days": heavy_rain,
            "drought_days": drought_days,
            "heatwave_index": min(1.0, heatwave_index),
            "drought_index": min(1.0, drought_days / 60),
            "extreme_rain_index": min(1.0, heavy_rain / 15),
        }


class AirQuality(SubModule):
    """
    Air Quality sub-module.
    
    Computes concentrations of:
    - NO2 (nitrogen dioxide)
    - PM2.5 (fine particulate matter)
    - PM10 (coarse particulate matter)
    - O3 (ozone)
    
    Based on emissions from transport, industry, agriculture
    and meteorological dispersion conditions.
    """
    
    def __init__(self):
        super().__init__("air_quality", "climate_atmosphere")
        
        # Baseline concentrations (μg/m³, 2020 NL averages)
        self.baseline = {
            "no2_urban": 25.0,
            "no2_rural": 12.0,
            "pm25_urban": 12.0,
            "pm25_rural": 9.0,
            "pm10_urban": 20.0,
            "pm10_rural": 16.0,
            "o3_summer": 80.0,  # Peak season
        }
        
        # WHO guideline values (2021)
        self.who_guidelines = {
            "no2": 10.0,
            "pm25": 5.0,
            "pm10": 15.0,
            "o3": 100.0,  # 8-hour mean
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute air quality indices."""
        
        year = world_state.current_year
        
        # Assume gradual improvement due to policy (simplified)
        improvement_rate = 0.02  # 2% per year reduction
        years_since_base = year - 2020
        improvement_factor = max(0.3, 1 - improvement_rate * years_since_base)
        
        # Get emissions from other modules (if available)
        # For now, use simple time-based improvement
        
        no2_urban = self.baseline["no2_urban"] * improvement_factor
        pm25_urban = self.baseline["pm25_urban"] * improvement_factor
        
        # Compute air quality index (0-1, higher = worse)
        aqi_no2 = min(1.0, no2_urban / self.who_guidelines["no2"] / 3)
        aqi_pm25 = min(1.0, pm25_urban / self.who_guidelines["pm25"] / 3)
        
        return {
            "no2_urban": no2_urban,
            "no2_rural": self.baseline["no2_rural"] * improvement_factor,
            "pm25_urban": pm25_urban,
            "pm25_rural": self.baseline["pm25_rural"] * improvement_factor,
            "pm10_urban": self.baseline["pm10_urban"] * improvement_factor,
            "o3_summer": self.baseline["o3_summer"],  # O3 may increase with heat
            "air_quality_index": (aqi_no2 + aqi_pm25) / 2,
            "exceedance_no2": no2_urban > self.who_guidelines["no2"],
            "exceedance_pm25": pm25_urban > self.who_guidelines["pm25"],
        }


class ClimateAtmosphereModule(BaseModule):
    """
    Climate & Atmosphere Module
    
    Integrates:
    - Atmosphere & Weather
    - Extreme Events
    - Air Quality
    
    Outputs feed into: Water, Health, Agriculture, Energy, Built Environment
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("climate_atmosphere", config)
        
        # No dependencies - this is a driving module
        self.dependencies = []
        
        # Sub-modules
        self.atmosphere = AtmosphereWeather()
        self.extremes = ExtremeEvents()
        self.air_quality = AirQuality()
        
        # Outputs provided to other modules
        self.outputs = [
            "temperature_mean", "temperature_delta",
            "precipitation_annual", "wind_speed_mean",
            "heating_degree_days", "cooling_degree_days",
            "tropical_days", "tropical_nights", "frost_days",
            "heatwave_index", "drought_index", "extreme_rain_index",
            "no2_urban", "pm25_urban", "air_quality_index",
        ]
        
    def initialize(self, state: WorldState) -> None:
        """Initialize climate module with baseline data."""
        
        module_state = state.climate_atmosphere
        
        # Set baseline values
        module_state.set("temperature_mean", 10.5)
        module_state.set("temperature_delta", 0.0)
        module_state.set("precipitation_annual", 850)
        module_state.set("heatwave_index", 0.1)
        module_state.set("drought_index", 0.2)
        module_state.set("air_quality_index", 0.4)
        
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        """Advance climate module by one timestep."""
        
        module_state = state.climate_atmosphere
        
        # Compute atmosphere/weather
        atm_results = self.atmosphere.compute(module_state, state)
        for k, v in atm_results.items():
            module_state.set(k, v)
        
        # Compute extremes
        ext_results = self.extremes.compute(module_state, state)
        for k, v in ext_results.items():
            module_state.set(k, v)
        
        # Compute air quality
        aq_results = self.air_quality.compute(module_state, state)
        for k, v in aq_results.items():
            module_state.set(k, v)
        
        # Record time series
        module_state.record("temperature_mean", module_state.get("temperature_mean"))
        module_state.record("heatwave_index", module_state.get("heatwave_index"))
        
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        """Return module outputs."""
        module_state = state.climate_atmosphere
        return {key: module_state.get(key) for key in self.outputs}
