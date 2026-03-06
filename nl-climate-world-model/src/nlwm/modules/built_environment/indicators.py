"""Built Environment indicator definitions."""

BUILT_INDICATORS = {
    "built.housing_stock_k": {
        "description": "Total number of dwellings",
        "units": "thousands",
        "geography": "national",
        "baseline": 8_100,
        "source": "CBS / BAG",
    },
    "built.housing_energy_label_avg": {
        "description": "Average energy label (1=A, 7=G)",
        "units": "label",
        "geography": "national",
        "baseline": 4.0,
        "source": "RVO / EP-online",
    },
    "built.uhi_delta_c": {
        "description": "Urban heat island intensity above rural surroundings",
        "units": "degC",
        "geography": "urban",
        "baseline": 2.0,
        "source": "KNMI / WUR",
    },
    "built.pluvial_flood_exposure_k": {
        "description": "Dwellings exposed to pluvial (rainfall) flooding",
        "units": "thousands",
        "geography": "national",
        "baseline": 350,
        "source": "Deltares / RIONED",
    },
    "built.flood_damage_eur": {
        "description": "Annual expected climate-related flood damage to built environment",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 200_000_000,
        "source": "PBL / Deltares",
    },
    "built.heat_discomfort_days": {
        "description": "Days per year with indoor overheating (Tindoor > 26C)",
        "units": "days",
        "geography": "national",
        "baseline": 10,
        "source": "BENG / derived",
    },
    "built.green_roof_pct": {
        "description": "Green-roof coverage as share of available flat roof area in cities",
        "units": "%",
        "geography": "urban",
        "baseline": 2.0,
        "source": "gemeente / derived",
    },
    "built.infra_damage_index": {
        "description": "Infrastructure climate-damage index combining subsidence, heat and water",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.05,
        "source": "derived",
    },
}
