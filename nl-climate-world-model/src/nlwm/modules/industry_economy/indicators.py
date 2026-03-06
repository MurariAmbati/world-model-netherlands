"""Industry & Economy indicator definitions."""

INDUSTRY_INDICATORS = {
    "industry.emissions_mt_co2": {
        "description": "Industrial process and combustion CO2 emissions",
        "units": "Mt CO2/yr",
        "geography": "national",
        "baseline": 55,
        "source": "Emissieregistratie / CBS",
    },
    "industry.energy_use_pj": {
        "description": "Industrial final energy use",
        "units": "PJ/yr",
        "geography": "national",
        "baseline": 1_200,
        "source": "CBS Energiebalans",
    },
    "industry.circular_rate": {
        "description": "Circular material use rate",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.13,
        "source": "CBS / PBL",
    },
    "industry.employment_m": {
        "description": "Total employed persons",
        "units": "million",
        "geography": "national",
        "baseline": 9.5,
        "source": "CBS",
    },
    "industry.labour_productivity_index": {
        "description": "Labour productivity relative to baseline year",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 1.0,
        "source": "CBS / CPB",
    },
    "industry.climate_damage_gdp_pct": {
        "description": "Climate-change damage as share of GDP",
        "units": "%",
        "geography": "national",
        "baseline": 0.3,
        "source": "PBL / derived",
    },
    "industry.trade_balance_bn_eur": {
        "description": "Goods trade balance",
        "units": "billion EUR/yr",
        "geography": "national",
        "baseline": 80,
        "source": "CBS",
    },
    "industry.green_patents_index": {
        "description": "Green-technology patent filings index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 1.0,
        "source": "EPO / RVO / derived",
    },
}
