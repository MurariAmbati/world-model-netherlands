# CBS StatLine Pipeline Rules

from pathlib import Path

RAW_DIR = Path(config.get("data", {}).get("raw", "data/raw"))
PROCESSED_DIR = Path(config.get("data", {}).get("processed", "data/processed"))


rule fetch_cbs_energy:
    """Fetch CBS energy balance data"""
    output:
        RAW_DIR / "cbs/energy_balance.json"
    params:
        table_id = "83140NED",
        api_url = "https://opendata.cbs.nl/ODataApi/odata/"
    script:
        "../scripts/fetch_cbs.py"


rule fetch_cbs_population:
    """Fetch CBS population forecast data"""
    output:
        RAW_DIR / "cbs/population_forecast.json"
    params:
        table_id = "84646NED",
        api_url = "https://opendata.cbs.nl/ODataApi/odata/"
    script:
        "../scripts/fetch_cbs.py"


rule fetch_cbs_economy:
    """Fetch CBS economic data (GDP, etc.)"""
    output:
        RAW_DIR / "cbs/gdp.json"
    params:
        table_id = "84087NED",
        api_url = "https://opendata.cbs.nl/ODataApi/odata/"
    script:
        "../scripts/fetch_cbs.py"


rule process_cbs_energy:
    """Process CBS energy data to standard format"""
    input:
        RAW_DIR / "cbs/energy_balance.json"
    output:
        PROCESSED_DIR / "socioeconomic/cbs_energy_balance.parquet"
    script:
        "../scripts/process_cbs_energy.py"


rule process_cbs_population:
    """Process CBS population forecast"""
    input:
        RAW_DIR / "cbs/population_forecast.json"
    output:
        PROCESSED_DIR / "socioeconomic/cbs_population_forecast.parquet"
    script:
        "../scripts/process_cbs_population.py"
