# Data Directory Structure

This directory contains the data lake for the Netherlands World Model.

## Structure

```
data/
├── registry/          # Dataset and indicator metadata (tracked in git)
│   ├── datasets/      # One YAML per dataset
│   ├── variables.yaml # Canonical variable dictionary
│   ├── indicators.yaml # Model indicator definitions
│   └── licenses.yaml  # License definitions
├── raw/               # Original downloaded data (gitignored)
├── interim/           # Cleaned/parsed data (gitignored)
├── processed/         # Analysis-ready data (gitignored or DVC)
└── samples/           # Small sample extracts (tracked in git)
```

## Data Principles

1. **Raw data is immutable** - Never edit files in `raw/`
2. **Processed data is derived** - Always reproducible from raw via pipelines
3. **Metadata is code** - Registry YAML files are version controlled
4. **Samples enable testing** - Small extracts allow CI/CD without large data

## Fetching Data

```bash
# Fetch a specific dataset
nlwm data fetch --dataset era5_single_levels --years 1991:2020

# Fetch all datasets
nlwm data fetch --all

# Build processed datasets
nlwm data build --target processed
```

## Dataset Registry

Each dataset has a YAML file in `registry/datasets/` with:
- Metadata (source, license, citation)
- Spatial/temporal coverage
- Variable definitions
- Processing paths
- Quality checks

## Adding New Datasets

1. Create YAML file in `registry/datasets/`
2. Add loader in `src/nlwm/data/loaders/`
3. Add pipeline rule in `pipelines/rules/`
4. Test with sample data

## Data Sources

| Dataset | Provider | Access | License |
|---------|----------|--------|---------|
| ERA5 | ECMWF/Copernicus | API | Copernicus |
| KNMI'23 | KNMI | Direct download | Open |
| AHN | PDOK | WCS | CC0 |
| CBS StatLine | CBS | API | CC BY 4.0 |
| RWS Water | Rijkswaterstaat | API | Open |
