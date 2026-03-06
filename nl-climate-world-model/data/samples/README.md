# Sample Data
# This directory contains small sample extracts for testing and CI/CD

This directory is tracked in git and contains minimal sample data
that enables running the model without downloading full datasets.

## Contents

- `climate/` - Sample climate indices for 2020-2025
- `water/` - Sample water levels and discharge
- `admin/` - Administrative boundaries (simplified)

## Usage

Sample data is automatically used when running with `dev.yaml` config:

```bash
nlwm run --scenario baseline_1991_2020 --config configs/model/dev.yaml
```

## Creating Samples

Samples are created from processed data using:

```bash
nlwm data sample --dataset era5_nl_daily_indices --years 2020:2025 --output data/samples/
```
