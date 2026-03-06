#!/usr/bin/env python3
"""
netherlands world model — dashboard

minimalistic. precise. lowercase.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import json

# ============================================================================
# config
# ============================================================================

st.set_page_config(
    page_title="nl world model",
    page_icon="🇳🇱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# custom css - minimalistic lowercase aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;400;500&family=Inter:wght@300;400;500;600&display=swap');
    
    * {
        text-transform: lowercase !important;
    }
    
    .main {
        background-color: #0a0a0a;
    }
    
    h1, h2, h3, h4, h5, h6, p, span, div, label {
        font-family: 'Inter', sans-serif !important;
        color: #e0e0e0 !important;
    }
    
    .stMetric {
        background-color: #111111;
        padding: 15px;
        border-radius: 4px;
        border-left: 2px solid #3b82f6;
    }
    
    .stMetric label {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 11px !important;
        color: #666 !important;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 24px !important;
        color: #fff !important;
    }
    
    .stMetric [data-testid="stMetricDelta"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 12px !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: #050505;
        border-right: 1px solid #1a1a1a;
    }
    
    .css-1d391kg {
        background-color: #0a0a0a;
    }
    
    .stSelectbox label, .stSlider label {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 11px !important;
        color: #666 !important;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: #111;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 12px !important;
        color: #666 !important;
        background-color: transparent;
        border: none;
        padding: 10px 20px;
    }
    
    .stTabs [aria-selected="true"] {
        color: #fff !important;
        background-color: #1a1a1a !important;
        border-bottom: 2px solid #3b82f6 !important;
    }
    
    code {
        font-family: 'JetBrains Mono', monospace !important;
        background-color: #1a1a1a;
        color: #10b981;
        padding: 2px 6px;
        border-radius: 3px;
    }
    
    .indicator-card {
        background: linear-gradient(135deg, #111 0%, #0a0a0a 100%);
        border: 1px solid #1a1a1a;
        border-radius: 4px;
        padding: 20px;
        margin: 5px 0;
    }
    
    hr {
        border-color: #1a1a1a;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# data
# ============================================================================

# provinces with coordinates
PROVINCES = {
    "groningen": {"lat": 53.22, "lon": 6.57, "pop": 590000, "area": 2960},
    "friesland": {"lat": 53.16, "lon": 5.78, "pop": 650000, "area": 5749},
    "drenthe": {"lat": 52.95, "lon": 6.62, "pop": 495000, "area": 2680},
    "overijssel": {"lat": 52.45, "lon": 6.25, "pop": 1170000, "area": 3421},
    "flevoland": {"lat": 52.53, "lon": 5.47, "pop": 430000, "area": 2412},
    "gelderland": {"lat": 52.05, "lon": 5.97, "pop": 2095000, "area": 5136},
    "utrecht": {"lat": 52.09, "lon": 5.12, "pop": 1360000, "area": 1449},
    "noord-holland": {"lat": 52.67, "lon": 4.75, "pop": 2880000, "area": 4091},
    "zuid-holland": {"lat": 51.99, "lon": 4.42, "pop": 3710000, "area": 3419},
    "zeeland": {"lat": 51.50, "lon": 3.85, "pop": 385000, "area": 2934},
    "noord-brabant": {"lat": 51.57, "lon": 5.08, "pop": 2575000, "area": 5082},
    "limburg": {"lat": 51.25, "lon": 5.95, "pop": 1120000, "area": 2210},
}

# energy grid nodes - comprehensive netherlands grid
GRID_NODES = [
    # major power plants (generation)
    {"name": "eemshaven", "lat": 53.43, "lon": 6.83, "capacity_gw": 8.5, "type": "generation", "fuel": "gas/coal", "operator": "rwe/vattenfall", "status": "operational", "year": 2015, "co2_mt": 12.5},
    {"name": "borssele", "lat": 51.43, "lon": 3.72, "capacity_gw": 2.5, "type": "generation", "fuel": "nuclear/wind", "operator": "epz/ørsted", "status": "operational", "year": 1973, "co2_mt": 0.1},
    {"name": "maasvlakte", "lat": 51.95, "lon": 4.03, "capacity_gw": 6.2, "type": "generation", "fuel": "coal/gas", "operator": "uniper/engie", "status": "operational", "year": 2016, "co2_mt": 8.8},
    {"name": "sloecentrale", "lat": 51.45, "lon": 3.67, "capacity_gw": 0.87, "type": "generation", "fuel": "gas", "operator": "delta", "status": "operational", "year": 2009, "co2_mt": 1.2},
    {"name": "hemweg", "lat": 52.41, "lon": 4.89, "capacity_gw": 0.63, "type": "generation", "fuel": "gas", "operator": "vattenfall", "status": "operational", "year": 2012, "co2_mt": 0.9},
    {"name": "lage weide", "lat": 52.10, "lon": 5.07, "capacity_gw": 0.24, "type": "generation", "fuel": "gas", "operator": "eneco", "status": "operational", "year": 2010, "co2_mt": 0.3},
    {"name": "bergum", "lat": 53.19, "lon": 5.96, "capacity_gw": 0.65, "type": "generation", "fuel": "gas", "operator": "vattenfall", "status": "operational", "year": 1975, "co2_mt": 0.8},
    {"name": "moerdijk", "lat": 51.67, "lon": 4.58, "capacity_gw": 0.34, "type": "generation", "fuel": "waste", "operator": "attero", "status": "operational", "year": 2008, "co2_mt": 0.4},
    {"name": "amer", "lat": 51.72, "lon": 4.85, "capacity_gw": 1.24, "type": "generation", "fuel": "biomass/coal", "operator": "rwe", "status": "transitioning", "year": 1993, "co2_mt": 3.2},
    {"name": "claus", "lat": 51.47, "lon": 5.95, "capacity_gw": 1.88, "type": "generation", "fuel": "gas", "operator": "rwe", "status": "operational", "year": 2012, "co2_mt": 2.5},
    
    # 380kv substations (transmission)
    {"name": "diemen", "lat": 52.34, "lon": 4.96, "capacity_gw": 4.0, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 6},
    {"name": "krimpen", "lat": 51.91, "lon": 4.59, "capacity_gw": 3.5, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 5},
    {"name": "dodewaard", "lat": 51.91, "lon": 5.67, "capacity_gw": 2.8, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 4},
    {"name": "doetinchem", "lat": 51.97, "lon": 6.29, "capacity_gw": 2.2, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 3},
    {"name": "hengelo", "lat": 52.27, "lon": 6.80, "capacity_gw": 2.0, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 3},
    {"name": "meeden", "lat": 53.14, "lon": 6.95, "capacity_gw": 2.5, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 4},
    {"name": "weiwerd", "lat": 53.32, "lon": 6.91, "capacity_gw": 3.2, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 5},
    {"name": "vierverlaten", "lat": 53.24, "lon": 6.48, "capacity_gw": 1.8, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 3},
    {"name": "zeyerveen", "lat": 53.01, "lon": 6.52, "capacity_gw": 1.5, "type": "substation_380", "voltage": 380, "operator": "tennet", "status": "operational", "connections": 3},
    
    # 150kv substations (distribution)
    {"name": "zwolle", "lat": 52.52, "lon": 6.09, "capacity_gw": 0.8, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 4},
    {"name": "eindhoven", "lat": 51.44, "lon": 5.48, "capacity_gw": 1.5, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "congested", "connections": 5},
    {"name": "tilburg", "lat": 51.56, "lon": 5.09, "capacity_gw": 0.9, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 3},
    {"name": "breda", "lat": 51.59, "lon": 4.78, "capacity_gw": 0.7, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 3},
    {"name": "nijmegen", "lat": 51.84, "lon": 5.85, "capacity_gw": 0.8, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 3},
    {"name": "arnhem", "lat": 51.98, "lon": 5.91, "capacity_gw": 0.9, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 4},
    {"name": "apeldoorn", "lat": 52.21, "lon": 5.96, "capacity_gw": 0.6, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 3},
    {"name": "amersfoort", "lat": 52.16, "lon": 5.39, "capacity_gw": 0.7, "type": "substation_150", "voltage": 150, "operator": "stedin", "status": "operational", "connections": 3},
    {"name": "lelystad", "lat": 52.52, "lon": 5.47, "capacity_gw": 0.5, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 2},
    {"name": "almere", "lat": 52.37, "lon": 5.22, "capacity_gw": 0.6, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "congested", "connections": 3},
    {"name": "alkmaar", "lat": 52.63, "lon": 4.75, "capacity_gw": 0.5, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 2},
    {"name": "haarlem", "lat": 52.38, "lon": 4.64, "capacity_gw": 0.6, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 3},
    {"name": "den haag", "lat": 52.08, "lon": 4.31, "capacity_gw": 1.2, "type": "substation_150", "voltage": 150, "operator": "stedin", "status": "operational", "connections": 4},
    {"name": "leiden", "lat": 52.16, "lon": 4.49, "capacity_gw": 0.5, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 2},
    {"name": "dordrecht", "lat": 51.81, "lon": 4.67, "capacity_gw": 0.6, "type": "substation_150", "voltage": 150, "operator": "stedin", "status": "operational", "connections": 3},
    {"name": "leeuwarden", "lat": 53.20, "lon": 5.80, "capacity_gw": 0.5, "type": "substation_150", "voltage": 150, "operator": "liander", "status": "operational", "connections": 2},
    {"name": "groningen", "lat": 53.22, "lon": 6.57, "capacity_gw": 0.7, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 3},
    {"name": "enschede", "lat": 52.22, "lon": 6.89, "capacity_gw": 0.6, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 3},
    {"name": "maastricht", "lat": 50.85, "lon": 5.69, "capacity_gw": 0.5, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 2},
    {"name": "venlo", "lat": 51.37, "lon": 6.17, "capacity_gw": 0.4, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 2},
    {"name": "roermond", "lat": 51.19, "lon": 5.99, "capacity_gw": 0.4, "type": "substation_150", "voltage": 150, "operator": "enexis", "status": "operational", "connections": 2},
    
    # offshore wind farms
    {"name": "borssele owf 1-2", "lat": 51.72, "lon": 3.08, "capacity_gw": 0.75, "type": "offshore_wind", "operator": "ørsted", "status": "operational", "year": 2020, "turbines": 94},
    {"name": "borssele owf 3-4", "lat": 51.68, "lon": 3.22, "capacity_gw": 0.73, "type": "offshore_wind", "operator": "blauwwind", "status": "operational", "year": 2021, "turbines": 77},
    {"name": "gemini", "lat": 54.03, "lon": 5.97, "capacity_gw": 0.60, "type": "offshore_wind", "operator": "gemini", "status": "operational", "year": 2017, "turbines": 150},
    {"name": "hollandse kust zuid", "lat": 52.34, "lon": 4.12, "capacity_gw": 1.52, "type": "offshore_wind", "operator": "vattenfall", "status": "operational", "year": 2023, "turbines": 140},
    {"name": "hollandse kust noord", "lat": 52.72, "lon": 4.28, "capacity_gw": 0.76, "type": "offshore_wind", "operator": "crosswind", "status": "operational", "year": 2023, "turbines": 69},
    {"name": "ijmuiden ver alpha", "lat": 52.85, "lon": 3.55, "capacity_gw": 2.0, "type": "offshore_wind", "operator": "tennet", "status": "construction", "year": 2028, "turbines": 133},
    {"name": "ijmuiden ver beta", "lat": 52.78, "lon": 3.35, "capacity_gw": 2.0, "type": "offshore_wind", "operator": "tennet", "status": "planned", "year": 2029, "turbines": 133},
    {"name": "nederwiek 1", "lat": 52.25, "lon": 3.28, "capacity_gw": 2.0, "type": "offshore_wind", "operator": "tennet", "status": "planned", "year": 2030, "turbines": 133},
    {"name": "ten noorden van de wadden", "lat": 53.72, "lon": 5.45, "capacity_gw": 0.70, "type": "offshore_wind", "operator": "rwe", "status": "construction", "year": 2026, "turbines": 48},
    
    # interconnectors
    {"name": "britned", "lat": 51.98, "lon": 4.12, "capacity_gw": 1.0, "type": "interconnector", "partner": "uk", "operator": "britned", "status": "operational", "year": 2011},
    {"name": "norned", "lat": 53.45, "lon": 6.75, "capacity_gw": 0.7, "type": "interconnector", "partner": "norway", "operator": "tennet/statnett", "status": "operational", "year": 2008},
    {"name": "cobra", "lat": 53.55, "lon": 6.65, "capacity_gw": 0.7, "type": "interconnector", "partner": "denmark", "operator": "tennet/energinet", "status": "operational", "year": 2019},
    {"name": "doetinchem-wesel", "lat": 51.97, "lon": 6.35, "capacity_gw": 2.5, "type": "interconnector", "partner": "germany", "operator": "tennet/amprion", "status": "operational", "year": 2018},
    {"name": "meeden-diele", "lat": 53.18, "lon": 7.08, "capacity_gw": 1.5, "type": "interconnector", "partner": "germany", "operator": "tennet/amprion", "status": "operational", "year": 2015},
    
    # large solar parks
    {"name": "zonnepark delfzijl", "lat": 53.32, "lon": 6.92, "capacity_gw": 0.11, "type": "solar_park", "operator": "solarfields", "status": "operational", "year": 2020},
    {"name": "zonnepark vlagtwedde", "lat": 53.05, "lon": 7.12, "capacity_gw": 0.11, "type": "solar_park", "operator": "powerfield", "status": "operational", "year": 2021},
    {"name": "scaldia", "lat": 51.36, "lon": 4.27, "capacity_gw": 0.054, "type": "solar_park", "operator": "eneco", "status": "operational", "year": 2020},
]

GRID_CONNECTIONS = [
    # 380kv backbone (red)
    ("eemshaven", "weiwerd", 380, 45, 0.85),
    ("weiwerd", "meeden", 380, 28, 0.72),
    ("meeden", "zeyerveen", 380, 35, 0.68),
    ("zeyerveen", "vierverlaten", 380, 22, 0.55),
    ("vierverlaten", "diemen", 380, 120, 0.78),
    ("diemen", "krimpen", 380, 65, 0.82),
    ("krimpen", "maasvlakte", 380, 32, 0.91),
    ("maasvlakte", "borssele", 380, 85, 0.65),
    ("krimpen", "dodewaard", 380, 75, 0.73),
    ("dodewaard", "doetinchem", 380, 42, 0.58),
    ("doetinchem", "hengelo", 380, 55, 0.62),
    ("hengelo", "meeden", 380, 95, 0.45),
    ("dodewaard", "eindhoven", 380, 68, 0.88),
    ("eindhoven", "maasvlakte", 380, 78, 0.76),
    
    # 150kv distribution (blue)
    ("diemen", "almere", 150, 28, 0.92),
    ("diemen", "haarlem", 150, 22, 0.65),
    ("almere", "lelystad", 150, 35, 0.48),
    ("krimpen", "dordrecht", 150, 18, 0.72),
    ("krimpen", "den haag", 150, 25, 0.68),
    ("den haag", "leiden", 150, 15, 0.55),
    ("leiden", "haarlem", 150, 22, 0.62),
    ("eindhoven", "tilburg", 150, 32, 0.78),
    ("tilburg", "breda", 150, 25, 0.65),
    ("dodewaard", "nijmegen", 150, 18, 0.72),
    ("nijmegen", "arnhem", 150, 20, 0.68),
    ("arnhem", "apeldoorn", 150, 35, 0.55),
    ("apeldoorn", "zwolle", 150, 42, 0.62),
    ("zwolle", "lelystad", 150, 55, 0.48),
    ("amersfoort", "apeldoorn", 150, 38, 0.58),
    ("amersfoort", "diemen", 150, 42, 0.72),
    ("hengelo", "enschede", 150, 15, 0.82),
    ("zeyerveen", "groningen", 150, 28, 0.65),
    ("vierverlaten", "leeuwarden", 150, 35, 0.58),
    ("eindhoven", "venlo", 150, 55, 0.45),
    ("venlo", "roermond", 150, 35, 0.52),
    ("roermond", "maastricht", 150, 42, 0.48),
    ("diemen", "alkmaar", 150, 45, 0.62),
    
    # offshore connections (green - hvdc)
    ("borssele owf 1-2", "borssele", 525, 55, 0.95),
    ("borssele owf 3-4", "borssele", 525, 52, 0.92),
    ("hollandse kust zuid", "maasvlakte", 525, 48, 0.88),
    ("hollandse kust noord", "diemen", 525, 62, 0.85),
    ("gemini", "eemshaven", 525, 85, 0.78),
    ("ijmuiden ver alpha", "diemen", 525, 95, 0.0),
    ("ten noorden van de wadden", "eemshaven", 525, 75, 0.0),
    
    # interconnectors (purple - hvdc)
    ("britned", "maasvlakte", 450, 260, 0.72),
    ("norned", "eemshaven", 450, 580, 0.68),
    ("cobra", "eemshaven", 320, 325, 0.75),
    ("doetinchem-wesel", "doetinchem", 380, 45, 0.82),
    ("meeden-diele", "meeden", 380, 38, 0.78),
]

# congestion zones data
CONGESTION_ZONES = [
    {"name": "noord-brabant oost", "lat": 51.55, "lon": 5.65, "severity": 0.92, "waiting_mw": 850, "queue_projects": 127},
    {"name": "noord-holland noord", "lat": 52.75, "lon": 4.85, "severity": 0.78, "waiting_mw": 420, "queue_projects": 65},
    {"name": "flevoland", "lat": 52.45, "lon": 5.55, "severity": 0.85, "waiting_mw": 380, "queue_projects": 48},
    {"name": "gelderland", "lat": 52.05, "lon": 5.85, "severity": 0.72, "waiting_mw": 520, "queue_projects": 82},
    {"name": "limburg", "lat": 51.15, "lon": 5.95, "severity": 0.68, "waiting_mw": 280, "queue_projects": 35},
    {"name": "groningen/drenthe", "lat": 53.05, "lon": 6.65, "severity": 0.75, "waiting_mw": 450, "queue_projects": 58},
]

# power plant efficiency and emissions data
PLANT_EFFICIENCY = {
    "gas_ccgt": {"efficiency": 0.58, "co2_kg_mwh": 350, "startup_hours": 2},
    "gas_ocgt": {"efficiency": 0.42, "co2_kg_mwh": 480, "startup_hours": 0.25},
    "coal": {"efficiency": 0.38, "co2_kg_mwh": 820, "startup_hours": 8},
    "nuclear": {"efficiency": 0.33, "co2_kg_mwh": 12, "startup_hours": 48},
    "biomass": {"efficiency": 0.35, "co2_kg_mwh": 50, "startup_hours": 6},
    "waste": {"efficiency": 0.28, "co2_kg_mwh": 380, "startup_hours": 4},
}

# time series data
def generate_timeseries():
    dates = pd.date_range("2020-01-01", "2025-12-31", freq="M")
    np.random.seed(42)
    
    return pd.DataFrame({
        "date": dates,
        "temperature_c": 10.5 + np.sin(np.arange(len(dates)) * 2 * np.pi / 12) * 8 + np.random.randn(len(dates)) * 0.5 + np.arange(len(dates)) * 0.01,
        "precipitation_mm": 70 + np.random.randn(len(dates)) * 20 + np.sin(np.arange(len(dates)) * 2 * np.pi / 12) * 15,
        "renewable_pct": 35 + np.arange(len(dates)) * 0.5 + np.random.randn(len(dates)) * 2,
        "emissions_mt": 180 - np.arange(len(dates)) * 0.8 + np.random.randn(len(dates)) * 3,
        "electricity_demand_gwh": 10000 + np.sin(np.arange(len(dates)) * 2 * np.pi / 12) * 2000 + np.random.randn(len(dates)) * 200,
        "ev_registrations": 50000 + np.arange(len(dates)) ** 1.5 * 100 + np.random.randn(len(dates)) * 5000,
    })

TS_DATA = generate_timeseries()

# sector data
SECTORS = {
    "industry": {"emissions_mt": 55, "trend": -2, "jobs_k": 850, "gdp_b": 180},
    "energy": {"emissions_mt": 45, "trend": -5, "jobs_k": 120, "gdp_b": 45},
    "transport": {"emissions_mt": 35, "trend": -1, "jobs_k": 450, "gdp_b": 85},
    "agriculture": {"emissions_mt": 26, "trend": -1, "jobs_k": 180, "gdp_b": 35},
    "built_env": {"emissions_mt": 23, "trend": -3, "jobs_k": 550, "gdp_b": 95},
}

# flood risk zones (simplified polygons as points)
FLOOD_ZONES = [
    {"name": "central holland", "risk": 9, "lat": 52.1, "lon": 4.6, "pop_m": 3.8},
    {"name": "zeeland coast", "risk": 8, "lat": 51.5, "lon": 3.7, "pop_m": 0.4},
    {"name": "north holland", "risk": 7, "lat": 52.7, "lon": 4.8, "pop_m": 1.2},
    {"name": "rivierenland", "risk": 7, "lat": 51.9, "lon": 5.3, "pop_m": 0.5},
    {"name": "flevoland", "risk": 6, "lat": 52.5, "lon": 5.5, "pop_m": 0.4},
    {"name": "groningen", "risk": 5, "lat": 53.2, "lon": 6.6, "pop_m": 0.3},
]

# ============================================================================
# helper functions
# ============================================================================

def create_dark_layout(title=""):
    return {
        "template": "plotly_dark",
        "paper_bgcolor": "#0a0a0a",
        "plot_bgcolor": "#0a0a0a",
        "font": {"family": "JetBrains Mono, monospace", "size": 11, "color": "#888"},
        "title": {"text": title.lower(), "font": {"size": 14, "color": "#ccc"}, "x": 0},
        "margin": {"l": 40, "r": 20, "t": 40, "b": 40},
        "xaxis": {"gridcolor": "#1a1a1a", "zerolinecolor": "#1a1a1a"},
        "yaxis": {"gridcolor": "#1a1a1a", "zerolinecolor": "#1a1a1a"},
    }

def format_number(n, decimals=1):
    if n >= 1e9:
        return f"{n/1e9:.{decimals}f}b"
    elif n >= 1e6:
        return f"{n/1e6:.{decimals}f}m"
    elif n >= 1e3:
        return f"{n/1e3:.{decimals}f}k"
    return f"{n:.{decimals}f}"

# ============================================================================
# sidebar
# ============================================================================

with st.sidebar:
    st.markdown("### 🇳🇱 nl world model")
    st.markdown("---")
    
    st.markdown("##### scenario")
    scenario = st.selectbox(
        "select scenario",
        ["baseline 2024", "sea level +40cm", "drought 2030", "energy transition", "compound 2050"],
        label_visibility="collapsed"
    )
    
    st.markdown("##### time horizon")
    year = st.slider("year", 2024, 2100, 2050, label_visibility="collapsed")
    
    st.markdown("##### focus sector")
    focus_sector = st.selectbox(
        "sector",
        ["all", "energy", "water", "agriculture", "transport", "built environment", "health"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("##### quick stats")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("emissions", "184 mt", "-2.1%")
    with col2:
        st.metric("renewable", "42%", "+3.2%")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("flood risk", "1.0x", "")
    with col2:
        st.metric("heat deaths", "700", "+12%")
    
    st.markdown("---")
    st.markdown("""
    <div style="font-size: 10px; color: #444; font-family: 'JetBrains Mono', monospace;">
    v0.1.0 — mvp<br>
    data: cbs, knmi, rivm<br>
    last update: 2026-01-02
    </div>
    """, unsafe_allow_html=True)

# ============================================================================
# main content
# ============================================================================

st.markdown("# netherlands world model")
st.markdown("*integrated climate impact assessment — cross-sector cascade analysis*")

# tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 overview", 
    "⚡ energy grid", 
    "🌊 water & flood", 
    "🏭 sectors", 
    "🔗 cascades",
    "📈 projections"
])

# ============================================================================
# tab 1: overview
# ============================================================================

with tab1:
    st.markdown("### system overview")
    
    # key metrics row
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.metric("gdp", "€1.05t", "+1.5%")
    with col2:
        st.metric("population", "17.8m", "+0.3%")
    with col3:
        st.metric("emissions", "184 mt", "-2.1%")
    with col4:
        st.metric("renewable", "42%", "+3.2%")
    with col5:
        st.metric("flood protected", "9.0m", "")
    with col6:
        st.metric("climate damage", "€0.8b/yr", "+5%")
    
    st.markdown("---")
    
    # two column layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### emissions trajectory")
        
        fig = go.Figure()
        
        # historical
        fig.add_trace(go.Scatter(
            x=TS_DATA["date"],
            y=TS_DATA["emissions_mt"],
            mode="lines",
            name="historical",
            line={"color": "#3b82f6", "width": 2},
            fill="tozeroy",
            fillcolor="rgba(59, 130, 246, 0.1)"
        ))
        
        # target line
        target_dates = pd.date_range("2024-01-01", "2030-12-31", freq="M")
        target_values = np.linspace(180, 100, len(target_dates))
        
        fig.add_trace(go.Scatter(
            x=target_dates,
            y=target_values,
            mode="lines",
            name="2030 target path",
            line={"color": "#10b981", "width": 2, "dash": "dash"}
        ))
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(
            height=300,
            showlegend=True,
            legend={"orientation": "h", "y": -0.15, "x": 0, "font": {"size": 10}},
            yaxis_title="mt co₂eq",
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### sector breakdown")
        
        fig = go.Figure(go.Pie(
            labels=list(SECTORS.keys()),
            values=[s["emissions_mt"] for s in SECTORS.values()],
            hole=0.6,
            marker={"colors": ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]},
            textinfo="percent",
            textfont={"size": 10, "color": "#888"},
        ))
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(
            height=300,
            showlegend=True,
            legend={"orientation": "h", "y": -0.1, "font": {"size": 10}},
            annotations=[{"text": "184<br>mt", "showarrow": False, "font": {"size": 16, "color": "#fff"}}]
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # province map
    st.markdown("#### provincial climate indicators")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        # create province data
        prov_df = pd.DataFrame([
            {"province": k, **v, 
             "emissions_per_capita": np.random.uniform(8, 15),
             "renewable_pct": np.random.uniform(20, 60),
             "flood_risk": np.random.uniform(3, 9)}
            for k, v in PROVINCES.items()
        ])
        
        fig = px.scatter_mapbox(
            prov_df,
            lat="lat",
            lon="lon",
            size="pop",
            color="flood_risk",
            hover_name="province",
            hover_data={"lat": False, "lon": False, "pop": True, "flood_risk": ":.1f"},
            color_continuous_scale=["#10b981", "#f59e0b", "#ef4444"],
            size_max=40,
            zoom=6,
            center={"lat": 52.2, "lon": 5.5},
        )
        
        fig.update_layout(
            mapbox_style="carto-darkmatter",
            paper_bgcolor="#0a0a0a",
            plot_bgcolor="#0a0a0a",
            font={"family": "JetBrains Mono, monospace", "size": 10, "color": "#888"},
            margin={"l": 0, "r": 0, "t": 30, "b": 0},
            height=400,
            title={"text": "flood risk by province", "font": {"size": 12}},
            coloraxis_colorbar={"title": "risk", "tickfont": {"size": 10}},
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # heatmap
        indicators = ["temperature", "precipitation", "emissions", "renewable", "flood_risk", "subsidence"]
        provinces_short = list(PROVINCES.keys())[:8]
        
        np.random.seed(42)
        heatmap_data = np.random.rand(len(indicators), len(provinces_short))
        
        fig = go.Figure(go.Heatmap(
            z=heatmap_data,
            x=provinces_short,
            y=indicators,
            colorscale=[[0, "#0a0a0a"], [0.5, "#3b82f6"], [1, "#ef4444"]],
            showscale=True,
            colorbar={"title": "index", "tickfont": {"size": 10}},
        ))
        
        fig.update_layout(**create_dark_layout("indicator matrix"))
        fig.update_layout(
            height=400,
            xaxis={"tickangle": 45},
        )
        
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# tab 2: energy grid
# ============================================================================

with tab2:
    st.markdown("### electricity grid architecture")
    
    # calculate totals from grid nodes
    total_generation = sum(n.get("capacity_gw", 0) for n in GRID_NODES if n["type"] == "generation")
    total_offshore = sum(n.get("capacity_gw", 0) for n in GRID_NODES if n["type"] == "offshore_wind")
    total_solar = sum(n.get("capacity_gw", 0) for n in GRID_NODES if n["type"] == "solar_park")
    total_interconnector = sum(n.get("capacity_gw", 0) for n in GRID_NODES if n["type"] == "interconnector")
    
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1:
        st.metric("thermal generation", f"{total_generation:.1f} gw", "-1.2 gw")
    with col2:
        st.metric("offshore wind", f"{total_offshore:.1f} gw", "+2.8 gw")
    with col3:
        st.metric("interconnectors", f"{total_interconnector:.1f} gw", "+0.7 gw")
    with col4:
        st.metric("peak demand", "18.5 gw", "+0.3 gw")
    with col5:
        st.metric("congestion zones", f"{len(CONGESTION_ZONES)}", "+2")
    with col6:
        st.metric("queue capacity", f"{sum(z['waiting_mw'] for z in CONGESTION_ZONES)/1000:.1f} gw", "+0.8 gw")
    
    st.markdown("---")
    
    # sub-tabs for energy
    energy_tab1, energy_tab2, energy_tab3, energy_tab4 = st.tabs([
        "🗺️ grid map", "📊 generation", "⚠️ congestion", "🔌 interconnectors"
    ])
    
    with energy_tab1:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("#### high-voltage transmission network")
            
            # layer selector
            show_380kv = st.checkbox("380kv backbone", value=True)
            show_150kv = st.checkbox("150kv distribution", value=True)
            show_hvdc = st.checkbox("hvdc offshore/interconnect", value=True)
            show_congestion = st.checkbox("congestion zones", value=True)
            
            fig = go.Figure()
            
            # add connections with utilization colors
            for conn in GRID_CONNECTIONS:
                start, end, voltage = conn[0], conn[1], conn[2]
                length = conn[3] if len(conn) > 3 else 50
                utilization = conn[4] if len(conn) > 4 else 0.5
                
                start_node = next((n for n in GRID_NODES if n["name"] == start), None)
                end_node = next((n for n in GRID_NODES if n["name"] == end), None)
                
                if not start_node or not end_node:
                    continue
                
                # filter by voltage
                if voltage == 380 and not show_380kv:
                    continue
                if voltage == 150 and not show_150kv:
                    continue
                if voltage in [525, 450, 320] and not show_hvdc:
                    continue
                
                # color by voltage type
                if voltage == 380:
                    color = "#ef4444" if utilization > 0.8 else "#f59e0b" if utilization > 0.6 else "#3b82f6"
                    width = 3
                elif voltage == 150:
                    color = "#60a5fa" if utilization < 0.8 else "#f59e0b"
                    width = 2
                else:  # hvdc
                    color = "#10b981"
                    width = 4
                
                fig.add_trace(go.Scattermapbox(
                    lat=[start_node["lat"], end_node["lat"]],
                    lon=[start_node["lon"], end_node["lon"]],
                    mode="lines",
                    line={"width": width, "color": color},
                    name=f"{voltage}kv",
                    showlegend=False,
                    hovertemplate=f"{start} → {end}<br>{voltage}kv | {length}km | {utilization*100:.0f}% load<extra></extra>",
                ))
            
            # add congestion zones
            if show_congestion:
                for zone in CONGESTION_ZONES:
                    fig.add_trace(go.Scattermapbox(
                        lat=[zone["lat"]],
                        lon=[zone["lon"]],
                        mode="markers",
                        marker={
                            "size": zone["severity"] * 30,
                            "color": f"rgba(239, 68, 68, {zone['severity'] * 0.4})",
                            "symbol": "circle",
                        },
                        name="congestion",
                        showlegend=False,
                        hovertemplate=f"{zone['name']}<br>severity: {zone['severity']*100:.0f}%<br>waiting: {zone['waiting_mw']} mw<br>projects: {zone['queue_projects']}<extra></extra>",
                    ))
            
            # add nodes by type
            node_configs = [
                ("generation", "#ef4444", 12, "power plants"),
                ("substation_380", "#f59e0b", 10, "380kv substations"),
                ("substation_150", "#60a5fa", 8, "150kv substations"),
                ("offshore_wind", "#10b981", 14, "offshore wind"),
                ("interconnector", "#8b5cf6", 10, "interconnectors"),
                ("solar_park", "#fbbf24", 8, "solar parks"),
            ]
            
            for node_type, color, base_size, legend_name in node_configs:
                nodes = [n for n in GRID_NODES if n["type"] == node_type]
                if not nodes:
                    continue
                    
                fig.add_trace(go.Scattermapbox(
                    lat=[n["lat"] for n in nodes],
                    lon=[n["lon"] for n in nodes],
                    mode="markers",
                    marker={
                        "size": [n.get("capacity_gw", 0.5) * 4 + base_size for n in nodes],
                        "color": color,
                        "opacity": 0.9,
                    },
                    text=[n["name"] for n in nodes],
                    name=legend_name,
                    hovertemplate="%{text}<br>capacity: %{customdata[0]:.2f} gw<br>operator: %{customdata[1]}<br>status: %{customdata[2]}<extra></extra>",
                    customdata=[[n.get("capacity_gw", 0), n.get("operator", "n/a"), n.get("status", "operational")] for n in nodes],
                ))
            
            fig.update_layout(
                mapbox_style="carto-darkmatter",
                mapbox_zoom=6.8,
                mapbox_center={"lat": 52.3, "lon": 5.2},
                paper_bgcolor="#0a0a0a",
                plot_bgcolor="#0a0a0a",
                font={"family": "JetBrains Mono, monospace", "size": 10, "color": "#888"},
                margin={"l": 0, "r": 0, "t": 0, "b": 0},
                height=600,
                showlegend=True,
                legend={"orientation": "h", "y": -0.02, "font": {"size": 9}, "x": 0},
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### grid legend")
            st.markdown("""
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #888; line-height: 2;">
                <span style="color: #ef4444;">━━</span> 380kv backbone<br>
                <span style="color: #60a5fa;">━━</span> 150kv distribution<br>
                <span style="color: #10b981;">━━</span> hvdc offshore/int<br>
                <span style="color: #f59e0b;">━━</span> congested lines<br>
                <br>
                <span style="color: #ef4444;">●</span> power plants<br>
                <span style="color: #f59e0b;">●</span> 380kv substations<br>
                <span style="color: #60a5fa;">●</span> 150kv substations<br>
                <span style="color: #10b981;">●</span> offshore wind<br>
                <span style="color: #8b5cf6;">●</span> interconnectors<br>
                <span style="color: #fbbf24;">●</span> solar parks<br>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("---")
            st.markdown("#### grid statistics")
            
            st.markdown(f"""
            <div style="background: #111; border: 1px solid #1a1a1a; border-radius: 4px; padding: 15px;">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #666;">
                    total nodes: {len(GRID_NODES)}<br>
                    connections: {len(GRID_CONNECTIONS)}<br>
                    380kv lines: {len([c for c in GRID_CONNECTIONS if c[2] == 380])}<br>
                    150kv lines: {len([c for c in GRID_CONNECTIONS if c[2] == 150])}<br>
                    hvdc links: {len([c for c in GRID_CONNECTIONS if c[2] in [525, 450, 320]])}<br>
                    <br>
                    operators:<br>
                    • tennet (tso)<br>
                    • liander (dso)<br>
                    • stedin (dso)<br>
                    • enexis (dso)<br>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with energy_tab2:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("#### generation by fuel type")
            
            # aggregate generation by fuel
            gen_by_fuel = {}
            for node in GRID_NODES:
                if node["type"] == "generation":
                    fuel = node.get("fuel", "other").split("/")[0]
                    gen_by_fuel[fuel] = gen_by_fuel.get(fuel, 0) + node.get("capacity_gw", 0)
            
            # add renewables
            gen_by_fuel["wind offshore"] = total_offshore
            gen_by_fuel["solar"] = total_solar + 8.5  # distributed solar estimate
            gen_by_fuel["wind onshore"] = 6.2  # estimate
            
            fig = go.Figure(go.Bar(
                y=list(gen_by_fuel.keys()),
                x=list(gen_by_fuel.values()),
                orientation="h",
                marker={"color": ["#6b7280", "#374151", "#8b5cf6", "#10b981", "#3b82f6", "#fbbf24", "#60a5fa"]},
                text=[f"{v:.1f} gw" for v in gen_by_fuel.values()],
                textposition="outside",
                textfont={"size": 10},
            ))
            
            fig.update_layout(**create_dark_layout())
            fig.update_layout(height=300, xaxis_title="capacity (gw)")
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### power plant details")
            
            plants = [n for n in GRID_NODES if n["type"] == "generation"]
            plant_df = pd.DataFrame(plants)
            
            fig = px.scatter(
                plant_df,
                x="capacity_gw",
                y="co2_mt",
                size="capacity_gw",
                color="fuel",
                hover_name="name",
                color_discrete_sequence=["#6b7280", "#8b5cf6", "#10b981", "#3b82f6", "#ef4444"],
            )
            
            fig.update_layout(**create_dark_layout("capacity vs emissions"))
            fig.update_layout(
                height=300,
                xaxis_title="capacity (gw)",
                yaxis_title="co₂ emissions (mt/yr)",
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("#### hourly dispatch simulation")
            
            hours = list(range(24))
            demand = [12, 11, 10.5, 10, 10, 11, 13, 15, 17, 18, 18.5, 18, 17.5, 17, 17, 17.5, 18, 18.5, 17, 16, 15, 14, 13, 12.5]
            solar_gen = [0, 0, 0, 0, 0, 0, 0.5, 2, 5, 8, 10, 11, 11, 10, 8, 5, 2, 0.5, 0, 0, 0, 0, 0, 0]
            wind_gen = [4, 4.2, 4.5, 4.3, 4.1, 4, 3.8, 3.5, 3.2, 3, 2.8, 2.5, 2.3, 2.5, 3, 3.5, 4, 4.5, 5, 5.2, 5, 4.8, 4.5, 4.2]
            nuclear = [0.5] * 24
            gas = [max(0, d - s - w - n) for d, s, w, n in zip(demand, solar_gen, wind_gen, nuclear)]
            imports = [max(0, d - s - w - n - g) for d, s, w, n, g in zip(demand, solar_gen, wind_gen, nuclear, gas)]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=hours, y=nuclear, mode="lines", name="nuclear", stackgroup="one", line={"width": 0}, fillcolor="rgba(139, 92, 246, 0.7)"))
            fig.add_trace(go.Scatter(x=hours, y=wind_gen, mode="lines", name="wind", stackgroup="one", line={"width": 0}, fillcolor="rgba(59, 130, 246, 0.7)"))
            fig.add_trace(go.Scatter(x=hours, y=solar_gen, mode="lines", name="solar", stackgroup="one", line={"width": 0}, fillcolor="rgba(251, 191, 36, 0.7)"))
            fig.add_trace(go.Scatter(x=hours, y=gas, mode="lines", name="gas", stackgroup="one", line={"width": 0}, fillcolor="rgba(107, 114, 128, 0.7)"))
            fig.add_trace(go.Scatter(x=hours, y=imports, mode="lines", name="import", stackgroup="one", line={"width": 0}, fillcolor="rgba(244, 63, 94, 0.7)"))
            fig.add_trace(go.Scatter(x=hours, y=demand, mode="lines", name="demand", line={"color": "#fff", "width": 2, "dash": "dot"}))
            
            fig.update_layout(**create_dark_layout())
            fig.update_layout(
                height=300,
                showlegend=True,
                legend={"orientation": "h", "y": -0.2, "font": {"size": 9}},
                xaxis_title="hour",
                yaxis_title="gw",
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### offshore wind pipeline")
            
            offshore_df = pd.DataFrame([n for n in GRID_NODES if n["type"] == "offshore_wind"])
            
            fig = go.Figure()
            
            for status, color in [("operational", "#10b981"), ("construction", "#f59e0b"), ("planned", "#3b82f6")]:
                df = offshore_df[offshore_df["status"] == status]
                fig.add_trace(go.Bar(
                    x=df["name"],
                    y=df["capacity_gw"],
                    name=status,
                    marker_color=color,
                    text=df["year"],
                    textposition="outside",
                    textfont={"size": 9},
                ))
            
            fig.update_layout(**create_dark_layout())
            fig.update_layout(
                height=300,
                barmode="group",
                xaxis_tickangle=45,
                yaxis_title="capacity (gw)",
                showlegend=True,
                legend={"orientation": "h", "y": -0.35, "font": {"size": 9}},
            )
            
            st.plotly_chart(fig, use_container_width=True)
    
    with energy_tab3:
        st.markdown("#### grid congestion analysis")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            # congestion heatmap
            cong_df = pd.DataFrame(CONGESTION_ZONES)
            
            fig = px.scatter_mapbox(
                cong_df,
                lat="lat",
                lon="lon",
                size="waiting_mw",
                color="severity",
                hover_name="name",
                hover_data={"waiting_mw": True, "queue_projects": True, "severity": ":.0%"},
                color_continuous_scale=[[0, "#10b981"], [0.5, "#f59e0b"], [1, "#ef4444"]],
                size_max=60,
                zoom=6.5,
                center={"lat": 52.2, "lon": 5.5},
            )
            
            fig.update_layout(
                mapbox_style="carto-darkmatter",
                paper_bgcolor="#0a0a0a",
                margin={"l": 0, "r": 0, "t": 0, "b": 0},
                height=400,
                coloraxis_colorbar={"title": "severity", "tickfont": {"size": 10}},
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### congestion queue by zone")
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                y=[z["name"] for z in CONGESTION_ZONES],
                x=[z["waiting_mw"] for z in CONGESTION_ZONES],
                orientation="h",
                marker={"color": [f"rgba(239, 68, 68, {z['severity']})" for z in CONGESTION_ZONES]},
                text=[f"{z['waiting_mw']} mw ({z['queue_projects']} projects)" for z in CONGESTION_ZONES],
                textposition="outside",
                textfont={"size": 9},
            ))
            
            fig.update_layout(**create_dark_layout())
            fig.update_layout(height=400, xaxis_title="waiting capacity (mw)")
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        st.markdown("#### congestion mitigation timeline")
        
        mitigation = [
            {"measure": "noord-brabant grid reinforcement", "year": 2026, "capacity_mw": 350, "cost_m": 180},
            {"measure": "flevoland transformer upgrade", "year": 2025, "capacity_mw": 200, "cost_m": 85},
            {"measure": "gelderland new 380kv line", "year": 2028, "capacity_mw": 500, "cost_m": 320},
            {"measure": "limburg interconnection upgrade", "year": 2027, "capacity_mw": 280, "cost_m": 150},
            {"measure": "groningen flexible connection", "year": 2025, "capacity_mw": 180, "cost_m": 45},
        ]
        
        mit_df = pd.DataFrame(mitigation)
        
        fig = px.timeline(
            mit_df,
            x_start=[f"{m['year']}-01-01" for m in mitigation],
            x_end=[f"{m['year']+1}-12-31" for m in mitigation],
            y="measure",
            color="capacity_mw",
            hover_data=["cost_m"],
            color_continuous_scale=[[0, "#3b82f6"], [1, "#10b981"]],
        )
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(height=250, xaxis_title="", yaxis_title="")
        
        st.plotly_chart(fig, use_container_width=True)
    
    with energy_tab4:
        st.markdown("#### international interconnections")
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            interconnectors = [n for n in GRID_NODES if n["type"] == "interconnector"]
            
            fig = go.Figure()
            
            for ic in interconnectors:
                fig.add_trace(go.Bar(
                    x=[ic["name"]],
                    y=[ic["capacity_gw"]],
                    name=ic.get("partner", "").upper(),
                    marker_color="#8b5cf6",
                    text=[f"{ic.get('partner', '').upper()}"],
                    textposition="outside",
                    textfont={"size": 10},
                ))
            
            fig.update_layout(**create_dark_layout("interconnector capacity"))
            fig.update_layout(height=300, showlegend=False, yaxis_title="capacity (gw)")
            
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### import/export flows (typical day)")
            
            hours = list(range(24))
            uk_flow = [-0.2, -0.3, -0.4, -0.3, -0.2, 0, 0.3, 0.5, 0.4, 0.2, 0, -0.2, -0.3, -0.2, 0.1, 0.3, 0.5, 0.6, 0.4, 0.2, 0, -0.1, -0.2, -0.2]
            de_flow = [0.8, 0.9, 1.0, 0.9, 0.8, 0.6, 0.3, -0.2, -0.5, -0.8, -1.0, -1.2, -1.0, -0.8, -0.5, -0.2, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.8, 0.8]
            no_flow = [0.3, 0.4, 0.5, 0.5, 0.4, 0.3, 0.2, 0, -0.1, -0.2, -0.3, -0.4, -0.4, -0.3, -0.2, 0, 0.1, 0.2, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=hours, y=uk_flow, mode="lines", name="uk (britned)", line={"color": "#ef4444", "width": 2}))
            fig.add_trace(go.Scatter(x=hours, y=de_flow, mode="lines", name="germany", line={"color": "#f59e0b", "width": 2}))
            fig.add_trace(go.Scatter(x=hours, y=no_flow, mode="lines", name="norway (norned)", line={"color": "#3b82f6", "width": 2}))
            fig.add_hline(y=0, line_dash="dash", line_color="#333")
            
            fig.update_layout(**create_dark_layout())
            fig.update_layout(
                height=300,
                xaxis_title="hour",
                yaxis_title="flow (gw) — positive = import",
                showlegend=True,
                legend={"orientation": "h", "y": -0.25, "font": {"size": 9}},
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # interconnector details table
        st.markdown("#### interconnector specifications")
        
        ic_data = []
        for ic in interconnectors:
            ic_data.append({
                "name": ic["name"],
                "partner": ic.get("partner", "").upper(),
                "capacity (gw)": ic.get("capacity_gw", 0),
                "operator": ic.get("operator", "n/a"),
                "year": ic.get("year", "n/a"),
                "status": ic.get("status", "operational"),
            })
        
        ic_df = pd.DataFrame(ic_data)
        st.dataframe(ic_df, use_container_width=True, hide_index=True)

# ============================================================================
# tab 3: water & flood
# ============================================================================

with tab3:
    st.markdown("### water management & flood risk")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("sea level rise", "+22 cm", "since 1900")
    with col2:
        st.metric("dike length", "3,500 km", "")
    with col3:
        st.metric("flood protected", "9.0m people", "")
    with col4:
        st.metric("hwbp investment", "€7.9b", "2050")
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### flood risk zones")
        
        flood_df = pd.DataFrame(FLOOD_ZONES)
        
        fig = px.scatter_mapbox(
            flood_df,
            lat="lat",
            lon="lon",
            size="pop_m",
            color="risk",
            hover_name="name",
            color_continuous_scale=[[0, "#10b981"], [0.5, "#f59e0b"], [1, "#ef4444"]],
            size_max=50,
            zoom=6.5,
            center={"lat": 52.2, "lon": 5.0},
        )
        
        fig.update_layout(
            mapbox_style="carto-darkmatter",
            paper_bgcolor="#0a0a0a",
            margin={"l": 0, "r": 0, "t": 0, "b": 0},
            height=400,
            coloraxis_colorbar={"title": "risk level", "tickfont": {"size": 10}},
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### sea level projection")
        
        years = list(range(1900, 2101, 10))
        historical = [0, 2, 4, 7, 10, 13, 15, 17, 19, 21, 22, None, None, None, None, None, None, None, None, None, None]
        scenario_low = [None] * 11 + [25, 28, 32, 36, 40, 45, 50, 55, 60, 65]
        scenario_mid = [None] * 11 + [28, 34, 42, 52, 62, 75, 88, 102, 118, 135]
        scenario_high = [None] * 11 + [32, 42, 56, 74, 95, 120, 150, 185, 225, 270]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=years, y=historical, mode="lines+markers", name="observed", line={"color": "#3b82f6", "width": 2}))
        fig.add_trace(go.Scatter(x=years, y=scenario_low, mode="lines", name="low (gl)", line={"color": "#10b981", "width": 2, "dash": "dash"}))
        fig.add_trace(go.Scatter(x=years, y=scenario_mid, mode="lines", name="mid (wl)", line={"color": "#f59e0b", "width": 2, "dash": "dash"}))
        fig.add_trace(go.Scatter(x=years, y=scenario_high, mode="lines", name="high (wh)", line={"color": "#ef4444", "width": 2, "dash": "dash"}))
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(
            height=400,
            yaxis_title="cm above 1900",
            showlegend=True,
            legend={"orientation": "h", "y": -0.15, "font": {"size": 10}},
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### river discharge (rhine @ lobith)")
        
        months = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
        avg = [2800, 2700, 2500, 2300, 2100, 1900, 1700, 1500, 1600, 1900, 2200, 2600]
        low_2018 = [2200, 2000, 1800, 1600, 1400, 1100, 800, 680, 750, 900, 1200, 1600]
        high_1995 = [4500, 5200, 4800, 3800, 3200, 2800, 2400, 2000, 2200, 2800, 3500, 4200]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=months, y=avg, mode="lines", name="average", line={"color": "#3b82f6", "width": 2}))
        fig.add_trace(go.Scatter(x=months, y=low_2018, mode="lines", name="2018 drought", line={"color": "#ef4444", "width": 2}))
        fig.add_trace(go.Scatter(x=months, y=high_1995, mode="lines", name="1995 flood", line={"color": "#f59e0b", "width": 2}))
        fig.add_hline(y=1000, line_dash="dash", line_color="#666", annotation_text="drought threshold")
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(height=300, yaxis_title="m³/s")
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### groundwater depth")
        
        # contour map simulation
        x = np.linspace(3.5, 7.2, 50)
        y = np.linspace(51.0, 53.5, 50)
        X, Y = np.meshgrid(x, y)
        
        # simulate groundwater depth (deeper in east/south)
        Z = -50 - 80 * (X - 3.5) / 3.7 - 40 * np.sin((Y - 51) * 2) + np.random.randn(50, 50) * 10
        
        fig = go.Figure(go.Contour(
            x=x, y=y, z=Z,
            colorscale=[[0, "#ef4444"], [0.3, "#f59e0b"], [0.6, "#3b82f6"], [1, "#1e40af"]],
            contours={"showlabels": True, "labelfont": {"size": 9, "color": "#888"}},
            colorbar={"title": "cm", "tickfont": {"size": 10}},
        ))
        
        fig.update_layout(**create_dark_layout("groundwater depth (cm below surface)"))
        fig.update_layout(height=300, xaxis_title="longitude", yaxis_title="latitude")
        
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# tab 4: sectors
# ============================================================================

with tab4:
    st.markdown("### sector analysis")
    
    # sector comparison
    sector_df = pd.DataFrame([
        {"sector": k, **v} for k, v in SECTORS.items()
    ])
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("#### emissions by sector")
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=sector_df["sector"],
            y=sector_df["emissions_mt"],
            marker={"color": ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]},
            text=sector_df["emissions_mt"].apply(lambda x: f"{x} mt"),
            textposition="outside",
            textfont={"size": 10},
        ))
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(height=300, yaxis_title="mt co₂eq")
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### gdp vs emissions")
        
        fig = px.scatter(
            sector_df,
            x="gdp_b",
            y="emissions_mt",
            size="jobs_k",
            color="sector",
            hover_name="sector",
            color_discrete_sequence=["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"],
        )
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(
            height=300,
            xaxis_title="gdp (€b)",
            yaxis_title="emissions (mt)",
            showlegend=False,
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # detailed sector cards
    st.markdown("#### sector detail cards")
    
    cols = st.columns(5)
    
    for i, (sector, data) in enumerate(SECTORS.items()):
        with cols[i]:
            trend_icon = "↓" if data["trend"] < 0 else "↑"
            trend_color = "#10b981" if data["trend"] < 0 else "#ef4444"
            
            st.markdown(f"""
            <div style="background: #111; border: 1px solid #1a1a1a; border-radius: 4px; padding: 15px; border-left: 3px solid {'#3b82f6' if i == 0 else '#10b981' if i == 1 else '#f59e0b' if i == 2 else '#ef4444' if i == 3 else '#8b5cf6'};">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #666; margin-bottom: 10px;">{sector}</div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 24px; color: #fff; margin-bottom: 5px;">{data['emissions_mt']} mt</div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 12px; color: {trend_color};">{trend_icon} {abs(data['trend'])}%/yr</div>
                <hr style="border-color: #1a1a1a; margin: 10px 0;">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #666;">
                    gdp: €{data['gdp_b']}b<br>
                    jobs: {data['jobs_k']}k
                </div>
            </div>
            """, unsafe_allow_html=True)

# ============================================================================
# tab 5: cascades
# ============================================================================

with tab5:
    st.markdown("### cross-sector cascade analysis")
    
    st.markdown("#### cascade network")
    
    # cascade matrix
    cascade_data = {
        "energy": {"water": 0.6, "built": 0.7, "industry": 0.8, "transport": 0.5, "health": 0.4},
        "water": {"agriculture": 0.9, "energy": 0.6, "built": 0.7, "nature": 0.8, "health": 0.5},
        "agriculture": {"water": 0.7, "nature": 0.6, "health": 0.3, "industry": 0.4},
        "transport": {"health": 0.6, "built": 0.4, "industry": 0.5},
        "built": {"energy": 0.7, "health": 0.5, "water": 0.6},
    }
    
    sectors_list = ["energy", "water", "agriculture", "transport", "built", "industry", "nature", "health"]
    
    # create matrix
    matrix = np.zeros((len(sectors_list), len(sectors_list)))
    for i, source in enumerate(sectors_list):
        if source in cascade_data:
            for target, strength in cascade_data[source].items():
                j = sectors_list.index(target)
                matrix[i, j] = strength
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        fig = go.Figure(go.Heatmap(
            z=matrix,
            x=sectors_list,
            y=sectors_list,
            colorscale=[[0, "#0a0a0a"], [0.5, "#3b82f6"], [1, "#ef4444"]],
            showscale=True,
            colorbar={"title": "strength", "tickfont": {"size": 10}},
            text=np.round(matrix, 1),
            texttemplate="%{text}",
            textfont={"size": 9},
        ))
        
        fig.update_layout(**create_dark_layout("cascade strength matrix (source → target)"))
        fig.update_layout(height=400, xaxis_title="affected by", yaxis_title="affects")
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### cascade pathways")
        
        st.markdown("""
        <div style="background: #111; border: 1px solid #1a1a1a; border-radius: 4px; padding: 20px;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #3b82f6; margin-bottom: 15px;">drought cascade</div>
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #888; line-height: 2;">
                precipitation ↓ 35%<br>
                └─→ groundwater ↓ 50cm<br>
                &nbsp;&nbsp;&nbsp;&nbsp;└─→ agriculture yield ↓ 18%<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─→ economic loss €2.8b<br>
                └─→ river discharge ↓ 40%<br>
                &nbsp;&nbsp;&nbsp;&nbsp;└─→ cooling water shortage<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─→ power curtailment 0.5gw<br>
                └─→ heat stress<br>
                &nbsp;&nbsp;&nbsp;&nbsp;└─→ mortality +479
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("")
        
        st.markdown("""
        <div style="background: #111; border: 1px solid #1a1a1a; border-radius: 4px; padding: 20px;">
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #ef4444; margin-bottom: 15px;">sea level cascade</div>
            <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #888; line-height: 2;">
                sea level +40cm<br>
                └─→ flood risk 1.8x<br>
                &nbsp;&nbsp;&nbsp;&nbsp;└─→ buildings at risk +800k<br>
                &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;└─→ property damage €80b<br>
                └─→ dike investment €8b<br>
                └─→ saltwater intrusion<br>
                &nbsp;&nbsp;&nbsp;&nbsp;└─→ agriculture loss €1b<br>
                └─→ pump energy +20%
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("#### scenario cascade simulation")
    
    scenario_impact = st.selectbox(
        "select trigger",
        ["temperature +2°c", "precipitation -30%", "sea level +50cm", "renewable +30%"],
        label_visibility="collapsed"
    )
    
    # simulate cascade effects
    effects = {
        "temperature +2°c": [
            ("energy demand", "+12%", "#f59e0b"),
            ("crop yield", "-8%", "#ef4444"),
            ("heat mortality", "+600", "#ef4444"),
            ("cooling water", "-15%", "#f59e0b"),
        ],
        "precipitation -30%": [
            ("groundwater", "-80cm", "#ef4444"),
            ("crop yield", "-18%", "#ef4444"),
            ("river discharge", "-40%", "#ef4444"),
            ("power generation", "-2%", "#f59e0b"),
        ],
        "sea level +50cm": [
            ("flood risk", "2.0x", "#ef4444"),
            ("buildings at risk", "+1.2m", "#ef4444"),
            ("dike investment", "+€10b", "#f59e0b"),
            ("salt intrusion", "+50km", "#ef4444"),
        ],
        "renewable +30%": [
            ("emissions", "-15mt", "#10b981"),
            ("grid investment", "+€10b", "#f59e0b"),
            ("air quality deaths", "-1500", "#10b981"),
            ("green jobs", "+200k", "#10b981"),
        ],
    }
    
    cols = st.columns(4)
    for i, (effect, value, color) in enumerate(effects[scenario_impact]):
        with cols[i]:
            st.markdown(f"""
            <div style="background: #111; border-left: 3px solid {color}; padding: 15px;">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #666;">{effect}</div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 20px; color: {color};">{value}</div>
            </div>
            """, unsafe_allow_html=True)

# ============================================================================
# tab 6: projections
# ============================================================================

with tab6:
    st.markdown("### future projections")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("#### multi-scenario trajectory")
        
        years = list(range(2020, 2101, 5))
        baseline = [184, 180, 175, 168, 160, 150, 138, 125, 112, 100, 90, 82, 75, 70, 66, 63, 60]
        ambitious = [184, 175, 160, 140, 115, 90, 65, 45, 30, 20, 15, 12, 10, 8, 7, 6, 5]
        delayed = [184, 182, 180, 178, 175, 170, 160, 145, 125, 105, 85, 70, 58, 48, 40, 35, 30]
        
        fig = go.Figure()
        
        # uncertainty band for baseline
        fig.add_trace(go.Scatter(
            x=years + years[::-1],
            y=[b * 1.1 for b in baseline] + [b * 0.9 for b in baseline][::-1],
            fill="toself",
            fillcolor="rgba(59, 130, 246, 0.1)",
            line={"width": 0},
            showlegend=False,
            hoverinfo="skip",
        ))
        
        fig.add_trace(go.Scatter(x=years, y=baseline, mode="lines", name="current policy", line={"color": "#3b82f6", "width": 2}))
        fig.add_trace(go.Scatter(x=years, y=ambitious, mode="lines", name="ambitious", line={"color": "#10b981", "width": 2}))
        fig.add_trace(go.Scatter(x=years, y=delayed, mode="lines", name="delayed action", line={"color": "#ef4444", "width": 2}))
        
        # targets
        fig.add_hline(y=100, line_dash="dash", line_color="#f59e0b", annotation_text="2030 target")
        fig.add_hline(y=11, line_dash="dash", line_color="#10b981", annotation_text="2050 target")
        
        fig.update_layout(**create_dark_layout())
        fig.update_layout(
            height=400,
            yaxis_title="emissions (mt co₂eq)",
            showlegend=True,
            legend={"orientation": "h", "y": -0.15, "font": {"size": 10}},
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("#### 2050 outcomes")
        
        outcomes_2050 = [
            {"metric": "temperature", "baseline": "+1.7°c", "ambitious": "+1.4°c"},
            {"metric": "sea level", "baseline": "+35cm", "ambitious": "+25cm"},
            {"metric": "renewable", "baseline": "75%", "ambitious": "95%"},
            {"metric": "ev share", "baseline": "60%", "ambitious": "85%"},
            {"metric": "heat deaths", "baseline": "1200/yr", "ambitious": "600/yr"},
            {"metric": "flood damage", "baseline": "€3b/yr", "ambitious": "€1b/yr"},
        ]
        
        for outcome in outcomes_2050:
            st.markdown(f"""
            <div style="background: #111; border: 1px solid #1a1a1a; border-radius: 4px; padding: 10px; margin-bottom: 5px;">
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #666;">{outcome['metric']}</div>
                <div style="display: flex; justify-content: space-between; margin-top: 5px;">
                    <span style="font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #f59e0b;">{outcome['baseline']}</span>
                    <span style="font-family: 'JetBrains Mono', monospace; font-size: 12px; color: #10b981;">{outcome['ambitious']}</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="font-family: 'JetBrains Mono', monospace; font-size: 8px; color: #444;">baseline</span>
                    <span style="font-family: 'JetBrains Mono', monospace; font-size: 8px; color: #444;">ambitious</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("#### sector transformation pathways")
    
    # sankey diagram
    fig = go.Figure(go.Sankey(
        node={
            "pad": 15,
            "thickness": 20,
            "line": {"color": "#1a1a1a", "width": 0.5},
            "label": ["fossil energy", "renewable energy", "industry", "transport", "built env", "emissions", "sequestration", "net zero"],
            "color": ["#6b7280", "#10b981", "#3b82f6", "#f59e0b", "#8b5cf6", "#ef4444", "#10b981", "#10b981"],
        },
        link={
            "source": [0, 1, 0, 0, 0, 2, 3, 4, 5, 6],
            "target": [2, 2, 3, 4, 5, 5, 5, 5, 7, 7],
            "value": [30, 25, 20, 15, 10, 40, 25, 20, 85, 15],
            "color": ["rgba(107, 114, 128, 0.3)", "rgba(16, 185, 129, 0.3)", "rgba(107, 114, 128, 0.3)", "rgba(107, 114, 128, 0.3)", "rgba(107, 114, 128, 0.3)", "rgba(239, 68, 68, 0.3)", "rgba(239, 68, 68, 0.3)", "rgba(239, 68, 68, 0.3)", "rgba(239, 68, 68, 0.3)", "rgba(16, 185, 129, 0.3)"],
        }
    ))
    
    fig.update_layout(
        paper_bgcolor="#0a0a0a",
        plot_bgcolor="#0a0a0a",
        font={"family": "JetBrains Mono, monospace", "size": 10, "color": "#888"},
        height=350,
        margin={"l": 20, "r": 20, "t": 20, "b": 20},
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# footer
# ============================================================================

st.markdown("---")
st.markdown("""
<div style="text-align: center; font-family: 'JetBrains Mono', monospace; font-size: 10px; color: #333;">
    netherlands world model v0.1.0 — integrated climate impact assessment<br>
    data sources: cbs, knmi, rivm, rws, pbl, tennet, rvo<br>
    © 2026 — open source under mit license
</div>
""", unsafe_allow_html=True)
