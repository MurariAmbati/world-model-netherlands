"""Transport & Mobility indicator definitions."""

TRANSPORT_INDICATORS = {
    "transport.pkm_total_bn": {
        "description": "Total passenger-kilometres",
        "units": "billion pkm/yr",
        "geography": "national",
        "baseline": 220,
        "source": "KiM / CBS",
    },
    "transport.ev_share": {
        "description": "Battery-electric vehicle share of passenger car fleet",
        "units": "fraction",
        "geography": "national",
        "baseline": 0.25,
        "source": "RDW / RVO",
    },
    "transport.emissions_mt_co2": {
        "description": "Transport sector CO2 emissions",
        "units": "Mt CO2/yr",
        "geography": "national",
        "baseline": 32,
        "source": "Emissieregistratie",
    },
    "transport.cycling_modal_pct": {
        "description": "Cycling mode share of all trips",
        "units": "%",
        "geography": "national",
        "baseline": 27,
        "source": "KiM / ODiN",
    },
    "transport.infra_disruption_days": {
        "description": "Days per year with significant rail/road weather disruption",
        "units": "days",
        "geography": "national",
        "baseline": 5,
        "source": "ProRail / RWS / derived",
    },
    "transport.congestion_hours": {
        "description": "Total annual congestion hours",
        "units": "million hours",
        "geography": "national",
        "baseline": 60,
        "source": "NDW / RWS",
    },
    "transport.freight_tkm_bn": {
        "description": "Freight tonne-kilometres",
        "units": "billion tkm/yr",
        "geography": "national",
        "baseline": 110,
        "source": "CBS / KiM",
    },
    "transport.aviation_pax_m": {
        "description": "Total aviation passengers (Schiphol + regional)",
        "units": "million pax/yr",
        "geography": "national",
        "baseline": 80,
        "source": "Schiphol Group / CBS",
    },
}
