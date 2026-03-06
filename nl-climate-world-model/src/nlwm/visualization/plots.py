"""Plotting utilities for NLWM outputs."""

from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

# Set style
plt.style.use("seaborn-v0_8-whitegrid")


def plot_timeseries(
    df: pd.DataFrame,
    columns: list[str],
    title: str | None = None,
    ylabel: str | None = None,
    figsize: tuple[int, int] = (12, 6),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Plot time series of selected columns.
    
    Parameters
    ----------
    df : pd.DataFrame
        Timeseries data with year index
    columns : list[str]
        Columns to plot
    title : str | None
        Plot title
    ylabel : str | None
        Y-axis label
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    for col in columns:
        if col in df.columns:
            ax.plot(df.index, df[col], label=col, linewidth=2)
    
    ax.set_xlabel("Year")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_scenario_comparison(
    results: dict[str, pd.DataFrame],
    column: str,
    title: str | None = None,
    ylabel: str | None = None,
    figsize: tuple[int, int] = (12, 6),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Compare scenarios for a single variable.
    
    Parameters
    ----------
    results : dict[str, pd.DataFrame]
        Results by scenario name
    column : str
        Column to compare
    title : str | None
        Plot title
    ylabel : str | None
        Y-axis label
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    for scenario_name, df in results.items():
        if column in df.columns:
            ax.plot(df.index, df[column], label=scenario_name, linewidth=2)
    
    ax.set_xlabel("Year")
    if ylabel:
        ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title)
    else:
        ax.set_title(column)
    
    ax.legend(loc="best")
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_climate_dashboard(
    df: pd.DataFrame,
    scenario_name: str = "",
    figsize: tuple[int, int] = (14, 10),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create climate dashboard with key indicators.
    
    Parameters
    ----------
    df : pd.DataFrame
        Simulation results
    scenario_name : str
        Scenario name for title
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(2, 3, figsize=figsize)
    
    # Temperature
    ax = axes[0, 0]
    if "climate.t_mean" in df.columns:
        ax.plot(df.index, df["climate.t_mean"], color="red", linewidth=2)
        ax.set_ylabel("°C")
        ax.set_title("Mean Temperature")
        ax.grid(True, alpha=0.3)
    
    # Precipitation
    ax = axes[0, 1]
    if "climate.precip_annual" in df.columns:
        ax.plot(df.index, df["climate.precip_annual"], color="blue", linewidth=2)
        ax.set_ylabel("mm/year")
        ax.set_title("Annual Precipitation")
        ax.grid(True, alpha=0.3)
    
    # Heatwave days
    ax = axes[0, 2]
    if "climate.heatwave_days" in df.columns:
        ax.fill_between(df.index, 0, df["climate.heatwave_days"], color="orange", alpha=0.7)
        ax.set_ylabel("days/year")
        ax.set_title("Heatwave Days")
        ax.grid(True, alpha=0.3)
    
    # Sea level rise
    ax = axes[1, 0]
    if "water.sea_level_rise_cm" in df.columns:
        ax.fill_between(df.index, 0, df["water.sea_level_rise_cm"], color="teal", alpha=0.7)
        ax.set_ylabel("cm")
        ax.set_title("Sea Level Rise")
        ax.grid(True, alpha=0.3)
    
    # Flood risk
    ax = axes[1, 1]
    if "water.flood_risk_index" in df.columns:
        ax.plot(df.index, df["water.flood_risk_index"], color="darkblue", linewidth=2)
        ax.set_ylabel("Index (0-1)")
        ax.set_title("Flood Risk Index")
        ax.set_ylim(0, 1)
        ax.grid(True, alpha=0.3)
    
    # Drought risk
    ax = axes[1, 2]
    if "water.drought_risk_index" in df.columns:
        ax.plot(df.index, df["water.drought_risk_index"], color="brown", linewidth=2)
        ax.set_ylabel("Index (0-1)")
        ax.set_title("Drought Risk Index")
        ax.set_ylim(0, 1)
        ax.grid(True, alpha=0.3)
    
    for ax in axes.flat:
        ax.set_xlabel("Year")
    
    fig.suptitle(f"Climate Indicators - {scenario_name}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_health_dashboard(
    df: pd.DataFrame,
    scenario_name: str = "",
    figsize: tuple[int, int] = (14, 8),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create health impacts dashboard.
    
    Parameters
    ----------
    df : pd.DataFrame
        Simulation results
    scenario_name : str
        Scenario name for title
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    
    # Heat mortality
    ax = axes[0, 0]
    if "health.heat_mortality" in df.columns:
        ax.fill_between(df.index, 0, df["health.heat_mortality"], color="red", alpha=0.6)
        ax.set_ylabel("Deaths/year")
        ax.set_title("Heat-Attributable Mortality")
        ax.grid(True, alpha=0.3)
    
    # Net temperature mortality
    ax = axes[0, 1]
    if "health.net_temp_mortality" in df.columns:
        colors = ["green" if v < 0 else "red" for v in df["health.net_temp_mortality"]]
        ax.bar(df.index, df["health.net_temp_mortality"], color=colors, alpha=0.6)
        ax.axhline(y=0, color="black", linestyle="-", linewidth=0.5)
        ax.set_ylabel("Deaths/year")
        ax.set_title("Net Temperature Mortality (Heat - Cold)")
        ax.grid(True, alpha=0.3)
    
    # Air quality mortality
    ax = axes[1, 0]
    if "health.aq_mortality" in df.columns:
        ax.plot(df.index, df["health.aq_mortality"], color="gray", linewidth=2)
        ax.set_ylabel("Deaths/year")
        ax.set_title("Air Pollution Mortality")
        ax.grid(True, alpha=0.3)
    
    # Vulnerable population
    ax = axes[1, 1]
    if "health.vulnerable_pop_share" in df.columns:
        ax.fill_between(df.index, 0, df["health.vulnerable_pop_share"] * 100, color="purple", alpha=0.5)
        ax.set_ylabel("% of population")
        ax.set_title("Vulnerable Population (65+)")
        ax.grid(True, alpha=0.3)
    
    for ax in axes.flat:
        ax.set_xlabel("Year")
    
    fig.suptitle(f"Health Impacts - {scenario_name}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_economy_dashboard(
    df: pd.DataFrame,
    scenario_name: str = "",
    figsize: tuple[int, int] = (14, 8),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create economic impacts dashboard.
    
    Parameters
    ----------
    df : pd.DataFrame
        Simulation results
    scenario_name : str
        Scenario name for title
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    
    # Adaptation costs
    ax = axes[0, 0]
    if "governance.adaptation_cost_eur" in df.columns:
        costs_bn = df["governance.adaptation_cost_eur"] / 1e9
        ax.fill_between(df.index, 0, costs_bn, color="blue", alpha=0.5)
        ax.set_ylabel("Billion EUR/year")
        ax.set_title("Adaptation Spending")
        ax.grid(True, alpha=0.3)
    
    # Climate damages
    ax = axes[0, 1]
    if "governance.climate_damage_eur" in df.columns:
        damages_bn = df["governance.climate_damage_eur"] / 1e9
        ax.fill_between(df.index, 0, damages_bn, color="red", alpha=0.5)
        ax.set_ylabel("Billion EUR/year")
        ax.set_title("Climate Damages")
        ax.grid(True, alpha=0.3)
    
    # GDP impact
    ax = axes[1, 0]
    if "governance.gdp_impact_pct" in df.columns:
        ax.plot(df.index, df["governance.gdp_impact_pct"], color="darkgreen", linewidth=2)
        ax.axhline(y=0, color="black", linestyle="--", linewidth=0.5)
        ax.set_ylabel("% of GDP")
        ax.set_title("Climate-Related GDP Impact")
        ax.grid(True, alpha=0.3)
    
    # Policy effectiveness
    ax = axes[1, 1]
    if "governance.policy_effectiveness" in df.columns:
        ax.plot(df.index, df["governance.policy_effectiveness"], color="purple", linewidth=2)
        ax.set_ylabel("Index (0-1)")
        ax.set_title("Policy Effectiveness")
        ax.set_ylim(0, 1)
        ax.grid(True, alpha=0.3)
    
    for ax in axes.flat:
        ax.set_xlabel("Year")
    
    fig.suptitle(f"Economic Impacts - {scenario_name}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_energy_dashboard(
    df: pd.DataFrame,
    scenario_name: str = "",
    figsize: tuple[int, int] = (14, 8),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create energy system dashboard.
    
    Parameters
    ----------
    df : pd.DataFrame
        Simulation results
    scenario_name : str
        Scenario name for title
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, axes = plt.subplots(2, 2, figsize=figsize)
    
    # Energy demand
    ax = axes[0, 0]
    if "energy.heating_demand_pj" in df.columns and "energy.cooling_demand_pj" in df.columns:
        ax.stackplot(
            df.index,
            df["energy.heating_demand_pj"],
            df["energy.cooling_demand_pj"],
            labels=["Heating", "Cooling"],
            colors=["orange", "lightblue"],
            alpha=0.7,
        )
        ax.set_ylabel("PJ/year")
        ax.set_title("Heating & Cooling Demand")
        ax.legend(loc="best")
        ax.grid(True, alpha=0.3)
    
    # Renewable share
    ax = axes[0, 1]
    if "energy.renewable_share" in df.columns:
        ax.fill_between(df.index, 0, df["energy.renewable_share"] * 100, color="green", alpha=0.6)
        ax.set_ylabel("%")
        ax.set_title("Renewable Energy Share")
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)
    
    # Emissions
    ax = axes[1, 0]
    if "energy.emissions_mt_co2" in df.columns:
        ax.fill_between(df.index, 0, df["energy.emissions_mt_co2"], color="gray", alpha=0.7)
        ax.set_ylabel("Mt CO2/year")
        ax.set_title("Energy Sector Emissions")
        ax.grid(True, alpha=0.3)
    
    # Grid reliability
    ax = axes[1, 1]
    if "energy.grid_reliability" in df.columns:
        ax.plot(df.index, df["energy.grid_reliability"] * 100, color="blue", linewidth=2)
        ax.set_ylabel("% reliability")
        ax.set_title("Grid Reliability")
        ax.set_ylim(99, 100)
        ax.grid(True, alpha=0.3)
    
    for ax in axes.flat:
        ax.set_xlabel("Year")
    
    fig.suptitle(f"Energy System - {scenario_name}", fontsize=14, fontweight="bold")
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def create_summary_table(
    df: pd.DataFrame,
    years: list[int] | None = None,
) -> pd.DataFrame:
    """
    Create summary table of key indicators.
    
    Parameters
    ----------
    df : pd.DataFrame
        Simulation results
    years : list[int] | None
        Years to include (defaults to first, mid, last)
        
    Returns
    -------
    pd.DataFrame
        Summary table
    """
    if years is None:
        years = [df.index[0], df.index[len(df) // 2], df.index[-1]]
    
    # Key indicators
    indicators = {
        "Temperature (°C)": "climate.t_mean",
        "Heatwave days": "climate.heatwave_days",
        "Sea level rise (cm)": "water.sea_level_rise_cm",
        "Flood risk index": "water.flood_risk_index",
        "Heat mortality": "health.heat_mortality",
        "Renewable share (%)": "energy.renewable_share",
        "Emissions (Mt CO2)": "energy.emissions_mt_co2",
        "GDP impact (%)": "governance.gdp_impact_pct",
    }
    
    # Build table
    data = {}
    for label, col in indicators.items():
        if col in df.columns:
            values = []
            for year in years:
                if year in df.index:
                    val = df.loc[year, col]
                    if "share" in col.lower() or "%" in label:
                        val = val * 100 if val < 1 else val
                    values.append(round(val, 2))
                else:
                    values.append(None)
            data[label] = values
    
    summary = pd.DataFrame(data, index=years)
    summary.index.name = "Year"
    
    return summary.T
