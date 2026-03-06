"""Energy Systems indicator definitions."""

ENERGY_INDICATORS = {
    "energy.heating_demand_pj": {
        "description": "Annual heating demand",
        "units": "PJ",
        "geography": "national",
        "baseline": 400,
        "source": "CBS / TNO",
    },
    "energy.cooling_demand_pj": {
        "description": "Annual cooling demand",
        "units": "PJ",
        "geography": "national",
        "baseline": 15,
        "source": "CBS / TNO",
    },
    "energy.electricity_demand_pj": {
        "description": "Total electricity demand",
        "units": "PJ",
        "geography": "national",
        "baseline": 450,
        "source": "TenneT / CBS",
    },
    "energy.renewable_share": {
        "description": "Renewable energy share of total generation",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.35,
        "source": "CBS / RVO",
    },
    "energy.solar_generation_pj": {
        "description": "Solar PV generation",
        "units": "PJ",
        "geography": "national",
        "baseline": 25,
        "source": "CBS / TenneT",
    },
    "energy.wind_generation_pj": {
        "description": "Wind energy generation (on+offshore)",
        "units": "PJ",
        "geography": "national",
        "baseline": 60,
        "source": "CBS / TenneT",
    },
    "energy.emissions_mt_co2": {
        "description": "Energy sector CO2 emissions",
        "units": "Mt CO2",
        "geography": "national",
        "baseline": 45,
        "source": "Emissieregistratie",
    },
    "energy.grid_reliability": {
        "description": "Grid reliability index",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.999,
        "source": "TenneT / derived",
    },
    "energy.peak_demand_gw": {
        "description": "Peak electricity demand",
        "units": "GW",
        "geography": "national",
        "baseline": 20,
        "source": "TenneT",
    },
}
