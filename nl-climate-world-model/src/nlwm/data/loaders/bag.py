"""BAG (Basisregistratie Adressen en Gebouwen) data loader.

Loads Dutch building-registry data from BAG exports.
"""

from pathlib import Path

import pandas as pd


def load_bag_parquet(path: Path) -> pd.DataFrame:
    """
    Load BAG building data from parquet.

    Parameters
    ----------
    path : Path
        Path to parquet file

    Returns
    -------
    pd.DataFrame
        BAG building-level data
    """
    return pd.read_parquet(path)


def load_bag_csv(path: Path, **kwargs) -> pd.DataFrame:
    """
    Load BAG data from CSV export.

    Parameters
    ----------
    path : Path
        Path to CSV file
    **kwargs
        Additional pandas read_csv arguments

    Returns
    -------
    pd.DataFrame
        BAG data
    """
    return pd.read_csv(path, sep=";", **kwargs)


def compute_building_age_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute building age distribution from BAG data.

    Parameters
    ----------
    df : pd.DataFrame
        BAG building data with ``bouwjaar`` column

    Returns
    -------
    pd.DataFrame
        Age-bracket distribution
    """
    bins = [0, 1945, 1975, 1992, 2006, 2015, 2030, 9999]
    labels = ["<1945", "1945-1974", "1975-1991", "1992-2005", "2006-2014", "2015-2029", "2030+"]
    df = df.copy()
    df["age_bracket"] = pd.cut(df["bouwjaar"], bins=bins, labels=labels, right=False)
    return df.groupby("age_bracket", observed=False).size().reset_index(name="count")


def compute_energy_label_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute energy label distribution.

    Parameters
    ----------
    df : pd.DataFrame
        BAG + EP-online merged data with ``energielabel`` column

    Returns
    -------
    pd.DataFrame
        Label counts (A++, A+, A, B, C, D, E, F, G)
    """
    return df.groupby("energielabel", observed=False).size().reset_index(name="count")


def compute_dwelling_density(
    df: pd.DataFrame,
    boundary_col: str = "gemeente_naam",
) -> pd.DataFrame:
    """
    Compute dwelling density per administrative unit.

    Parameters
    ----------
    df : pd.DataFrame
        BAG data with geometry or gemeente column
    boundary_col : str
        Column for grouping

    Returns
    -------
    pd.DataFrame
        Dwellings per unit
    """
    return df.groupby(boundary_col).size().reset_index(name="n_dwellings")


def compute_flood_exposure_buildings(
    df: pd.DataFrame,
    flood_zone_col: str = "in_flood_zone",
) -> pd.DataFrame:
    """
    Count buildings inside flood-risk zones.

    Parameters
    ----------
    df : pd.DataFrame
        BAG data with boolean flood-zone flag
    flood_zone_col : str
        Name of the boolean column

    Returns
    -------
    pd.DataFrame
        Summary of exposed / non-exposed buildings
    """
    return (
        df.groupby(flood_zone_col)
        .size()
        .reset_index(name="n_buildings")
    )


def classify_heat_vulnerability(
    df: pd.DataFrame,
    label_col: str = "energielabel",
    age_col: str = "bouwjaar",
) -> pd.DataFrame:
    """
    Classify buildings by heat-vulnerability risk.

    Older buildings with poor insulation (label D-G) have higher
    overheat risk during heatwaves, while very well-insulated new
    buildings may also overheat (airtightness).

    Parameters
    ----------
    df : pd.DataFrame
        BAG + EP-online data
    label_col : str
        Energy label column
    age_col : str
        Construction year column

    Returns
    -------
    pd.DataFrame
        DataFrame with ``heat_vuln`` category column
    """
    df = df.copy()
    conditions = [
        (df[label_col].isin(["D", "E", "F", "G"])),
        (df[label_col].isin(["A++", "A+", "A"])) & (df[age_col] >= 2015),
    ]
    choices = ["poor_insulation_risk", "overheat_airtight_risk"]
    df["heat_vuln"] = "low"
    for cond, choice in zip(conditions, choices):
        df.loc[cond, "heat_vuln"] = choice
    return df
