"""Visualization module for NLWM outputs."""

from nlwm.visualization.maps import (
    create_legend_html,
    plot_choropleth,
    plot_comparison_maps,
    plot_netherlands_base,
    plot_point_map,
    plot_risk_map,
)
from nlwm.visualization.plots import (
    create_summary_table,
    plot_climate_dashboard,
    plot_economy_dashboard,
    plot_energy_dashboard,
    plot_health_dashboard,
    plot_scenario_comparison,
    plot_timeseries,
)
from nlwm.visualization.dashboards import (
    build_adaptation_gap_chart,
    build_overview_dashboard,
    build_scenario_comparison_dashboard,
)

__all__ = [
    # Plots
    "plot_timeseries",
    "plot_scenario_comparison",
    "plot_climate_dashboard",
    "plot_health_dashboard",
    "plot_economy_dashboard",
    "plot_energy_dashboard",
    "create_summary_table",
    # Maps
    "plot_netherlands_base",
    "plot_choropleth",
    "plot_risk_map",
    "plot_comparison_maps",
    "plot_point_map",
    "create_legend_html",
    # Dashboards
    "build_overview_dashboard",
    "build_scenario_comparison_dashboard",
    "build_adaptation_gap_chart",
]
