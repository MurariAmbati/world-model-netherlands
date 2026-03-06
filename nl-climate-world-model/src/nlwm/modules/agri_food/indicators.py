"""Agriculture & Food indicator definitions."""

AGRI_INDICATORS = {
    "agri.crop_yield_index": {
        "description": "Arable crop yield relative to 1991-2020 baseline",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 1.0,
        "source": "WUR / CBS",
    },
    "agri.horticulture_yield_index": {
        "description": "Horticulture (greenhouse + open) yield index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 1.0,
        "source": "WUR / CBS",
    },
    "agri.livestock_units_k": {
        "description": "Total livestock units",
        "units": "thousands",
        "geography": "national",
        "baseline": 4_000,
        "source": "CBS Landbouwtelling",
    },
    "agri.livestock_emissions_mt": {
        "description": "Livestock methane and nitrous-oxide emissions",
        "units": "Mt CO2eq/yr",
        "geography": "national",
        "baseline": 19,
        "source": "Emissieregistratie / RIVM",
    },
    "agri.nitrogen_surplus_kg_ha": {
        "description": "Agricultural nitrogen surplus per hectare",
        "units": "kg N/ha/yr",
        "geography": "national",
        "baseline": 130,
        "source": "PBL / CBS",
    },
    "agri.farm_income_index": {
        "description": "Aggregate farm income relative to baseline",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 1.0,
        "source": "WUR / CBS",
    },
    "agri.irrigated_area_pct": {
        "description": "Share of arable land under irrigation",
        "units": "%",
        "geography": "national",
        "baseline": 5,
        "source": "CBS / WUR",
    },
    "agri.food_price_index": {
        "description": "Consumer food price index (100 = baseline)",
        "units": "index",
        "geography": "national",
        "baseline": 100,
        "source": "CBS CPI",
    },
    "agri.farmland_ha": {
        "description": "Total agricultural land area",
        "units": "ha",
        "geography": "national",
        "baseline": 1_820_000,
        "source": "CBS / BRP",
    },
}
