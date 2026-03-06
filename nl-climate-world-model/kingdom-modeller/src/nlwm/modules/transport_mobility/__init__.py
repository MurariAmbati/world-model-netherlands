"""
Transport & Mobility Module

Sub-modules:
- Road Transport: Vehicle fleet, traffic, emissions
- Rail: NS, ProRail, freight
- Ports & Shipping: Rotterdam, Amsterdam, inland waterways
- Aviation: Schiphol, regional airports
- Cycling & Micromobility: Bike infrastructure, modal share

Data Sources:
- CBS Transport statistics
- RWS (Rijkswaterstaat) traffic data
- NDW (Nationaal Dataportaal Wegen)
- NS passenger data
- Schiphol/Rotterdam Port statistics

Open-source models:
- SUMO (traffic simulation)
- MATSim
- OpenTripPlanner
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class RoadTransport(SubModule):
    """Road transport and vehicle fleet."""
    
    def __init__(self):
        super().__init__("road_transport", "transport_mobility")
        
        # Fleet composition (2023)
        self.baseline_fleet = {
            "passenger_cars": 9_000_000,
            "ev_share": 0.06,
            "phev_share": 0.03,
            "diesel_share": 0.15,
            "petrol_share": 0.76,
            "trucks": 150_000,
            "vans": 1_000_000,
        }
        
        # Traffic (2023)
        self.baseline_vkm_billion = 130  # Vehicle km
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute road transport metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # EV adoption (S-curve)
        ev_growth = 0.04  # +4% share per year
        ev_share = min(0.90, self.baseline_fleet["ev_share"] + ev_growth * years)
        
        # Fleet size slight growth
        fleet_growth = 0.005
        car_fleet = self.baseline_fleet["passenger_cars"] * (1 + fleet_growth) ** years
        
        # VKM slight decline (WFH, modal shift)
        vkm_change = -0.002
        vkm_billion = self.baseline_vkm_billion * (1 + vkm_change) ** years
        
        # CO2 from road transport (baseline ~30 Mt)
        ice_share = 1 - ev_share
        co2_road_mt = 30 * ice_share * vkm_billion / self.baseline_vkm_billion
        
        return {
            "car_fleet_million": car_fleet / 1_000_000,
            "ev_share": ev_share,
            "vkm_billion": vkm_billion,
            "co2_road_mt": co2_road_mt,
        }


class Rail(SubModule):
    """Rail transport."""
    
    def __init__(self):
        super().__init__("rail", "transport_mobility")
        
        # Baseline (2023)
        self.baseline = {
            "passenger_km_billion": 18,
            "freight_ton_km_billion": 5,
            "electrification_share": 0.76,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute rail transport metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Passenger growth
        pax_growth = 0.02
        pax_km = self.baseline["passenger_km_billion"] * (1 + pax_growth) ** years
        
        # Freight growth
        freight_growth = 0.015
        freight_km = self.baseline["freight_ton_km_billion"] * (1 + freight_growth) ** years
        
        # Electrification
        elec_share = min(1.0, self.baseline["electrification_share"] + 0.02 * years)
        
        # CO2 (small, mostly diesel shunting)
        co2_rail_mt = 0.5 * (1 - elec_share)
        
        return {
            "rail_pax_km_billion": pax_km,
            "rail_freight_tkm_billion": freight_km,
            "rail_electrification": elec_share,
            "co2_rail_mt": co2_rail_mt,
        }


class PortsShipping(SubModule):
    """Maritime and inland waterway transport."""
    
    def __init__(self):
        super().__init__("ports_shipping", "transport_mobility")
        
        # Baseline (2023)
        self.baseline = {
            "rotterdam_throughput_mt": 440,
            "amsterdam_throughput_mt": 80,
            "inland_waterway_tkm_billion": 45,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute shipping and port metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Port throughput (energy transition affects fossil fuels)
        fossil_decline = 0.02
        other_growth = 0.01
        
        # Rotterdam mix: ~40% fossil, 60% other
        rdam_fossil = 0.40 * self.baseline["rotterdam_throughput_mt"] * (1 - fossil_decline) ** years
        rdam_other = 0.60 * self.baseline["rotterdam_throughput_mt"] * (1 + other_growth) ** years
        rotterdam_mt = rdam_fossil + rdam_other
        
        # Inland waterways
        iww_growth = 0.01
        iww_tkm = self.baseline["inland_waterway_tkm_billion"] * (1 + iww_growth) ** years
        
        # CO2 from shipping (~10 Mt domestic)
        co2_shipping_mt = 10 * rotterdam_mt / self.baseline["rotterdam_throughput_mt"]
        
        return {
            "rotterdam_throughput_mt": rotterdam_mt,
            "inland_waterway_tkm_billion": iww_tkm,
            "co2_shipping_mt": co2_shipping_mt,
        }


class Aviation(SubModule):
    """Aviation sector."""
    
    def __init__(self):
        super().__init__("aviation", "transport_mobility")
        
        # Baseline (2023)
        self.baseline = {
            "schiphol_pax_million": 62,
            "schiphol_movements": 440_000,
            "cargo_mt": 1.6,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute aviation metrics."""
        
        year = world_state.current_year
        
        # Schiphol cap at 440k movements (policy)
        movements = min(self.baseline["schiphol_movements"], 440_000)
        
        # Passengers per movement increases
        years = year - 2023
        load_factor_improvement = 0.01
        pax_million = self.baseline["schiphol_pax_million"] * (1 + load_factor_improvement) ** years
        
        # SAF uptake
        saf_share = min(0.50, 0.02 * years)  # 2% per year to 50%
        
        # CO2 from aviation (Schiphol ~12 Mt including cruise)
        co2_aviation_mt = 12 * (1 - 0.8 * saf_share)  # SAF ~80% reduction
        
        return {
            "schiphol_pax_million": pax_million,
            "schiphol_movements": movements,
            "saf_share": saf_share,
            "co2_aviation_mt": co2_aviation_mt,
        }


class CyclingMicromobility(SubModule):
    """Cycling and micro-mobility."""
    
    def __init__(self):
        super().__init__("cycling", "transport_mobility")
        
        # Baseline (2023)
        self.baseline = {
            "bike_modal_share": 0.27,  # of trips
            "e_bike_share": 0.30,  # of bike fleet
            "bike_km_billion": 15,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute cycling metrics."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Modal share slight increase
        modal_growth = 0.005
        modal_share = min(0.35, self.baseline["bike_modal_share"] + modal_growth * years)
        
        # E-bike share increases
        ebike_growth = 0.02
        ebike_share = min(0.70, self.baseline["e_bike_share"] + ebike_growth * years)
        
        # Bike km
        bike_km = self.baseline["bike_km_billion"] * modal_share / self.baseline["bike_modal_share"]
        
        return {
            "bike_modal_share": modal_share,
            "ebike_share": ebike_share,
            "bike_km_billion": bike_km,
        }


class TransportMobilityModule(BaseModule):
    """
    Transport & Mobility Module
    
    Dependencies: energy_system, built_environment, industrial_economic
    Outputs to: climate_atmosphere, energy_system, health_social
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("transport_mobility", config)
        
        self.dependencies = ["energy_system", "built_environment"]
        
        self.road = RoadTransport()
        self.rail = Rail()
        self.ports = PortsShipping()
        self.aviation = Aviation()
        self.cycling = CyclingMicromobility()
        
        self.outputs = [
            "ev_share", "co2_road_mt", "bike_modal_share",
            "co2_transport_total_mt", "rotterdam_throughput_mt",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.transport_mobility
        module_state.set("ev_share", 0.06)
        module_state.set("co2_transport_total_mt", 53)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.transport_mobility
        
        for submod in [self.road, self.rail, self.ports, self.aviation, self.cycling]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
        # Total transport CO2
        co2_total = (
            module_state.get("co2_road_mt", 0) +
            module_state.get("co2_rail_mt", 0) +
            module_state.get("co2_shipping_mt", 0) +
            module_state.get("co2_aviation_mt", 0)
        )
        module_state.set("co2_transport_total_mt", co2_total)
        
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.transport_mobility
        return {key: module_state.get(key) for key in self.outputs}
