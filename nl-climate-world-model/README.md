# 🇳🇱 Netherlands Climate World Model (NLWM)

[![CI](https://github.com/your-org/nl-climate-world-model/workflows/CI/badge.svg)](https://github.com/your-org/nl-climate-world-model/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A modular, reproducible integrated assessment model for the Netherlands, connecting:

**Climate → Water → Land Use → Energy → Transport → Health → Governance**

## 🎯 Overview

This model simulates how climate change cascades through Dutch society and infrastructure, enabling:
- **Scenario analysis**: KNMI'23 climate scenarios (GL, GH, WL, WH) to 2100
- **Policy evaluation**: Test adaptation and mitigation strategies
- **Impact assessment**: Quantify risks to water, health, energy, agriculture
- **Integrated feedback**: Governance responses adjust future pathways

## 📁 Repository Structure

```
nl-climate-world-model/
├── configs/          # Model, scenario, and module configurations
├── data/             # Data lake (raw → interim → processed) + registry
├── pipelines/        # Reproducible data preparation (Snakemake)
├── src/nlwm/         # Core model code
├── tests/            # Unit and integration tests
├── notebooks/        # Exploratory analysis
├── outputs/          # Model run outputs
└── docker/           # Containerization
```

## 🚀 Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/your-org/nl-climate-world-model.git
cd nl-climate-world-model

# Install with Poetry
poetry install

# Or with pip
pip install -e .
```

### Run a Quick Demo

```bash
# Fetch sample data
nlwm data fetch --dataset era5_single_levels --sample

# Run development scenario (< 1 minute)
nlwm run --scenario baseline_1991_2020 --config configs/model/dev.yaml

# Validate results
nlwm validate --run outputs/runs/latest
```

### Full Production Run

```bash
# Fetch all required data
nlwm data fetch --all --years 1991:2020

# Build processed datasets
nlwm data build --target processed

# Run KNMI'23 WH scenario to 2100
nlwm run --scenario knmi23_WH_2100 --config configs/model/prod.yaml

# Generate report
nlwm report --run outputs/runs/latest
```

## 🧩 Module Architecture

Each subsystem implements a standard interface:

```python
class Module(Protocol):
    spec: ModuleSpec  # declares requires/provides indicators
    
    def initialize(self, state, context) -> None: ...
    def step(self, year, state, context) -> None: ...
    def finalize(self, state, context) -> None: ...
```

### Module Dependency Graph

```
┌─────────────────────┐
│ Climate & Atmosphere│
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌───────┐   ┌──────────┐
│ Water │   │ Sea Level│
└───┬───┘   └────┬─────┘
    │            │
    └──────┬─────┘
           ▼
┌─────────────────────┐
│ Land Use/Ecosystems │
└──────────┬──────────┘
           │
    ┌──────┼──────┬──────────┐
    ▼      ▼      ▼          ▼
┌──────┐┌─────┐┌─────────┐┌────────┐
│Energy││Trans││Built Env││Agri    │
└──┬───┘└──┬──┘└────┬────┘└───┬────┘
   │       │        │         │
   └───────┴────────┴─────────┘
                    │
           ┌────────┴────────┐
           ▼                 ▼
    ┌─────────────┐  ┌───────────────┐
    │Health/Social│  │Industry/Econ  │
    └──────┬──────┘  └───────┬───────┘
           │                 │
           └────────┬────────┘
                    ▼
          ┌─────────────────┐
          │Governance/Policy│
          └─────────────────┘
```

## 📊 Key Indicators

| Domain | Indicator | Units | Description |
|--------|-----------|-------|-------------|
| Climate | `nl.climate.t_mean` | °C | Annual mean temperature |
| Climate | `nl.climate.heatwave_days` | days | Days ≥35°C or 3+ days ≥30°C |
| Water | `nl.water.coastal_flood_prob` | 1/yr | Annual flood probability by dike ring |
| Water | `nl.water.drought_index` | - | Standardized drought severity |
| Health | `nl.health.heat_excess_deaths` | deaths/yr | Heat-attributable mortality |
| Energy | `nl.energy.electricity_demand` | TWh/yr | Total electricity consumption |

## 📦 Data Sources

All datasets are documented in `data/registry/datasets/`:

| Dataset | Provider | Coverage | License |
|---------|----------|----------|---------|
| ERA5 | ECMWF/Copernicus | 1940-present | Copernicus |
| KNMI'23 | KNMI | 2050-2100 scenarios | Open |
| AHN | PDOK | NL elevation | CC0 |
| CBS StatLine | CBS | Statistics | CC BY 4.0 |
| RWS Waterdata | Rijkswaterstaat | Water levels | Open |

## ⚙️ Configuration

### Scenario Configuration

```yaml
# configs/scenarios/knmi23_WH_2100.yaml
id: knmi23_WH_2100
climate:
  translator: knmi23_lookup
  multipliers_dataset: knmi23_racmo_userfriendly
policy:
  carbon_price:
    start_eur_per_tco2: 60
    annual_growth_pct: 7
  adaptation_ambition: 0.7
```

### Module Configuration

```yaml
# configs/modules/climate_atmosphere.yaml
module: climate_atmosphere
enabled: true
parameters:
  heatwave_threshold_degc: 35
  baseline_period: [1991, 2020]
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run smoke test (quick integration)
pytest tests/test_smoke_run.py

# Run with coverage
pytest --cov=nlwm
```

## 📝 Citation

```bibtex
@software{nlwm2026,
  author = {Your Team},
  title = {Netherlands Climate World Model},
  year = {2026},
  url = {https://github.com/your-org/nl-climate-world-model}
}
```

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.
