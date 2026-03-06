"""
Visualization Module

Provides visualization capabilities for the Netherlands Climate World Model:
- Time series plots
- Spatial maps (using folium/leaflet)
- Dashboard components
- Scenario comparison charts
"""

from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import json


@dataclass
class PlotConfig:
    """Configuration for a plot."""
    title: str
    xlabel: str
    ylabel: str
    width: int = 800
    height: int = 400
    legend: bool = True


class TimeSeriesPlotter:
    """Plot time series data."""
    
    def __init__(self):
        self.colors = [
            "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728",
            "#9467bd", "#8c564b", "#e377c2", "#7f7f7f"
        ]
    
    def plot_scenario_comparison(
        self,
        data: Dict[str, Dict[int, float]],
        config: PlotConfig
    ) -> Dict[str, Any]:
        """
        Create scenario comparison plot data.
        
        Args:
            data: {scenario_name: {year: value}}
            config: Plot configuration
            
        Returns:
            Vega-Lite specification
        """
        # Convert to list format for Vega-Lite
        values = []
        for i, (scenario, timeseries) in enumerate(data.items()):
            for year, value in timeseries.items():
                values.append({
                    "year": year,
                    "value": value,
                    "scenario": scenario
                })
        
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "title": config.title,
            "width": config.width,
            "height": config.height,
            "data": {"values": values},
            "mark": "line",
            "encoding": {
                "x": {"field": "year", "type": "temporal", "title": config.xlabel},
                "y": {"field": "value", "type": "quantitative", "title": config.ylabel},
                "color": {"field": "scenario", "type": "nominal"}
            }
        }
        
        return spec
    
    def plot_multi_variable(
        self,
        data: Dict[str, Dict[int, float]],
        config: PlotConfig,
        normalize: bool = False
    ) -> Dict[str, Any]:
        """
        Plot multiple variables on same chart.
        
        Args:
            data: {variable_name: {year: value}}
            config: Plot configuration
            normalize: Whether to normalize values to 0-1 range
        """
        values = []
        for variable, timeseries in data.items():
            if normalize:
                min_val = min(timeseries.values())
                max_val = max(timeseries.values())
                range_val = max_val - min_val if max_val != min_val else 1
            
            for year, value in timeseries.items():
                if normalize:
                    value = (value - min_val) / range_val
                values.append({
                    "year": year,
                    "value": value,
                    "variable": variable
                })
        
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "title": config.title,
            "width": config.width,
            "height": config.height,
            "data": {"values": values},
            "mark": {"type": "line", "point": True},
            "encoding": {
                "x": {"field": "year", "type": "ordinal", "title": config.xlabel},
                "y": {"field": "value", "type": "quantitative", "title": config.ylabel},
                "color": {"field": "variable", "type": "nominal"}
            }
        }
        
        return spec


class MapVisualizer:
    """Visualize spatial data on maps."""
    
    # Netherlands bounds
    NL_BOUNDS = [[50.75, 3.37], [53.47, 7.21]]
    NL_CENTER = [52.1, 5.3]
    
    def __init__(self):
        self.default_style = {
            "color": "#3388ff",
            "weight": 2,
            "fillOpacity": 0.5
        }
    
    def create_base_map(
        self,
        center: Optional[Tuple[float, float]] = None,
        zoom: int = 8
    ) -> Dict[str, Any]:
        """
        Create base map configuration (for Leaflet).
        
        Returns Leaflet-compatible configuration.
        """
        if center is None:
            center = self.NL_CENTER
        
        return {
            "center": center,
            "zoom": zoom,
            "bounds": self.NL_BOUNDS,
            "layers": [
                {
                    "type": "tile",
                    "url": "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
                    "attribution": "OpenStreetMap"
                }
            ]
        }
    
    def add_choropleth_layer(
        self,
        geojson: Dict[str, Any],
        value_field: str,
        color_scale: str = "YlOrRd",
        legend_title: str = ""
    ) -> Dict[str, Any]:
        """
        Create choropleth layer configuration.
        """
        return {
            "type": "choropleth",
            "data": geojson,
            "valueField": value_field,
            "colorScale": color_scale,
            "legendTitle": legend_title
        }
    
    def add_point_layer(
        self,
        points: List[Dict[str, Any]],
        popup_field: Optional[str] = None,
        radius: int = 5
    ) -> Dict[str, Any]:
        """
        Create point layer configuration.
        """
        return {
            "type": "points",
            "data": points,
            "radius": radius,
            "popupField": popup_field
        }


class DashboardComponents:
    """Components for dashboard display."""
    
    @staticmethod
    def indicator_card(
        title: str,
        value: float,
        unit: str,
        trend: Optional[float] = None,
        target: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Create indicator card data.
        """
        card = {
            "type": "indicator",
            "title": title,
            "value": value,
            "unit": unit
        }
        
        if trend is not None:
            card["trend"] = {
                "direction": "up" if trend > 0 else "down",
                "value": abs(trend),
                "color": "#2ca02c" if trend > 0 else "#d62728"
            }
        
        if target is not None:
            card["progress"] = {
                "current": value,
                "target": target,
                "percent": min(100, value / target * 100)
            }
        
        return card
    
    @staticmethod
    def module_summary(
        module_name: str,
        key_indicators: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create module summary panel.
        """
        return {
            "type": "module_summary",
            "module": module_name,
            "indicators": key_indicators
        }
    
    @staticmethod
    def scenario_selector(
        scenarios: List[str],
        selected: str
    ) -> Dict[str, Any]:
        """
        Create scenario selector component.
        """
        return {
            "type": "scenario_selector",
            "options": scenarios,
            "selected": selected
        }


class ResultsExporter:
    """Export simulation results."""
    
    @staticmethod
    def to_json(data: Dict[str, Any], filepath: str) -> None:
        """Export results to JSON."""
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2, default=str)
    
    @staticmethod
    def to_csv_timeseries(
        data: Dict[str, Dict[int, float]],
        filepath: str
    ) -> None:
        """Export time series to CSV."""
        import csv
        
        # Get all years
        all_years = set()
        for ts in data.values():
            all_years.update(ts.keys())
        years = sorted(all_years)
        
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            
            # Header
            writer.writerow(['year'] + list(data.keys()))
            
            # Data rows
            for year in years:
                row = [year] + [data[var].get(year, '') for var in data.keys()]
                writer.writerow(row)
    
    @staticmethod
    def generate_report_data(
        simulation_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate structured report data.
        """
        return {
            "metadata": {
                "generated": str(simulation_results.get("end_time", "")),
                "scenario": simulation_results.get("scenario", ""),
                "time_range": simulation_results.get("time_range", {})
            },
            "summary": {
                "key_findings": [],
                "warnings": [],
                "recommendations": []
            },
            "module_results": simulation_results.get("outputs", {}),
            "charts": []
        }
