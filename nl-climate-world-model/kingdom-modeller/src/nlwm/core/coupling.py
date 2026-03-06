"""
Module coupling infrastructure for NLWM.

Manages data exchange between modules.
"""

from dataclasses import dataclass
from typing import Dict, Any, List, Tuple, Optional
from enum import Enum


class CouplingType(Enum):
    """Types of inter-module coupling."""
    ONE_WAY = "one_way"           # A -> B
    TWO_WAY = "two_way"           # A <-> B
    FEEDBACK = "feedback"          # A -> B -> A (delayed)
    AGGREGATED = "aggregated"      # Many -> One


@dataclass
class DataExchange:
    """
    Defines a data exchange between modules.
    
    Attributes:
        source_module: Name of source module
        target_module: Name of target module
        variables: List of variable names to exchange
        coupling_type: Type of coupling
        transform: Optional transformation function name
    """
    source_module: str
    target_module: str
    variables: List[str]
    coupling_type: CouplingType = CouplingType.ONE_WAY
    transform: Optional[str] = None


class ModuleCoupling:
    """
    Manages all inter-module data exchanges.
    
    Defines the coupling structure of the NLWM:
    - Climate -> Water, Health, Agriculture, Energy
    - Water -> Land, Agriculture, Energy, Built Environment
    - Land -> Water, Agriculture, Built Environment
    - Energy -> Climate, Industry, Transport, Built Environment
    - etc.
    """
    
    def __init__(self):
        self.exchanges: List[DataExchange] = []
        self._build_coupling_structure()
        
    def _build_coupling_structure(self):
        """Define all inter-module couplings."""
        
        # Climate & Atmosphere outputs
        self.add_exchange("climate_atmosphere", "water_delta", 
            ["temperature", "precipitation", "evaporation", "extreme_rain_index", "drought_index"])
        self.add_exchange("climate_atmosphere", "health_social",
            ["heatwave_days", "tropical_nights", "uhi_intensity", "air_quality_index"])
        self.add_exchange("climate_atmosphere", "agricultural_food",
            ["growing_degree_days", "frost_days", "drought_index", "heat_stress_index"])
        self.add_exchange("climate_atmosphere", "energy_system",
            ["heating_degree_days", "cooling_degree_days", "wind_capacity_factor", "solar_capacity_factor"])
        
        # Water & Delta outputs
        self.add_exchange("water_delta", "land_ecosystems",
            ["groundwater_level", "flood_risk_index", "salinity_index", "drought_stress"])
        self.add_exchange("water_delta", "agricultural_food",
            ["irrigation_availability", "flood_damage_agri", "salinity_crop_stress"])
        self.add_exchange("water_delta", "built_environment",
            ["flood_depth_urban", "pluvial_flood_risk", "groundwater_flood_risk"])
        self.add_exchange("water_delta", "energy_system",
            ["cooling_water_availability", "hydropower_capacity"])
        self.add_exchange("water_delta", "transport_mobility",
            ["waterway_depth", "port_accessibility", "flood_transport_disruption"])
        
        # Land & Ecosystems outputs
        self.add_exchange("land_ecosystems", "water_delta",
            ["land_cover_fractions", "peat_subsidence_rate", "runoff_coefficient"])
        self.add_exchange("land_ecosystems", "agricultural_food",
            ["agricultural_land_area", "soil_quality_index"])
        self.add_exchange("land_ecosystems", "built_environment",
            ["urban_expansion_area", "green_space_fraction"])
        self.add_exchange("land_ecosystems", "climate_atmosphere",
            ["co2_land_emissions", "albedo_change", "evapotranspiration"])
        
        # Energy System outputs
        self.add_exchange("energy_system", "climate_atmosphere",
            ["co2_energy_emissions", "nox_emissions", "so2_emissions"])
        self.add_exchange("energy_system", "industrial_economic",
            ["electricity_price", "gas_price", "hydrogen_availability"])
        self.add_exchange("energy_system", "built_environment",
            ["district_heat_availability", "grid_capacity_index"])
        self.add_exchange("energy_system", "transport_mobility",
            ["ev_charging_capacity", "hydrogen_fueling_capacity"])
        
        # Transport & Mobility outputs
        self.add_exchange("transport_mobility", "climate_atmosphere",
            ["transport_co2", "transport_nox", "transport_pm"])
        self.add_exchange("transport_mobility", "industrial_economic",
            ["logistics_capacity", "freight_cost_index"])
        self.add_exchange("transport_mobility", "health_social",
            ["active_travel_share", "traffic_accidents", "noise_exposure"])
        
        # Built Environment outputs
        self.add_exchange("built_environment", "energy_system",
            ["building_heat_demand", "building_electricity_demand", "pv_roof_capacity"])
        self.add_exchange("built_environment", "health_social",
            ["housing_quality_index", "heat_vulnerability_index", "flood_exposure_pop"])
        self.add_exchange("built_environment", "water_delta",
            ["sealed_surface_fraction", "retention_capacity"])
        
        # Agricultural & Food outputs
        self.add_exchange("agricultural_food", "climate_atmosphere",
            ["ch4_livestock", "n2o_agriculture", "nh3_emissions"])
        self.add_exchange("agricultural_food", "water_delta",
            ["irrigation_demand", "nutrient_runoff", "nitrate_leaching"])
        self.add_exchange("agricultural_food", "industrial_economic",
            ["agri_export_value", "food_production_index"])
        self.add_exchange("agricultural_food", "energy_system",
            ["biogas_potential", "greenhouse_chp_output"])
        
        # Industrial & Economic outputs
        self.add_exchange("industrial_economic", "climate_atmosphere",
            ["industry_co2", "industry_air_pollutants"])
        self.add_exchange("industrial_economic", "energy_system",
            ["industry_energy_demand", "industry_heat_demand"])
        self.add_exchange("industrial_economic", "health_social",
            ["employment", "gdp_per_capita", "income_distribution"])
        self.add_exchange("industrial_economic", "governance_finance",
            ["tax_revenue", "climate_damage_costs"])
        
        # Health & Social outputs
        self.add_exchange("health_social", "governance_finance",
            ["health_costs", "adaptation_urgency_index", "social_vulnerability_index"])
        self.add_exchange("health_social", "industrial_economic",
            ["labor_productivity_index", "workforce_availability"])
        
        # Governance & Finance outputs (feedback to all)
        self.add_exchange("governance_finance", "energy_system",
            ["carbon_price", "renewable_subsidy", "efficiency_standards"])
        self.add_exchange("governance_finance", "water_delta",
            ["delta_fund_investment", "flood_protection_standard"])
        self.add_exchange("governance_finance", "land_ecosystems",
            ["nature_policy_stringency", "peat_rewetting_target"])
        self.add_exchange("governance_finance", "agricultural_food",
            ["nitrogen_policy", "agri_subsidy_level"])
        self.add_exchange("governance_finance", "transport_mobility",
            ["ev_incentive", "road_pricing"])
        self.add_exchange("governance_finance", "built_environment",
            ["building_standards", "adaptation_mandate"])
        
    def add_exchange(
        self,
        source: str,
        target: str,
        variables: List[str],
        coupling_type: CouplingType = CouplingType.ONE_WAY,
        transform: Optional[str] = None
    ):
        """Add a data exchange definition."""
        self.exchanges.append(DataExchange(
            source_module=source,
            target_module=target,
            variables=variables,
            coupling_type=coupling_type,
            transform=transform
        ))
        
    def get_inputs_for_module(self, module_name: str) -> Dict[str, List[str]]:
        """Get all inputs needed by a module."""
        inputs = {}
        for ex in self.exchanges:
            if ex.target_module == module_name:
                if ex.source_module not in inputs:
                    inputs[ex.source_module] = []
                inputs[ex.source_module].extend(ex.variables)
        return inputs
    
    def get_outputs_from_module(self, module_name: str) -> Dict[str, List[str]]:
        """Get all outputs produced by a module."""
        outputs = {}
        for ex in self.exchanges:
            if ex.source_module == module_name:
                if ex.target_module not in outputs:
                    outputs[ex.target_module] = []
                outputs[ex.target_module].extend(ex.variables)
        return outputs
    
    def get_dependency_graph(self) -> Dict[str, List[str]]:
        """Get module dependency graph."""
        graph = {}
        for ex in self.exchanges:
            if ex.target_module not in graph:
                graph[ex.target_module] = []
            if ex.source_module not in graph[ex.target_module]:
                graph[ex.target_module].append(ex.source_module)
        return graph
