"""Land Use & Ecosystems indicator definitions."""

LAND_INDICATORS = {
    "land.msa_index": {
        "description": "Mean Species Abundance index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.40,
        "source": "PBL / GLOBIO",
    },
    "land.natura2000_condition": {
        "description": "Share of Natura 2000 habitats in favourable conservation status",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.25,
        "source": "WUR / CBS",
    },
    "land.forest_area_ha": {
        "description": "Total forest area",
        "units": "ha",
        "geography": "national",
        "baseline": 370_000,
        "source": "CBS Bosinventarisatie",
    },
    "land.forest_carbon_mt": {
        "description": "Forest carbon stock",
        "units": "Mt C",
        "geography": "national",
        "baseline": 60,
        "source": "WUR / LULUCF",
    },
    "land.peat_area_ha": {
        "description": "Remaining peatland area",
        "units": "ha",
        "geography": "national",
        "baseline": 290_000,
        "source": "PBL",
    },
    "land.peat_co2_mt": {
        "description": "Peatland CO2 emissions from oxidation",
        "units": "Mt CO2/yr",
        "geography": "national",
        "baseline": 7.0,
        "source": "PBL / Emissieregistratie",
    },
    "land.urban_green_pct": {
        "description": "Share of urban area covered by green space",
        "units": "%",
        "geography": "urban",
        "baseline": 20,
        "source": "CBS / Beeldmateriaal NL",
    },
    "land.soil_sealing_pct": {
        "description": "Share of total land surface that is sealed (impervious)",
        "units": "%",
        "geography": "national",
        "baseline": 13,
        "source": "CBS / Copernicus HRL",
    },
    "land.wetland_area_ha": {
        "description": "Total wetland area",
        "units": "ha",
        "geography": "national",
        "baseline": 55_000,
        "source": "CBS / PDOK",
    },
}
