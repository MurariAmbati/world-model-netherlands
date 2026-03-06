"""Health & Social module.

Computes health and social impact indicators including:
- Heat-related mortality and morbidity
- Air pollution health impacts
- Vector-borne disease risk
- Mental health and well-being indicators
"""

from typing import Any

import numpy as np

from nlwm.core.state import State
from nlwm.modules.base import IndexModule


class HealthSocialModule(IndexModule):
    """
    Health and social impacts module.
    
    Computes health indicators based on climate and air quality
    forcings, population demographics, and adaptation measures.
    
    Outputs
    -------
    - health.heat_mortality: Heat-attributable deaths
    - health.heat_morbidity: Heat-related hospital admissions
    - health.cold_mortality: Cold-attributable deaths
    - health.aq_mortality: Air pollution deaths
    - health.aq_dalys: Air pollution DALYs
    - health.vector_disease_risk: Vector-borne disease risk index
    - health.vulnerable_pop_share: Share of vulnerable population
    """
    
    name = "health_social"
    version = "0.1.0"
    dependencies = ["climate_atmosphere", "water_delta"]
    outputs = [
        "health.heat_mortality",
        "health.heat_morbidity",
        "health.cold_mortality",
        "health.net_temp_mortality",
        "health.aq_mortality",
        "health.aq_dalys",
        "health.vector_disease_risk",
        "health.flood_casualties",
        "health.drought_health_impact",
        "health.vulnerable_pop_share",
        "health.adaptation_effectiveness",
    ]
    
    # Population and baseline health parameters
    POPULATION = {
        "total": 17_800_000,  # 2024 NL population
        "elderly_65plus": 0.20,  # Share 65+
        "elderly_80plus": 0.05,  # Share 80+
        "growth_rate": 0.003,  # Annual growth rate
    }
    
    BASELINE_MORTALITY = {
        "heat_per_heatwave_day": 20,  # Excess deaths per heatwave day
        "cold_per_frost_day": 5,  # Excess deaths per frost day
        "aq_pm25_per_ug": 100,  # Deaths per µg/m³ PM2.5 annual average
        "baseline_annual": 170_000,  # Total annual deaths
    }
    
    # Response function parameters
    RESPONSE_PARAMS = {
        "heat_mortality_slope": 1.5,  # % increase per °C above threshold
        "cold_mortality_slope": -0.5,  # % decrease per °C warming
        "aq_mortality_slope": 6,  # % per 10 µg/m³ PM2.5
        "vector_disease_temp_threshold": 15,  # °C for vector activity
    }
    
    def step(
        self,
        state: State,
        year: int,
        scenario: dict[str, Any],
    ) -> State:
        """
        Compute health indicators for the given year.
        
        Parameters
        ----------
        state : State
            Current model state (must include climate and water outputs)
        year : int
            Simulation year
        scenario : dict
            Scenario parameters
            
        Returns
        -------
        State
            Updated state with health indicators
        """
        # Get climate inputs
        delta_t = state.ts.get("climate.delta_t", 0.0)
        heatwave_days = state.ts.get("climate.heatwave_days", 8)
        frost_days = state.ts.get("climate.frost_days", 55)
        tropical_nights = state.ts.get("climate.tropical_nights", 2)
        aqi = state.ts.get("climate.aqi", 5.0)
        t_mean = state.ts.get("climate.t_mean", 10.5)
        
        # Get water inputs
        flood_risk = state.ts.get("water.flood_risk_index", 0.1)
        drought_risk = state.ts.get("water.drought_risk_index", 0.1)
        
        # Get scenario parameters
        health_adaptation = scenario.get("health_adaptation", 1.0)
        heat_warning_system = scenario.get("heat_warning_system", True)
        
        # Compute population for year
        population = self._compute_population(year)
        elderly_share = self._compute_elderly_share(year)
        
        # Compute heat-related health impacts
        heat_mortality = self._compute_heat_mortality(
            heatwave_days,
            tropical_nights,
            population,
            elderly_share,
            health_adaptation,
            heat_warning_system,
        )
        heat_morbidity = self._compute_heat_morbidity(
            heatwave_days,
            population,
            elderly_share,
        )
        
        # Compute cold-related health impacts
        cold_mortality = self._compute_cold_mortality(
            frost_days,
            population,
            elderly_share,
        )
        
        # Net temperature mortality (heat increase - cold decrease)
        net_temp_mortality = heat_mortality - (
            self.BASELINE_MORTALITY["cold_per_frost_day"] * 55 - cold_mortality
        )
        
        # Compute air quality health impacts
        pm25_annual = self._aqi_to_pm25(aqi)
        aq_mortality = self._compute_aq_mortality(
            pm25_annual,
            population,
        )
        aq_dalys = self._compute_aq_dalys(
            pm25_annual,
            population,
        )
        
        # Compute vector-borne disease risk
        vector_risk = self._compute_vector_disease_risk(
            t_mean,
            delta_t,
        )
        
        # Compute flood-related casualties
        flood_casualties = self._compute_flood_casualties(
            flood_risk,
            population,
            health_adaptation,
        )
        
        # Compute drought health impacts
        drought_health = self._compute_drought_health_impact(
            drought_risk,
            population,
        )
        
        # Compute adaptation effectiveness
        adaptation_effectiveness = self._compute_adaptation_effectiveness(
            health_adaptation,
            year,
        )
        
        # Store in state
        state.ts["health.heat_mortality"] = heat_mortality
        state.ts["health.heat_morbidity"] = heat_morbidity
        state.ts["health.cold_mortality"] = cold_mortality
        state.ts["health.net_temp_mortality"] = net_temp_mortality
        state.ts["health.aq_mortality"] = aq_mortality
        state.ts["health.aq_dalys"] = aq_dalys
        state.ts["health.vector_disease_risk"] = vector_risk
        state.ts["health.flood_casualties"] = flood_casualties
        state.ts["health.drought_health_impact"] = drought_health
        state.ts["health.vulnerable_pop_share"] = elderly_share
        state.ts["health.adaptation_effectiveness"] = adaptation_effectiveness
        state.ts["health.population"] = population
        
        return state
    
    def _compute_population(self, year: int) -> int:
        """Compute population for given year."""
        baseline_year = 2024
        growth_rate = self.POPULATION["growth_rate"]
        
        years = year - baseline_year
        return int(self.POPULATION["total"] * (1 + growth_rate) ** years)
    
    def _compute_elderly_share(self, year: int) -> float:
        """Compute share of elderly population (aging trend)."""
        baseline_share = self.POPULATION["elderly_65plus"]
        
        # Assume 0.3% increase per year in elderly share
        years = max(0, year - 2024)
        aging_rate = 0.003
        
        return min(0.35, baseline_share + aging_rate * years)
    
    def _compute_heat_mortality(
        self,
        heatwave_days: float,
        tropical_nights: float,
        population: int,
        elderly_share: float,
        adaptation: float,
        warning_system: bool,
    ) -> float:
        """Compute heat-attributable deaths."""
        # Base mortality per heatwave day
        base_per_day = self.BASELINE_MORTALITY["heat_per_heatwave_day"]
        
        # Adjust for population and elderly share
        pop_factor = population / self.POPULATION["total"]
        elderly_factor = elderly_share / self.POPULATION["elderly_65plus"]
        
        # Tropical nights increase mortality
        night_effect = tropical_nights * 5
        
        # Calculate raw mortality
        raw_mortality = (heatwave_days * base_per_day + night_effect) * pop_factor * elderly_factor
        
        # Apply adaptation factor
        adaptation_factor = 1.0 / adaptation
        
        # Heat warning systems reduce mortality by 15%
        warning_factor = 0.85 if warning_system else 1.0
        
        return raw_mortality * adaptation_factor * warning_factor
    
    def _compute_heat_morbidity(
        self,
        heatwave_days: float,
        population: int,
        elderly_share: float,
    ) -> float:
        """Compute heat-related hospital admissions."""
        # Assume 10x mortality for hospitalizations
        base_rate = 200  # Per heatwave day
        
        pop_factor = population / self.POPULATION["total"]
        elderly_factor = elderly_share / self.POPULATION["elderly_65plus"]
        
        return heatwave_days * base_rate * pop_factor * elderly_factor
    
    def _compute_cold_mortality(
        self,
        frost_days: float,
        population: int,
        elderly_share: float,
    ) -> float:
        """Compute cold-attributable deaths."""
        base_per_day = self.BASELINE_MORTALITY["cold_per_frost_day"]
        
        pop_factor = population / self.POPULATION["total"]
        elderly_factor = elderly_share / self.POPULATION["elderly_65plus"]
        
        return frost_days * base_per_day * pop_factor * elderly_factor
    
    def _aqi_to_pm25(self, aqi: float) -> float:
        """Convert AQI to approximate PM2.5 (µg/m³)."""
        # Simplified conversion for Dutch AQI (1-12) to PM2.5
        # AQI 1 ≈ 5 µg/m³, AQI 12 ≈ 100 µg/m³
        return 5 + (aqi - 1) * (100 - 5) / (12 - 1)
    
    def _compute_aq_mortality(
        self,
        pm25_annual: float,
        population: int,
    ) -> float:
        """Compute air pollution attributable deaths."""
        # WHO estimates: 6% increase per 10 µg/m³ PM2.5
        # Counterfactual: 5 µg/m³ (WHO guideline)
        cf = 5.0
        
        if pm25_annual <= cf:
            return 0.0
        
        excess_pm25 = pm25_annual - cf
        rr = np.exp(0.006 * excess_pm25)  # Relative risk
        paf = (rr - 1) / rr  # Population attributable fraction
        
        baseline_deaths = population * (self.BASELINE_MORTALITY["baseline_annual"] / self.POPULATION["total"])
        
        return baseline_deaths * paf
    
    def _compute_aq_dalys(
        self,
        pm25_annual: float,
        population: int,
    ) -> float:
        """Compute DALYs (Disability-Adjusted Life Years) from air pollution."""
        # Approximately 10 DALYs per death + additional morbidity
        mortality = self._compute_aq_mortality(pm25_annual, population)
        return mortality * 15  # Years of life lost + years lived with disability
    
    def _compute_vector_disease_risk(
        self,
        t_mean: float,
        delta_t: float,
    ) -> float:
        """Compute vector-borne disease risk index (0-1)."""
        threshold = self.RESPONSE_PARAMS["vector_disease_temp_threshold"]
        
        # Risk increases exponentially above threshold
        if t_mean < threshold:
            return 0.05  # Low baseline risk
        
        excess_temp = t_mean - threshold
        risk = 0.05 + 0.1 * (1 - np.exp(-excess_temp / 5))
        
        return min(1.0, risk)
    
    def _compute_flood_casualties(
        self,
        flood_risk: float,
        population: int,
        adaptation: float,
    ) -> float:
        """Compute expected flood casualties."""
        # Very rare in NL due to strong defenses
        # Risk model: casualties if defense fails
        
        # Annual expected casualties = probability × consequences
        prob_failure = flood_risk * 0.0001  # Very low base probability
        consequences = 1000  # Potential casualties if major flood
        
        expected = prob_failure * consequences * (population / self.POPULATION["total"])
        
        return expected / adaptation
    
    def _compute_drought_health_impact(
        self,
        drought_risk: float,
        population: int,
    ) -> float:
        """Compute drought-related health impacts (DALYs)."""
        # Drought affects agriculture, water quality, mental health
        # Simplified index-based calculation
        
        base_impact = 1000  # DALYs per year baseline
        
        return base_impact * drought_risk * (population / self.POPULATION["total"])
    
    def _compute_adaptation_effectiveness(
        self,
        adaptation_investment: float,
        year: int,
    ) -> float:
        """Compute adaptation effectiveness (0-1)."""
        # Effectiveness increases with investment and time
        base_effectiveness = 0.5
        
        investment_effect = 0.3 * (adaptation_investment - 1.0)
        time_effect = 0.01 * max(0, year - 2024)  # Learning over time
        
        return min(1.0, base_effectiveness + investment_effect + time_effect)
