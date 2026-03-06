"""Health & Social indicator definitions."""

HEALTH_INDICATORS = {
    "health.heat_mortality": {
        "description": "Heat-attributable excess deaths per year",
        "units": "deaths/yr",
        "geography": "national",
        "baseline": 160,
        "source": "RIVM / CBS",
    },
    "health.heat_morbidity": {
        "description": "Heat-related hospital admissions per year",
        "units": "admissions/yr",
        "geography": "national",
        "baseline": 1600,
        "source": "RIVM / CBS",
    },
    "health.cold_mortality": {
        "description": "Cold-attributable excess deaths per year",
        "units": "deaths/yr",
        "geography": "national",
        "baseline": 275,
        "source": "RIVM / CBS",
    },
    "health.net_temp_mortality": {
        "description": "Net temperature-attributable mortality change",
        "units": "deaths/yr",
        "geography": "national",
        "baseline": 0,
        "source": "derived",
    },
    "health.aq_mortality": {
        "description": "Air pollution attributable deaths per year",
        "units": "deaths/yr",
        "geography": "national",
        "baseline": 12000,
        "source": "RIVM / EEA",
    },
    "health.aq_dalys": {
        "description": "DALYs from air pollution",
        "units": "DALYs/yr",
        "geography": "national",
        "baseline": 180000,
        "source": "RIVM / WHO",
    },
    "health.vector_disease_risk": {
        "description": "Vector-borne disease risk index (tick, mosquito)",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.05,
        "source": "RIVM / derived",
    },
    "health.flood_casualties": {
        "description": "Expected annual flood casualties",
        "units": "persons/yr",
        "geography": "national",
        "baseline": 0.1,
        "source": "derived",
    },
    "health.vulnerable_pop_share": {
        "description": "Share of population aged 65+",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.20,
        "source": "CBS",
    },
    "health.population": {
        "description": "Total population",
        "units": "persons",
        "geography": "national",
        "baseline": 17800000,
        "source": "CBS",
    },
}
