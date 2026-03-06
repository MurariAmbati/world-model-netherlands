"""
Energy System Module

Sub-modules:
- Electricity: Generation mix, demand, capacity
- Heat: Heating technologies, district heat, demand
- Fuel & Storage: Gas, hydrogen, batteries, imports
- Grid Infrastructure: Transmission capacity, congestion

Data Sources:
- CBS Energy Balance / Electricity Balance
- PBL KEV (Klimaat- en Energieverkenning)
- TenneT grid data
- Gasunie infrastructure

Open-source models:
- PyPSA / PyPSA-Eur
- OSeMOSYS
- Calliope / oemof
"""

from typing import Dict, Any
import numpy as np

from ..core.base_module import BaseModule, SubModule
from ..core.state import WorldState, ModuleState


class Electricity(SubModule):
    """Electricity generation and demand."""
    
    def __init__(self):
        super().__init__("electricity", "energy_system")
        
        # Baseline capacity (GW, 2023)
        self.baseline_capacity = {
            "gas": 18.0,
            "coal": 4.0,
            "nuclear": 0.5,
            "wind_onshore": 6.5,
            "wind_offshore": 4.5,
            "solar_pv": 22.0,
            "biomass": 1.5,
            "other": 2.0,
        }
        
        # Baseline generation (TWh, 2023)
        self.baseline_generation = {
            "total": 120,
            "renewable_share": 0.40,
        }
        
        # 2030 targets
        self.targets_2030 = {
            "wind_offshore": 21.0,  # GW
            "solar_pv": 35.0,
            "renewable_share": 0.80,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute electricity supply and demand."""
        
        year = world_state.current_year
        
        # Interpolate capacity growth
        if year <= 2030:
            progress = (year - 2023) / 7
            wind_offshore = self.baseline_capacity["wind_offshore"] + \
                           (self.targets_2030["wind_offshore"] - self.baseline_capacity["wind_offshore"]) * progress
            solar = self.baseline_capacity["solar_pv"] + \
                   (self.targets_2030["solar_pv"] - self.baseline_capacity["solar_pv"]) * progress
        else:
            wind_offshore = self.targets_2030["wind_offshore"] + (year - 2030) * 1.0  # +1 GW/yr after 2030
            solar = self.targets_2030["solar_pv"] + (year - 2030) * 2.0
        
        # Total capacity
        total_re_capacity = wind_offshore + self.baseline_capacity["wind_onshore"] + solar
        
        # Demand growth (~1.5%/yr from electrification)
        demand_growth = 0.015
        demand_twh = self.baseline_generation["total"] * (1 + demand_growth) ** (year - 2023)
        
        # Renewable share
        re_share = min(1.0, total_re_capacity / 60)  # simplified
        
        # CO2 from power
        fossil_share = 1 - re_share
        co2_power_mt = fossil_share * demand_twh * 0.4  # ~400 g/kWh fossil average
        
        return {
            "electricity_demand_twh": demand_twh,
            "wind_offshore_gw": wind_offshore,
            "solar_pv_gw": solar,
            "renewable_share": re_share,
            "co2_power_mt": co2_power_mt,
        }


class Heat(SubModule):
    """Heating sector."""
    
    def __init__(self):
        super().__init__("heat", "energy_system")
        
        # Baseline heating technology shares (2023)
        self.baseline_shares = {
            "gas_boiler": 0.85,
            "heat_pump": 0.05,
            "district_heat": 0.06,
            "electric_direct": 0.02,
            "other": 0.02,
        }
        
        # Heat demand (PJ/yr)
        self.baseline_heat_demand = 500
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute heating demand and technology mix."""
        
        year = world_state.current_year
        
        # Heat pump adoption accelerates
        years = year - 2023
        hp_growth = 0.02  # +2% share per year
        hp_share = min(0.50, self.baseline_shares["heat_pump"] + hp_growth * years)
        
        # District heat grows moderately
        dh_share = min(0.15, self.baseline_shares["district_heat"] + 0.005 * years)
        
        # Gas declines
        gas_share = max(0.20, self.baseline_shares["gas_boiler"] - 0.025 * years)
        
        # Heat demand (slight decline from efficiency)
        efficiency_improvement = 0.01
        heat_demand_pj = self.baseline_heat_demand * (1 - efficiency_improvement) ** years
        
        # CO2 from heating
        co2_heat_mt = heat_demand_pj * gas_share * 0.056  # ~56 kg CO2/GJ gas
        
        return {
            "heat_demand_pj": heat_demand_pj,
            "heat_pump_share": hp_share,
            "gas_boiler_share": gas_share,
            "district_heat_share": dh_share,
            "co2_heat_mt": co2_heat_mt,
        }


class FuelStorage(SubModule):
    """Fuels and storage."""
    
    def __init__(self):
        super().__init__("fuel_storage", "energy_system")
        
        # Baseline (2023)
        self.baseline = {
            "gas_consumption_bcm": 35,
            "gas_storage_bcm": 14,
            "hydrogen_demand_mt": 0.5,
            "battery_storage_gwh": 1.0,
        }
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute fuel use and storage."""
        
        year = world_state.current_year
        years = year - 2023
        
        # Gas consumption declines
        gas_decline = 0.03
        gas_consumption = self.baseline["gas_consumption_bcm"] * (1 - gas_decline) ** years
        
        # Hydrogen grows (especially after 2030)
        if year <= 2030:
            h2_demand = self.baseline["hydrogen_demand_mt"] * (1 + 0.10 * years)
        else:
            h2_demand = 1.0 + (year - 2030) * 0.3  # Rapid growth post-2030
        
        # Battery storage grows rapidly
        battery_growth = 0.25  # 25%/year
        battery_gwh = self.baseline["battery_storage_gwh"] * (1 + battery_growth) ** years
        
        return {
            "gas_consumption_bcm": gas_consumption,
            "hydrogen_demand_mt": h2_demand,
            "battery_storage_gwh": min(50, battery_gwh),  # Cap at 50 GWh
            "energy_security_index": min(1.0, self.baseline["gas_storage_bcm"] / gas_consumption),
        }


class GridInfrastructure(SubModule):
    """Electricity and gas grid."""
    
    def __init__(self):
        super().__init__("grid", "energy_system")
        
    def compute(self, module_state: ModuleState, world_state: WorldState) -> Dict[str, Any]:
        """Compute grid status."""
        
        year = world_state.current_year
        
        # Renewable capacity from electricity sub-module
        re_capacity = module_state.get("wind_offshore_gw", 10) + module_state.get("solar_pv_gw", 30)
        
        # Grid investment (TenneT ~€20B/year)
        grid_investment = module_state.get("grid_investment_billion", 15)
        
        # Grid capacity grows with investment
        years = year - 2023
        grid_capacity_index = 1.0 + grid_investment / 20 * 0.05 * years
        
        # Congestion: RE capacity vs grid capacity
        congestion_index = max(0, min(1, re_capacity / 80 / grid_capacity_index))
        
        return {
            "grid_capacity_index": min(2.0, grid_capacity_index),
            "grid_congestion_index": congestion_index,
            "curtailment_twh": congestion_index * re_capacity * 0.1,
        }


class EnergySystemModule(BaseModule):
    """
    Energy System Module
    
    Dependencies: climate_atmosphere, industrial_economic, built_environment
    Outputs to: climate_atmosphere, industrial_economic, transport_mobility, built_environment
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__("energy_system", config)
        
        self.dependencies = ["climate_atmosphere"]
        
        self.electricity = Electricity()
        self.heat = Heat()
        self.fuel_storage = FuelStorage()
        self.grid = GridInfrastructure()
        
        self.outputs = [
            "electricity_demand_twh", "renewable_share", "co2_power_mt",
            "heat_pump_share", "co2_heat_mt",
            "hydrogen_demand_mt", "grid_congestion_index",
        ]
        
    def initialize(self, state: WorldState) -> None:
        module_state = state.energy_system
        module_state.set("renewable_share", 0.40)
        module_state.set("co2_power_mt", 40)
        module_state.set("heat_pump_share", 0.05)
        self._initialized = True
        
    def step(self, state: WorldState) -> None:
        module_state = state.energy_system
        
        for submod in [self.electricity, self.heat, self.fuel_storage, self.grid]:
            results = submod.compute(module_state, state)
            for k, v in results.items():
                module_state.set(k, v)
                
        # Total energy CO2
        co2_total = module_state.get("co2_power_mt", 0) + module_state.get("co2_heat_mt", 0)
        module_state.set("co2_energy_mt", co2_total)
        
    def get_outputs(self, state: WorldState) -> Dict[str, Any]:
        module_state = state.energy_system
        return {key: module_state.get(key) for key in self.outputs}
