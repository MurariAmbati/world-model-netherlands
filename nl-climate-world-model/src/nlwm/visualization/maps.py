"""Map visualizations for NLWM spatial outputs."""

from pathlib import Path
from typing import Any

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np

# Color maps for different variables
COLORMAPS = {
    "temperature": "RdYlBu_r",
    "precipitation": "YlGnBu",
    "flood_risk": "Blues",
    "drought_risk": "YlOrBr",
    "elevation": "terrain",
    "population": "YlOrRd",
    "health": "PuRd",
    "default": "viridis",
}


def plot_netherlands_base(
    gdf: gpd.GeoDataFrame | None = None,
    figsize: tuple[int, int] = (10, 12),
    title: str | None = None,
) -> tuple[plt.Figure, plt.Axes]:
    """
    Create base map of Netherlands.
    
    Parameters
    ----------
    gdf : gpd.GeoDataFrame | None
        Boundary GeoDataFrame (creates simple if None)
    figsize : tuple
        Figure size
    title : str | None
        Map title
        
    Returns
    -------
    tuple[plt.Figure, plt.Axes]
        Figure and axes
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    if gdf is not None:
        gdf.plot(ax=ax, facecolor="none", edgecolor="black", linewidth=0.5)
    
    ax.set_aspect("equal")
    ax.axis("off")
    
    if title:
        ax.set_title(title, fontsize=14, fontweight="bold")
    
    return fig, ax


def plot_choropleth(
    gdf: gpd.GeoDataFrame,
    column: str,
    cmap: str | None = None,
    title: str | None = None,
    legend_label: str | None = None,
    figsize: tuple[int, int] = (10, 12),
    vmin: float | None = None,
    vmax: float | None = None,
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create choropleth map.
    
    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        GeoDataFrame with data
    column : str
        Column to visualize
    cmap : str | None
        Colormap name
    title : str | None
        Map title
    legend_label : str | None
        Legend label
    figsize : tuple
        Figure size
    vmin : float | None
        Minimum value for color scale
    vmax : float | None
        Maximum value for color scale
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    fig, ax = plt.subplots(figsize=figsize)
    
    # Determine colormap
    if cmap is None:
        for key, cm in COLORMAPS.items():
            if key in column.lower():
                cmap = cm
                break
        else:
            cmap = COLORMAPS["default"]
    
    # Plot
    gdf.plot(
        column=column,
        ax=ax,
        cmap=cmap,
        legend=True,
        legend_kwds={
            "label": legend_label or column,
            "orientation": "horizontal",
            "shrink": 0.6,
            "pad": 0.05,
        },
        vmin=vmin,
        vmax=vmax,
        edgecolor="white",
        linewidth=0.3,
    )
    
    ax.set_aspect("equal")
    ax.axis("off")
    
    if title:
        ax.set_title(title, fontsize=14, fontweight="bold")
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_risk_map(
    gdf: gpd.GeoDataFrame,
    risk_column: str,
    risk_type: str = "flood",
    title: str | None = None,
    figsize: tuple[int, int] = (10, 12),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Plot risk map with appropriate styling.
    
    Parameters
    ----------
    gdf : gpd.GeoDataFrame
        GeoDataFrame with risk data
    risk_column : str
        Column containing risk values (0-1)
    risk_type : str
        Type of risk (flood, drought, heat)
    title : str | None
        Map title
    figsize : tuple
        Figure size
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    risk_cmaps = {
        "flood": "Blues",
        "drought": "YlOrBr",
        "heat": "YlOrRd",
        "health": "Purples",
    }
    
    cmap = risk_cmaps.get(risk_type, "Reds")
    
    return plot_choropleth(
        gdf,
        risk_column,
        cmap=cmap,
        title=title or f"{risk_type.title()} Risk",
        legend_label=f"{risk_type.title()} Risk Index",
        vmin=0,
        vmax=1,
        figsize=figsize,
        save_path=save_path,
    )


def plot_comparison_maps(
    gdfs: dict[str, gpd.GeoDataFrame],
    column: str,
    titles: dict[str, str] | None = None,
    cmap: str = "viridis",
    figsize: tuple[int, int] = (16, 8),
    shared_scale: bool = True,
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Create side-by-side comparison maps.
    
    Parameters
    ----------
    gdfs : dict[str, gpd.GeoDataFrame]
        GeoDataFrames by scenario name
    column : str
        Column to visualize
    titles : dict[str, str] | None
        Custom titles by scenario
    cmap : str
        Colormap name
    figsize : tuple
        Figure size
    shared_scale : bool
        Use same color scale for all maps
    save_path : Path | None
        Path to save figure
        
    Returns
    -------
    plt.Figure
        Figure object
    """
    n_maps = len(gdfs)
    fig, axes = plt.subplots(1, n_maps, figsize=figsize)
    
    if n_maps == 1:
        axes = [axes]
    
    # Get shared scale
    if shared_scale:
        vmin = min(gdf[column].min() for gdf in gdfs.values())
        vmax = max(gdf[column].max() for gdf in gdfs.values())
    else:
        vmin, vmax = None, None
    
    for ax, (name, gdf) in zip(axes, gdfs.items()):
        gdf.plot(
            column=column,
            ax=ax,
            cmap=cmap,
            legend=True,
            vmin=vmin,
            vmax=vmax,
            edgecolor="white",
            linewidth=0.2,
        )
        ax.set_aspect("equal")
        ax.axis("off")
        
        title = titles.get(name, name) if titles else name
        ax.set_title(title, fontsize=12)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def plot_point_map(
    points: gpd.GeoDataFrame,
    value_column: str | None = None,
    boundary: gpd.GeoDataFrame | None = None,
    cmap: str = "viridis",
    marker_size: float = 10,
    title: str | None = None,
    figsize: tuple[int, int] = (10, 12),
    save_path: Path | None = None,
) -> plt.Figure:
    """
    Plot point data on map.
    
    Parameters
    ----------
    points : gpd.GeoDataFrame
        Point features
    value_column : str | None
        Column for coloring points
    boundary : gpd.GeoDataFrame | None
        Boundary to overlay
    cmap : str
        Colormap name
    marker_size : float
        Point size
    title : str | None
        Map title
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
    
    # Plot boundary
    if boundary is not None:
        boundary.plot(ax=ax, facecolor="lightgray", edgecolor="black", linewidth=0.5)
    
    # Plot points
    if value_column and value_column in points.columns:
        points.plot(
            column=value_column,
            ax=ax,
            cmap=cmap,
            markersize=marker_size,
            legend=True,
        )
    else:
        points.plot(ax=ax, markersize=marker_size, color="red")
    
    ax.set_aspect("equal")
    ax.axis("off")
    
    if title:
        ax.set_title(title, fontsize=14, fontweight="bold")
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight")
    
    return fig


def create_legend_html(
    colors: list[str],
    labels: list[str],
    title: str = "Legend",
) -> str:
    """
    Create HTML legend for web maps.
    
    Parameters
    ----------
    colors : list[str]
        List of colors
    labels : list[str]
        List of labels
    title : str
        Legend title
        
    Returns
    -------
    str
        HTML string
    """
    items = ""
    for color, label in zip(colors, labels):
        items += f"""
        <div style="display: flex; align-items: center; margin: 2px 0;">
            <div style="width: 20px; height: 12px; background-color: {color}; margin-right: 5px; border: 1px solid #999;"></div>
            <span style="font-size: 11px;">{label}</span>
        </div>
        """
    
    return f"""
    <div style="background: white; padding: 10px; border-radius: 5px; box-shadow: 0 1px 5px rgba(0,0,0,0.3);">
        <div style="font-weight: bold; margin-bottom: 5px;">{title}</div>
        {items}
    </div>
    """
