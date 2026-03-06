"""High-level dashboard compositions for NLWM.

Builds full-page multi-domain dashboards that summarise an entire
simulation run or scenario comparison.
"""

from typing import Any

import matplotlib.pyplot as plt
import pandas as pd

from nlwm.visualization.plots import (
    DOMAIN_COLOURS,
    _panel,
    create_summary_table,
    plot_scenario_comparison,
)


def build_overview_dashboard(
    results: dict[int, dict[str, float]],
    figsize: tuple[int, int] = (18, 20),
) -> plt.Figure:
    """
    Build a 5x2 overview dashboard covering all domains.

    Panels (left to right, top to bottom):
    1. Temperature   |  2. Sea-level rise
    3. Heating demand|  4. Renewable share
    5. Crop yield    |  6. MSA biodiversity
    7. Housing stock |  8. EV share
    9. Heat mortality| 10. GDP impact

    Parameters
    ----------
    results : dict[int, dict[str, float]]
        Full simulation results
    figsize : tuple
        Figure size

    Returns
    -------
    plt.Figure
    """
    fig, axes = plt.subplots(5, 2, figsize=figsize)
    years = sorted(results.keys())

    panels = [
        (0, 0, "climate.t_mean", "Temp (degC)", "climate"),
        (0, 1, "water.sea_level_rise_cm", "SLR (cm)", "water"),
        (1, 0, "energy.heating_demand_pj", "Heating (PJ)", "energy"),
        (1, 1, "energy.renewable_share", "Renewable share", "energy"),
        (2, 0, "agri.crop_yield_index", "Crop yield idx", "agri"),
        (2, 1, "land.msa_index", "MSA index", "land"),
        (3, 0, "built.housing_stock_k", "Dwellings (k)", "built"),
        (3, 1, "transport.ev_share", "EV share", "transport"),
        (4, 0, "health.heat_mortality", "Heat deaths", "health"),
        (4, 1, "industry.climate_damage_gdp_pct", "GDP impact (%)", "industry"),
    ]

    for row, col, key, ylabel, domain in panels:
        _panel(axes[row, col], years, results, key, ylabel, DOMAIN_COLOURS[domain])

    fig.suptitle("Netherlands World Model -- Overview", fontsize=16, y=1.01)
    fig.tight_layout()
    return fig


def build_scenario_comparison_dashboard(
    scenario_results: dict[str, dict[int, dict[str, float]]],
    indicators: list[str] | None = None,
    figsize: tuple[int, int] = (16, 14),
) -> plt.Figure:
    """
    Compare multiple scenarios on key indicators.

    Parameters
    ----------
    scenario_results : dict[str, dict[int, dict[str, float]]]
        scenario_name -> year -> indicator dict
    indicators : list[str] | None
        Indicators to compare (defaults to a curated set)
    figsize : tuple
        Figure size

    Returns
    -------
    plt.Figure
    """
    if indicators is None:
        indicators = [
            "climate.t_mean",
            "water.sea_level_rise_cm",
            "energy.emissions_mt_co2",
            "health.heat_mortality",
            "governance.adaptation_cost_eur",
            "agri.crop_yield_index",
        ]

    n = len(indicators)
    cols = 2
    rows = (n + 1) // 2
    fig, axes = plt.subplots(rows, cols, figsize=figsize)
    axes_flat = axes.flatten()

    for i, ind in enumerate(indicators):
        ax = axes_flat[i]
        for name, res in scenario_results.items():
            years = sorted(res.keys())
            vals = [res[y].get(ind) for y in years]
            ax.plot(years, vals, label=name)
        ax.set_title(ind, fontsize=9)
        ax.legend(fontsize=7)
        ax.grid(alpha=0.3)

    # Hide unused axes
    for j in range(i + 1, len(axes_flat)):
        axes_flat[j].set_visible(False)

    fig.suptitle("Scenario Comparison", fontsize=14, y=1.01)
    fig.tight_layout()
    return fig


def build_adaptation_gap_chart(
    baseline_results: dict[int, dict[str, float]],
    adapted_results: dict[int, dict[str, float]],
    indicator: str,
    *,
    title: str | None = None,
    figsize: tuple[int, int] = (12, 6),
) -> plt.Figure:
    """
    Show the adaptation gap between baseline and adapted scenarios.

    Fills the area between the two timeseries to visualise the gap.

    Parameters
    ----------
    baseline_results : dict
        Results without adaptation
    adapted_results : dict
        Results with adaptation
    indicator : str
        Indicator key
    title : str | None
        Chart title
    figsize : tuple
        Figure size

    Returns
    -------
    plt.Figure
    """
    fig, ax = plt.subplots(figsize=figsize)
    years = sorted(baseline_results.keys())

    baseline_vals = [baseline_results[y].get(indicator, 0) for y in years]
    adapted_vals = [adapted_results[y].get(indicator, 0) for y in years]

    ax.plot(years, baseline_vals, label="No adaptation", color="#E63946", linewidth=1.5)
    ax.plot(years, adapted_vals, label="With adaptation", color="#2A9D8F", linewidth=1.5)
    ax.fill_between(years, baseline_vals, adapted_vals, alpha=0.15, color="#457B9D")

    ax.set_xlabel("Year")
    ax.set_ylabel(indicator)
    ax.set_title(title or f"Adaptation gap: {indicator}")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig
