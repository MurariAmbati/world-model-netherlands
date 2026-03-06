"""CBS StatLine data loader.

Loads Dutch statistical data from CBS (Centraal Bureau voor de Statistiek).
"""

from pathlib import Path

import pandas as pd


def load_cbs_parquet(path: Path) -> pd.DataFrame:
    """
    Load CBS data from parquet.
    
    Parameters
    ----------
    path : Path
        Path to parquet file
        
    Returns
    -------
    pd.DataFrame
        CBS data
    """
    return pd.read_parquet(path)


def load_cbs_csv(path: Path, **kwargs) -> pd.DataFrame:
    """
    Load CBS data from CSV.
    
    Parameters
    ----------
    path : Path
        Path to CSV file
    **kwargs
        Additional pandas read_csv arguments
        
    Returns
    -------
    pd.DataFrame
        CBS data
    """
    return pd.read_csv(path, sep=";", **kwargs)


def load_energy_balance(path: Path) -> pd.DataFrame:
    """
    Load CBS energy balance data.
    
    Parameters
    ----------
    path : Path
        Path to energy balance file
        
    Returns
    -------
    pd.DataFrame
        Energy balance with columns: year, carrier, sector, value_pj
    """
    df = pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path, sep=";")
    
    # Standardize column names
    column_mapping = {
        "Perioden": "year",
        "EnergiedragersoflEnergievoorziening": "carrier",
        "Sectoren": "sector",
        "TotaalAanbodEnVerbruikVanEnergie_1": "value_pj",
    }
    
    df = df.rename(columns={k: v for k, v in column_mapping.items() if k in df.columns})
    
    return df


def load_population_data(path: Path) -> pd.DataFrame:
    """
    Load CBS population data.
    
    Parameters
    ----------
    path : Path
        Path to population file
        
    Returns
    -------
    pd.DataFrame
        Population data by region
    """
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path, sep=";")


def load_mortality_data(path: Path) -> pd.DataFrame:
    """
    Load CBS mortality data.
    
    Parameters
    ----------
    path : Path
        Path to mortality file
        
    Returns
    -------
    pd.DataFrame
        Mortality data
    """
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path, sep=";")


def compute_energy_totals(
    energy_df: pd.DataFrame,
    group_by: list[str] | None = None,
) -> pd.DataFrame:
    """
    Compute energy totals by grouping.
    
    Parameters
    ----------
    energy_df : pd.DataFrame
        Energy balance data
    group_by : list[str] | None
        Grouping columns
        
    Returns
    -------
    pd.DataFrame
        Aggregated energy data
    """
    if group_by is None:
        group_by = ["year"]
    
    value_col = "value_pj" if "value_pj" in energy_df.columns else energy_df.select_dtypes(include=["number"]).columns[0]
    
    return energy_df.groupby(group_by)[value_col].sum().reset_index()


def compute_renewable_share(
    energy_df: pd.DataFrame,
    renewable_carriers: list[str] | None = None,
) -> pd.DataFrame:
    """
    Compute renewable energy share.
    
    Parameters
    ----------
    energy_df : pd.DataFrame
        Energy balance data
    renewable_carriers : list[str] | None
        List of renewable energy carriers
        
    Returns
    -------
    pd.DataFrame
        Renewable share by year
    """
    if renewable_carriers is None:
        renewable_carriers = [
            "wind", "solar", "biomass", "hydro", "geothermal",
            "windenergie", "zonne-energie", "biomassa", "waterkracht",
        ]
    
    carrier_col = "carrier" if "carrier" in energy_df.columns else None
    if carrier_col is None:
        return pd.DataFrame()
    
    # Flag renewable carriers
    energy_df = energy_df.copy()
    energy_df["is_renewable"] = energy_df[carrier_col].str.lower().isin([c.lower() for c in renewable_carriers])
    
    value_col = "value_pj" if "value_pj" in energy_df.columns else energy_df.select_dtypes(include=["number"]).columns[0]
    
    # Compute share
    totals = energy_df.groupby("year")[value_col].sum()
    renewable = energy_df[energy_df["is_renewable"]].groupby("year")[value_col].sum()
    
    result = pd.DataFrame({
        "total_pj": totals,
        "renewable_pj": renewable,
    })
    result["renewable_share"] = result["renewable_pj"] / result["total_pj"]
    
    return result


def compute_emission_factors(
    energy_df: pd.DataFrame,
    emission_factors: dict | None = None,
) -> pd.DataFrame:
    """
    Apply emission factors to energy data.
    
    Parameters
    ----------
    energy_df : pd.DataFrame
        Energy consumption data
    emission_factors : dict | None
        Emission factors (kg CO2/GJ) by carrier
        
    Returns
    -------
    pd.DataFrame
        Energy with emissions
    """
    if emission_factors is None:
        # Default emission factors (kg CO2/GJ)
        emission_factors = {
            "coal": 94.6,
            "kolen": 94.6,
            "oil": 73.3,
            "olie": 73.3,
            "natural_gas": 56.1,
            "aardgas": 56.1,
            "electricity": 0.0,  # Depends on grid mix
            "elektriciteit": 0.0,
            "wind": 0.0,
            "solar": 0.0,
            "biomass": 0.0,  # Considered neutral
        }
    
    carrier_col = "carrier" if "carrier" in energy_df.columns else None
    value_col = "value_pj" if "value_pj" in energy_df.columns else None
    
    if carrier_col is None or value_col is None:
        return energy_df
    
    result = energy_df.copy()
    
    # Map emission factors
    result["emission_factor"] = result[carrier_col].str.lower().map(
        {k.lower(): v for k, v in emission_factors.items()}
    ).fillna(0)
    
    # Compute emissions (PJ * 1e9 MJ/PJ * 1e-3 kg/MJ = 1e6 kg = kt)
    result["emissions_kt_co2"] = result[value_col] * result["emission_factor"] * 1e6 / 1e6
    
    return result


def load_health_statistics(path: Path) -> pd.DataFrame:
    """
    Load CBS health statistics.
    
    Parameters
    ----------
    path : Path
        Path to health stats file
        
    Returns
    -------
    pd.DataFrame
        Health statistics
    """
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path, sep=";")


def compute_age_demographics(
    population_df: pd.DataFrame,
    age_col: str = "age",
    pop_col: str = "population",
) -> pd.DataFrame:
    """
    Compute age-based demographics.
    
    Parameters
    ----------
    population_df : pd.DataFrame
        Population data with age breakdown
    age_col : str
        Age column
    pop_col : str
        Population column
        
    Returns
    -------
    pd.DataFrame
        Age demographics summary
    """
    result = population_df.copy()
    
    # Create age groups
    if age_col in result.columns:
        result["age_group"] = pd.cut(
            result[age_col],
            bins=[0, 18, 65, 80, 120],
            labels=["0-17", "18-64", "65-79", "80+"],
        )
    
    return result


def compute_vulnerable_population(
    population_df: pd.DataFrame,
    age_col: str = "age",
    pop_col: str = "population",
    vulnerable_age: int = 65,
) -> pd.DataFrame:
    """
    Identify climate-vulnerable population (elderly).
    
    Parameters
    ----------
    population_df : pd.DataFrame
        Population data
    age_col : str
        Age column
    pop_col : str
        Population column
    vulnerable_age : int
        Age threshold for vulnerability
        
    Returns
    -------
    pd.DataFrame
        Vulnerable population summary
    """
    if age_col not in population_df.columns or pop_col not in population_df.columns:
        return pd.DataFrame()
    
    total_pop = population_df[pop_col].sum()
    vulnerable_pop = population_df[population_df[age_col] >= vulnerable_age][pop_col].sum()
    
    return pd.DataFrame({
        "total_population": [total_pop],
        "vulnerable_population": [vulnerable_pop],
        "vulnerable_share": [vulnerable_pop / total_pop if total_pop > 0 else 0],
    })
