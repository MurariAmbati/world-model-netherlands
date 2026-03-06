"""Energy module.

Computes energy system indicators including:
- Energy demand (heating/cooling)
- Renewable generation
- Grid reliability
- Emissions
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class EnergyModule(IndexModule):
    """
    Energy system module.
    
    Computes energy indicators based on climate conditions
    and energy transition scenarios.
    
    Outputs
    -------
    - energy.heating_demand_pj: Heating demand (PJ)
    - energy.cooling_demand_pj: Cooling demand (PJ)
    - energy.renewable_share: Renewable energy share (0-1)
    - energy.emissions_mt_co2: Energy emissions (Mt CO2)
    - energy.grid_reliability: Grid reliability index (0-1)
    """
    
    name = "energy"
    version = "0.1.0"
    dependencies = ["climate_atmosphere"]
    outputs = [
        "energy.heating_demand_pj",
        "energy.cooling_demand_pj",
        "energy.electricity_demand_pj",
        "energy.renewable_share",
        "energy.solar_generation_pj",
        "energy.wind_generation_pj",
        "energy.emissions_mt_co2",
        "energy.grid_reliability",
        "energy.peak_demand_gw",
    ]
    
    # Baseline values (2024)
    BASELINE = {
        "heating_demand_pj": 400,  # PJ/year
        "cooling_demand_pj": 15,  # PJ/year
        "electricity_demand_pj": 450,  # PJ/year
        "renewable_share": 0.35,  # 35%
        "emissions_mt_co2": 45,  # Mt CO2/year
    }
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute energy indicators for the given year.
        
        Parameters
        ----------
        state : State
            Current model state
        year : int
            Simulation year
        scenario : dict
            Scenario parameters
            
        Returns
        -------
        State
            Updated state with energy indicators
        """
        # Get climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        frost_days = state.ts.get("climate.frost_days", 55)
        heatwave_days = state.ts.get("climate.heatwave_days", 8)
        
        # Get scenario parameters
        transition_speed = scenario.get("energy_transition_speed", 1.0)
        carbon_price = scenario.get("carbon_price_eur", 80)
        
        # Compute heating demand (decreases with warming)
        heating_demand = self._compute_heating_demand(delta_t, frost_days)
        
        # Compute cooling demand (increases with warming)
        cooling_demand = self._compute_cooling_demand(delta_t, heatwave_days)
        
        # Electricity demand (includes electrification)
        electricity_demand = self._compute_electricity_demand(
            year, heating_demand, cooling_demand, transition_speed
        )
        
        # Renewable share
        renewable_share = self._compute_renewable_share(year, transition_speed)
        
        # Generation breakdown
        solar_gen = self._compute_solar_generation(year, renewable_share)
        wind_gen = self._compute_wind_generation(year, renewable_share)
        
        # Emissions
        emissions = self._compute_emissions(
            electricity_demand, renewable_share, heating_demand, year
        )
        
        # Grid reliability
        grid_reliability = self._compute_grid_reliability(
            renewable_share, heatwave_days, year
        )
        
        # Peak demand
        peak_demand = self._compute_peak_demand(
            heating_demand, cooling_demand, year
        )
        
        # Store in state
        state.ts["energy.heating_demand_pj"] = heating_demand
        state.ts["energy.cooling_demand_pj"] = cooling_demand
        state.ts["energy.electricity_demand_pj"] = electricity_demand
        state.ts["energy.renewable_share"] = renewable_share
        state.ts["energy.solar_generation_pj"] = solar_gen
        state.ts["energy.wind_generation_pj"] = wind_gen
        state.ts["energy.emissions_mt_co2"] = emissions
        state.ts["energy.grid_reliability"] = grid_reliability
        state.ts["energy.peak_demand_gw"] = peak_demand
        
        return state
    
    def _compute_heating_demand(
        self,
        delta_t: float,
        frost_days: float,
    ) -> float:
        """Compute heating demand."""
        baseline = self.BASELINE["heating_demand_pj"]
        
        # 3% reduction per °C warming
        temp_effect = -0.03 * delta_t * baseline
        
        # Frost days effect
        frost_ratio = frost_days / 55
        frost_effect = (frost_ratio - 1) * 0.1 * baseline
        
        return max(100, baseline + temp_effect + frost_effect)
    
    def _compute_cooling_demand(
        self,
        delta_t: float,
        heatwave_days: float,
    ) -> float:
        """Compute cooling demand."""
        baseline = self.BASELINE["cooling_demand_pj"]
        
        # 8% increase per °C warming
        temp_effect = 0.08 * delta_t * baseline
        
        # Heatwave effect
        hw_ratio = heatwave_days / 8
        hw_effect = (hw_ratio - 1) * 0.2 * baseline
        
        return baseline + temp_effect + hw_effect
    
    def _compute_electricity_demand(
        self,
        year: int,
        heating: float,
        cooling: float,
        transition_speed: float,
    ) -> float:
        """Compute electricity demand with electrification."""
        baseline = self.BASELINE["electricity_demand_pj"]
        
        # Electrification of heating and transport
        years_since_2024 = max(0, year - 2024)
        electrification_rate = 0.02 * transition_speed  # 2% per year
        electrification = min(0.6, electrification_rate * years_since_2024)
        
        # Additional electricity from heating electrification
        heating_electric = heating * electrification * 0.3  # Heat pump COP ~3
        
        # Cooling is already electric
        
        return baseline + heating_electric + cooling
    
    def _compute_renewable_share(
        self,
        year: int,
        transition_speed: float,
    ) -> float:
        """Compute renewable energy share."""
        baseline = self.BASELINE["renewable_share"]
        
        years_since_2024 = max(0, year - 2024)
        
        # Logistic growth towards 100%
        k = 0.1 * transition_speed
        L = 1.0  # Maximum share
        
        share = baseline + (L - baseline) * (1 - np.exp(-k * years_since_2024))
        
        return min(1.0, share)
    
    def _compute_solar_generation(
        self,
        year: int,
        renewable_share: float,
    ) -> float:
        """Compute solar generation."""
        # Solar grows from 20% to 50% of renewables
        years = max(0, year - 2024)
        solar_fraction = 0.2 + 0.3 * min(1, years / 30)
        
        total_renewable_pj = self.BASELINE["electricity_demand_pj"] * renewable_share
        
        return total_renewable_pj * solar_fraction
    
    def _compute_wind_generation(
        self,
        year: int,
        renewable_share: float,
    ) -> float:
        """Compute wind generation."""
        # Wind grows from 60% to 45% of renewables (as solar grows)
        years = max(0, year - 2024)
        wind_fraction = 0.6 - 0.15 * min(1, years / 30)
        
        total_renewable_pj = self.BASELINE["electricity_demand_pj"] * renewable_share
        
        return total_renewable_pj * wind_fraction
    
    def _compute_emissions(
        self,
        electricity_demand: float,
        renewable_share: float,
        heating_demand: float,
        year: int,
    ) -> float:
        """Compute energy sector emissions."""
        baseline = self.BASELINE["emissions_mt_co2"]
        
        # Electricity emissions decrease with renewable share
        fossil_share = 1 - renewable_share
        electricity_emissions = baseline * 0.5 * fossil_share
        
        # Heating emissions (natural gas phase-out)
        years = max(0, year - 2024)
        heating_fossil_share = max(0.2, 1 - 0.03 * years)
        heating_emissions = baseline * 0.5 * heating_fossil_share
        
        return electricity_emissions + heating_emissions
    
    def _compute_grid_reliability(
        self,
        renewable_share: float,
        heatwave_days: float,
        year: int,
    ) -> float:
        """Compute grid reliability index."""
        baseline = 0.999  # 99.9% reliability
        
        # High renewables need more flexibility
        variability_penalty = 0.001 * max(0, renewable_share - 0.5)
        
        # Heatwaves stress the grid
        heatwave_penalty = 0.0001 * heatwave_days
        
        # Storage and flexibility improve over time
        years = max(0, year - 2024)
        improvement = 0.0001 * years
        
        return min(1.0, baseline - variability_penalty - heatwave_penalty + improvement)
    
    def _compute_peak_demand(
        self,
        heating: float,
        cooling: float,
        year: int,
    ) -> float:
        """Compute peak electricity demand (GW)."""
        # Peak is about 20 GW in 2024
        baseline_peak = 20
        
        # Electrification increases peak
        years = max(0, year - 2024)
        electrification_growth = 0.3 * years  # GW per year
        
        # Cooling increases summer peak
        cooling_peak = cooling * 0.5  # GW equivalent
        
        return baseline_peak + electrification_growth + cooling_peak
