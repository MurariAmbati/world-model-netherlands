"""
Netherlands Climate World Model (NLWM)
======================================

A comprehensive integrated assessment model for the Netherlands,
simulating interactions between climate, water, land use, energy,
transport, buildings, agriculture, industry, health, and governance.

Modules:
--------
- climate_atmosphere: Weather, extremes, air quality
- water_delta: Coastal, rivers, polders, groundwater, flood defence
- land_ecosystems: Agriculture, urban, nature, peatlands
- energy_system: Electricity, heat, fuels, grid
- transport_mobility: Road, rail, ports, aviation, cycling
- built_environment: Buildings, urban design, critical infrastructure
- agricultural_food: Livestock, crops, greenhouses, supply chains
- industrial_economic: Heavy industry, manufacturing, services, tourism
- health_social: Public health, population, vulnerable groups, behaviour
- governance_finance: Policy, water boards, finance, incentives

Data Sources:
-------------
- CBS (Centraal Bureau voor de Statistiek)
- KNMI (Royal Netherlands Meteorological Institute)
- PDOK (Publieke Dienstverlening Op de Kaart)
- Rijkswaterstaat
- PBL (Planbureau voor de Leefomgeving)
- Deltares
- RIVM (National Institute for Public Health)

License: MIT
"""

__version__ = "0.1.0"
__author__ = "NL Climate World Model Team"

from . import core
from . import modules
from . import data
from . import orchestration
from . import visualization
