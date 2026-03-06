"""Governance & Finance indicator definitions."""

GOVERNANCE_INDICATORS = {
    "governance.adaptation_cost_eur": {
        "description": "Total annual climate adaptation spending",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 3_000_000_000,
        "source": "Delta Programme / PBL",
    },
    "governance.flood_defense_cost_eur": {
        "description": "Annual flood defense investment",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 1_500_000_000,
        "source": "Delta Fund",
    },
    "governance.water_management_cost_eur": {
        "description": "Annual water management costs",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 500_000_000,
        "source": "Waterschappen / RWS",
    },
    "governance.health_cost_eur": {
        "description": "Climate-related health costs",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 500_000_000,
        "source": "RIVM / derived",
    },
    "governance.climate_damage_eur": {
        "description": "Total climate-related economic damages",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 1_000_000_000,
        "source": "PBL / derived",
    },
    "governance.insurance_payouts_eur": {
        "description": "Climate-related insurance payouts",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 300_000_000,
        "source": "Verbond van Verzekeraars",
    },
    "governance.gdp_eur": {
        "description": "Gross domestic product",
        "units": "EUR/yr",
        "geography": "national",
        "baseline": 1_000_000_000_000,
        "source": "CBS",
    },
    "governance.gdp_impact_pct": {
        "description": "GDP impact of climate change",
        "units": "%",
        "geography": "national",
        "baseline": 0.3,
        "source": "derived",
    },
    "governance.policy_effectiveness": {
        "description": "Policy effectiveness index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.5,
        "source": "derived",
    },
    "governance.stranded_assets_risk": {
        "description": "Fossil fuel stranded assets risk index",
        "units": "dimensionless",
        "geography": "national",
        "baseline": 0.3,
        "source": "derived",
    },
}
