"""Water & Delta indicator definitions."""

WATER_INDICATORS = {
    "water.sea_level_rise_cm": {
        "description": "Cumulative sea level rise relative to 1995-2014",
        "units": "cm",
        "geography": "coastal",
        "baseline": 0,
        "source": "KNMI'23 / Deltares",
    },
    "water.storm_surge_risk": {
        "description": "Storm surge risk index",
        "units": "dimensionless",
        "geography": "coastal",
        "baseline": 0.1,
        "source": "derived",
    },
    "water.groundwater_summer": {
        "description": "Summer average groundwater level",
        "units": "m NAP",
        "geography": "national",
        "baseline": -0.5,
        "source": "BRO-GLD",
    },
    "water.groundwater_drought_days": {
        "description": "Days per year below drought threshold",
        "units": "days",
        "geography": "national",
        "baseline": 20,
        "source": "BRO-GLD / derived",
    },
    "water.subsidence_rate_mm_yr": {
        "description": "Land subsidence rate",
        "units": "mm/yr",
        "geography": "polder",
        "baseline": 5,
        "source": "InSAR / BRO",
    },
    "water.rhine_discharge_summer": {
        "description": "Rhine summer discharge at Lobith",
        "units": "m3/s",
        "geography": "river",
        "baseline": 1500,
        "source": "RWS Waterinfo",
    },
    "water.meuse_discharge_summer": {
        "description": "Meuse summer discharge",
        "units": "m3/s",
        "geography": "river",
        "baseline": 150,
        "source": "RWS Waterinfo",
    },
    "water.flood_risk_index": {
        "description": "Composite flood risk index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.1,
        "source": "derived",
    },
    "water.drought_risk_index": {
        "description": "Composite drought risk index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.1,
        "source": "derived",
    },
    "water.salt_intrusion_km": {
        "description": "Salt intrusion distance from coast",
        "units": "km",
        "geography": "coastal",
        "baseline": 25,
        "source": "RWS / derived",
    },
}
