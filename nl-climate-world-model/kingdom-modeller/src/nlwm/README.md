# Netherlands Climate World Model

An integrated systems model for the Netherlands, simulating interactions between climate, water, land use, energy, transport, urban development, agriculture, industry, health, and governance.

## Overview

The NLWM is a coupled system model that captures the complex interdependencies between major systems in the Netherlands under different climate scenarios (KNMI'23) and policy pathways.

## Features

- **10 Integrated Modules**: Climate, Water, Land, Energy, Transport, Built Environment, Agriculture, Industry, Health, Governance
- **KNMI'23 Climate Scenarios**: GL, GH, WL, WH projections to 2050/2100
- **Policy Levers**: Test different adaptation and mitigation strategies
- **Data Integration**: CBS, KNMI, PDOK, Rijkswaterstaat, RIVM, NEa
- **Visualization**: Time series, spatial maps, dashboard components

## Installation

```bash
cd kingdom-modeller
pip install -e .
```

## Quick Start

```python
from nlwm.core.config import Config, PREDEFINED_SCENARIOS
from nlwm.core.simulation import Simulation
from nlwm.modules import get_all_modules

# Load a scenario
scenario = PREDEFINED_SCENARIOS["knmi23_wh_2100"]

# Configure simulation
config = Config(
    scenario=scenario,
    start_year=2024,
    end_year=2100
)

# Initialize modules
modules = get_all_modules()

# Run simulation
sim = Simulation(config, modules)
results = sim.run()

# Access results
print(f"2100 CO2: {results['outputs']['governance_finance']['co2_total_mt']} Mt")
print(f"2100 Sea Level Rise: {results['outputs']['water_delta']['sea_level_rise_cm']} cm")
```

## CLI Usage

```bash
# List scenarios
nlwm scenarios list

# Run simulation
nlwm run --scenario knmi23_wh_2100 --end-year 2100 --output results.json

# Sensitivity analysis
nlwm analyze sensitivity --param carbon_price_eur --output co2_total_mt
```

## Module Overview

### 1. Climate & Atmosphere
- Temperature, precipitation projections (KNMI'23)
- Extreme events (heatwaves, droughts, floods)
- Air quality (PM2.5, NO2, O3)

### 2. Water & Delta
- Sea level rise scenarios
- River discharge (Rhine, Meuse at Lobith)
- Flood defence infrastructure
- Groundwater and polders

### 3. Land Use & Ecosystems
- Agricultural land (declining)
- Urban expansion
- Nature areas (Natura 2000, NNN)
- Peatland subsidence and CO2

### 4. Energy System
- Electricity generation mix
- Heat (gas → heat pumps)
- Hydrogen and storage
- Grid infrastructure

### 5. Transport & Mobility
- Road transport (EV adoption)
- Rail, ports, aviation
- Cycling modal share

### 6. Built Environment
- Housing stock and shortage
- Energy labels
- Urban heat island
- Climate resilience features

### 7. Agricultural & Food
- Livestock (nitrogen policy)
- Crop yields (climate impacts)
- Greenhouse horticulture
- Food exports

### 8. Industrial & Economic
- Heavy industry decarbonization
- Services and tech economy
- Tourism

### 9. Health & Social
- Heat-related mortality
- Air quality health impacts
- Population aging
- Climate vulnerability

### 10. Governance & Finance
- Klimaatakkoord tracking
- Carbon pricing
- Climate investment
- Policy effectiveness

## Data Sources

| Source | Provider | URL |
|--------|----------|-----|
| CBS StatLine | CBS | opendata.cbs.nl |
| KNMI Climate | KNMI | knmi.nl |
| BAG Buildings | PDOK | pdok.nl |
| Waterinfo | RWS | waterinfo.rws.nl |
| LIWO Floods | RWS | liwo.nl |
| Emissions | NEa/RIVM | emissieautoriteit.nl |

## References

### Open-Source Models
- Ribasim (water allocation)
- PyPSA (energy system)
- PCSE/WOFOST (crop modeling)
- MATSim (transport)

### Policy Documents
- Klimaatakkoord (Climate Agreement)
- Deltaprogramma (Delta Programme)
- NPNL (National Rural Programme)
- KEV (Climate & Energy Outlook)

## License

MIT License - See LICENSE file

## Contributing

See CONTRIBUTING.md for guidelines.
