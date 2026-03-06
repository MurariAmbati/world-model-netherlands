"""Water & Delta module.

Computes water-related indicators including:
- Sea level rise and flood risk
- Groundwater levels
- River discharge and drought
- Coastal and fluvial flood exposure
"""

from typing import Any

import numpy as np
import pandas as pd

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class WaterDeltaModule(IndexModule):
    """
    Water and delta module.
    
    Computes water indicators based on climate forcings and
    scenario parameters. Covers:
    - Sea level rise (relative to NAP)
    - Groundwater levels and drought
    - River discharge patterns
    - Flood and drought risk indices
    
    Outputs
    -------
    - water.sea_level_rise_cm: Cumulative SLR (cm)
    - water.groundwater_summer: Summer groundwater level (m NAP)
    - water.groundwater_drought_days: Days below drought threshold
    - water.rhine_discharge_summer: Rhine discharge in summer (m³/s)
    - water.flood_risk_index: Composite flood risk (0-1)
    - water.drought_risk_index: Composite drought risk (0-1)
    """
    
    name = "water_delta"
    version = "0.1.0"
    dependencies = ["climate_atmosphere"]
    outputs = [
        "water.sea_level_rise_cm",
        "water.storm_surge_risk",
        "water.groundwater_summer",
        "water.groundwater_drought_days",
        "water.subsidence_rate_mm_yr",
        "water.rhine_discharge_summer",
        "water.meuse_discharge_summer",
        "water.flood_risk_index",
        "water.drought_risk_index",
        "water.salt_intrusion_km",
    ]
    
    # KNMI'23 sea level rise scenarios (cm relative to 1995-2014)
    SLR_SCENARIOS = {
        ("GL", 2050): 17,
        ("GL", 2100): 35,
        ("GH", 2050): 22,
        ("GH", 2100): 50,
        ("WL", 2050): 27,
        ("WL", 2100): 65,
        ("WH", 2050): 35,
        ("WH", 2100): 100,
    }
    
    # Baseline values
    BASELINE = {
        "groundwater_summer": -0.5,  # m NAP (typical polder)
        "groundwater_drought_days": 20,  # days/year
        "rhine_discharge_summer": 1500,  # m³/s at Lobith
        "meuse_discharge_summer": 150,  # m³/s
        "subsidence_rate": 5,  # mm/year (peat areas)
        "salt_intrusion": 25,  # km from coast
    }
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute water indicators for the given year.
        
        Parameters
        ----------
        state : State
            Current model state (must include climate outputs)
        year : int
            Simulation year
        scenario : dict
            Scenario parameters
            
        Returns
        -------
        State
            Updated state with water indicators
        """
        # Get climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        precip_summer = state.ts.get("climate.precip_summer", 225)
        drought_index = state.ts.get("climate.drought_index", 0.0)
        
        # Get scenario parameters
        knmi_scenario = scenario.get("knmi_scenario", "GL")
        horizon = scenario.get("horizon", 2050)
        
        # Policy levers
        flood_adaptation = scenario.get("flood_adaptation_investment", 1.0)
        groundwater_management = scenario.get("groundwater_management", 1.0)
        
        # Compute sea level rise
        slr_cm = self._compute_slr(year, knmi_scenario, horizon)
        
        # Compute storm surge risk (increases with SLR)
        storm_surge_risk = self._compute_storm_surge_risk(slr_cm, flood_adaptation)
        
        # Compute groundwater indicators
        groundwater_summer = self._compute_groundwater_summer(
            delta_t, drought_index, groundwater_management
        )
        groundwater_drought_days = self._compute_gw_drought_days(
            delta_t, drought_index
        )
        
        # Compute subsidence rate (increases with lower groundwater)
        subsidence_rate = self._compute_subsidence_rate(groundwater_summer)
        
        # Compute river discharge
        rhine_discharge = self._compute_rhine_discharge(delta_t, precip_summer)
        meuse_discharge = self._compute_meuse_discharge(delta_t, precip_summer)
        
        # Compute salt intrusion
        salt_intrusion = self._compute_salt_intrusion(slr_cm, rhine_discharge)
        
        # Compute risk indices
        flood_risk = self._compute_flood_risk_index(
            slr_cm, storm_surge_risk, flood_adaptation
        )
        drought_risk = self._compute_drought_risk_index(
            groundwater_drought_days, rhine_discharge
        )
        
        # Store in state
        state.ts["water.sea_level_rise_cm"] = slr_cm
        state.ts["water.storm_surge_risk"] = storm_surge_risk
        state.ts["water.groundwater_summer"] = groundwater_summer
        state.ts["water.groundwater_drought_days"] = groundwater_drought_days
        state.ts["water.subsidence_rate_mm_yr"] = subsidence_rate
        state.ts["water.rhine_discharge_summer"] = rhine_discharge
        state.ts["water.meuse_discharge_summer"] = meuse_discharge
        state.ts["water.flood_risk_index"] = flood_risk
        state.ts["water.drought_risk_index"] = drought_risk
        state.ts["water.salt_intrusion_km"] = salt_intrusion
        
        return state
    
    def _compute_slr(
        self,
        year: int,
        scenario: str,
        horizon: int,
    ) -> float:
        """Compute sea level rise for given year."""
        baseline_year = 2005
        
        if year <= baseline_year:
            return 0.0
        
        # Get scenario SLR values
        key_2050 = (scenario, 2050)
        key_2100 = (scenario, 2100)
        
        slr_2050 = self.SLR_SCENARIOS.get(key_2050, 20)
        slr_2100 = self.SLR_SCENARIOS.get(key_2100, 50)
        
        # Quadratic interpolation (acceleration)
        if year <= 2050:
            frac = (year - baseline_year) / (2050 - baseline_year)
            return slr_2050 * frac ** 1.2
        else:
            frac = (year - 2050) / (2100 - 2050)
            return slr_2050 + (slr_2100 - slr_2050) * frac ** 1.1
    
    def _compute_storm_surge_risk(
        self,
        slr_cm: float,
        adaptation: float,
    ) -> float:
        """Compute storm surge risk index (0-1)."""
        # Risk increases with SLR, decreases with adaptation
        base_risk = 0.1
        slr_effect = slr_cm * 0.005  # 0.5% increase per cm SLR
        adaptation_factor = 1.0 / adaptation  # Higher investment = lower risk
        
        return min(1.0, (base_risk + slr_effect) * adaptation_factor)
    
    def _compute_groundwater_summer(
        self,
        delta_t: float,
        drought_index: float,
        management: float,
    ) -> float:
        """Compute summer groundwater level (m NAP)."""
        baseline = self.BASELINE["groundwater_summer"]
        
        # Lower groundwater with higher temperatures and drought
        temp_effect = -0.05 * delta_t  # 5cm drop per °C
        drought_effect = 0.1 * drought_index  # Drought index effect
        management_effect = 0.05 * (management - 1.0)  # Management improves level
        
        return baseline + temp_effect + drought_effect + management_effect
    
    def _compute_gw_drought_days(
        self,
        delta_t: float,
        drought_index: float,
    ) -> float:
        """Compute groundwater drought days per year."""
        baseline = self.BASELINE["groundwater_drought_days"]
        
        # More drought days with warming and drier conditions
        temp_effect = 5 * delta_t
        drought_effect = -10 * drought_index  # Negative index = more drought
        
        return max(0, baseline + temp_effect + drought_effect)
    
    def _compute_subsidence_rate(
        self,
        groundwater_summer: float,
    ) -> float:
        """Compute land subsidence rate (mm/year)."""
        baseline = self.BASELINE["subsidence_rate"]
        
        # Lower groundwater = faster subsidence in peat areas
        # Baseline groundwater is -0.5m, each 10cm lower adds 2mm/yr
        gw_deviation = self.BASELINE["groundwater_summer"] - groundwater_summer
        subsidence = baseline + gw_deviation * 20  # 20mm per m lower
        
        return max(0, subsidence)
    
    def _compute_rhine_discharge(
        self,
        delta_t: float,
        precip_summer: float,
    ) -> float:
        """Compute Rhine summer discharge at Lobith (m³/s)."""
        baseline = self.BASELINE["rhine_discharge_summer"]
        
        # Lower discharge with warming (more evaporation) and less summer precip
        temp_effect = -50 * delta_t  # 50 m³/s reduction per °C
        precip_ratio = precip_summer / 225  # Relative to baseline
        
        return max(500, baseline * precip_ratio + temp_effect)
    
    def _compute_meuse_discharge(
        self,
        delta_t: float,
        precip_summer: float,
    ) -> float:
        """Compute Meuse summer discharge (m³/s)."""
        baseline = self.BASELINE["meuse_discharge_summer"]
        
        # Similar response to Rhine but more sensitive
        temp_effect = -10 * delta_t
        precip_ratio = precip_summer / 225
        
        return max(50, baseline * precip_ratio + temp_effect)
    
    def _compute_salt_intrusion(
        self,
        slr_cm: float,
        rhine_discharge: float,
    ) -> float:
        """Compute salt intrusion distance (km from coast)."""
        baseline = self.BASELINE["salt_intrusion"]
        
        # More intrusion with SLR and lower discharge
        slr_effect = 0.2 * slr_cm  # 0.2 km per cm SLR
        discharge_ratio = self.BASELINE["rhine_discharge_summer"] / rhine_discharge
        
        return baseline * discharge_ratio + slr_effect
    
    def _compute_flood_risk_index(
        self,
        slr_cm: float,
        storm_surge_risk: float,
        adaptation: float,
    ) -> float:
        """Compute composite flood risk index (0-1)."""
        # Combine SLR and storm surge effects
        slr_component = min(1.0, slr_cm / 100)  # Normalized to 1m
        surge_component = storm_surge_risk
        
        # Weighted average
        raw_risk = 0.6 * slr_component + 0.4 * surge_component
        
        # Apply adaptation factor
        return raw_risk / adaptation
    
    def _compute_drought_risk_index(
        self,
        gw_drought_days: float,
        rhine_discharge: float,
    ) -> float:
        """Compute composite drought risk index (0-1)."""
        # Groundwater component
        gw_component = min(1.0, gw_drought_days / 100)
        
        # River discharge component (low discharge = high risk)
        discharge_risk = max(0, 1 - rhine_discharge / self.BASELINE["rhine_discharge_summer"])
        
        # Weighted average
        return 0.5 * gw_component + 0.5 * discharge_risk
