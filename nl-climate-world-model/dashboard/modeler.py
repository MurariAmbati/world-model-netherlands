#!/usr/bin/env python3
"""
netherlands world model — modeler interface

clean. white. minimal.
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ============================================================================
# config
# ============================================================================

st.set_page_config(
    page_title="nl world model · modeler",
    page_icon="◇",
    layout="wide",
    initial_sidebar_state="expanded",
)

# custom css - clean white modeler aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@300;400;500&display=swap');
    
    .main {
        background-color: #ffffff;
    }
    
    .stApp {
        background-color: #ffffff;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'IBM Plex Sans', sans-serif !important;
        color: #1a1a1a !important;
        font-weight: 500 !important;
    }
    
    p, span, div, label {
        font-family: 'IBM Plex Sans', sans-serif !important;
        color: #333333 !important;
    }
    
    /* sidebar */
    [data-testid="stSidebar"] {
        background-color: #fafafa;
        border-right: 1px solid #e5e5e5;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: #1a1a1a !important;
    }
    
    /* metrics */
    .stMetric {
        background-color: #fafafa;
        padding: 20px;
        border-radius: 8px;
        border: 1px solid #e5e5e5;
    }
    
    .stMetric label {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 11px !important;
        color: #666666 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        font-family: 'IBM Plex Sans', sans-serif !important;
        font-size: 28px !important;
        font-weight: 600 !important;
        color: #1a1a1a !important;
    }
    
    .stMetric [data-testid="stMetricDelta"] {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 12px !important;
    }
    
    /* tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0px;
        background-color: #fafafa;
        border-radius: 8px;
        padding: 4px;
    }
    
    .stTabs [data-baseweb="tab"] {
        font-family: 'IBM Plex Sans', sans-serif !important;
        font-size: 13px !important;
        font-weight: 500 !important;
        color: #666666 !important;
        background-color: transparent;
        border: none;
        padding: 12px 24px;
        border-radius: 6px;
    }
    
    .stTabs [aria-selected="true"] {
        color: #1a1a1a !important;
        background-color: #ffffff !important;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    
    /* buttons */
    .stButton > button {
        font-family: 'IBM Plex Sans', sans-serif !important;
        font-weight: 500 !important;
        background-color: #1a1a1a;
        color: #ffffff;
        border: none;
        border-radius: 6px;
        padding: 10px 20px;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background-color: #333333;
        color: #ffffff;
    }
    
    /* selectbox */
    .stSelectbox label {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 11px !important;
        color: #666666 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* slider */
    .stSlider label {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 11px !important;
        color: #666666 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* expander */
    .streamlit-expanderHeader {
        font-family: 'IBM Plex Sans', sans-serif !important;
        font-weight: 500 !important;
        color: #1a1a1a !important;
        background-color: #fafafa;
        border-radius: 8px;
    }
    
    /* dataframe */
    .stDataFrame {
        border: 1px solid #e5e5e5;
        border-radius: 8px;
    }
    
    /* text input */
    .stTextInput label {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 11px !important;
        color: #666666 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .stTextInput input {
        font-family: 'IBM Plex Sans', sans-serif !important;
        border: 1px solid #e5e5e5;
        border-radius: 6px;
        background-color: #fafafa;
    }
    
    /* number input */
    .stNumberInput label {
        font-family: 'IBM Plex Mono', monospace !important;
        font-size: 11px !important;
        color: #666666 !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* divider */
    hr {
        border: none;
        border-top: 1px solid #e5e5e5;
        margin: 24px 0;
    }
    
    /* custom classes */
    .module-card {
        background-color: #fafafa;
        border: 1px solid #e5e5e5;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 16px;
    }
    
    .module-header {
        font-size: 14px;
        font-weight: 600;
        color: #1a1a1a;
        margin-bottom: 8px;
    }
    
    .module-status {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 11px;
        color: #666666;
    }
    
    .connection-line {
        stroke: #e5e5e5;
        stroke-width: 2;
    }
    
    .node-active {
        fill: #1a1a1a;
    }
    
    .node-inactive {
        fill: #e5e5e5;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# sidebar - model configuration
# ============================================================================

with st.sidebar:
    st.markdown("### ◇ modeler")
    st.markdown("---")
    
    st.markdown("##### configuration")
    
    scenario = st.selectbox(
        "scenario",
        ["baseline 1991-2020", "knmi23 gh 2050", "knmi23 wh 2100", "custom policy"],
        index=0
    )
    
    time_horizon = st.slider(
        "time horizon",
        min_value=2020,
        max_value=2100,
        value=(2020, 2050),
        step=5
    )
    
    resolution = st.selectbox(
        "spatial resolution",
        ["municipality", "province", "national", "grid 1km"],
        index=0
    )
    
    st.markdown("---")
    
    st.markdown("##### modules")
    
    modules = {
        "climate & atmosphere": True,
        "water & delta": True,
        "land use & ecosystems": True,
        "energy": True,
        "built environment": False,
        "transport": False,
        "agriculture & food": True,
        "health & social": False,
        "industry & economy": False,
        "governance & finance": False,
    }
    
    for module, default in modules.items():
        modules[module] = st.checkbox(module, value=default)
    
    st.markdown("---")
    
    if st.button("run simulation", use_container_width=True):
        st.info("simulation queued...")


# ============================================================================
# main content
# ============================================================================

st.markdown("## netherlands world model")
st.markdown("integrated climate-environment-society modeling platform")

st.markdown("---")

# tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "overview", 
    "modules", 
    "connections", 
    "parameters", 
    "outputs"
])


# ----------------------------------------------------------------------------
# tab 1: overview
# ----------------------------------------------------------------------------

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="active modules",
            value=sum(modules.values()),
            delta=f"of {len(modules)} total"
        )
    
    with col2:
        st.metric(
            label="connections",
            value="47",
            delta="+12 enabled"
        )
    
    with col3:
        st.metric(
            label="parameters",
            value="1,284",
            delta="calibrated"
        )
    
    with col4:
        st.metric(
            label="timesteps",
            value=f"{(time_horizon[1] - time_horizon[0]) // 5}",
            delta="5yr intervals"
        )
    
    st.markdown("---")
    
    # system diagram placeholder
    st.markdown("##### system architecture")
    
    # create a simple node diagram using plotly
    fig = go.Figure()
    
    # module positions (circular layout)
    n_modules = len(modules)
    angles = np.linspace(0, 2 * np.pi, n_modules, endpoint=False)
    radius = 2
    
    module_names = list(modules.keys())
    x_pos = radius * np.cos(angles)
    y_pos = radius * np.sin(angles)
    
    # draw connections between active modules
    active_indices = [i for i, (k, v) in enumerate(modules.items()) if v]
    for i in active_indices:
        for j in active_indices:
            if i < j:
                fig.add_trace(go.Scatter(
                    x=[x_pos[i], x_pos[j]],
                    y=[y_pos[i], y_pos[j]],
                    mode='lines',
                    line=dict(color='#e5e5e5', width=1),
                    hoverinfo='skip',
                    showlegend=False
                ))
    
    # draw nodes
    colors = ['#1a1a1a' if v else '#e5e5e5' for v in modules.values()]
    sizes = [30 if v else 20 for v in modules.values()]
    
    fig.add_trace(go.Scatter(
        x=x_pos,
        y=y_pos,
        mode='markers+text',
        marker=dict(
            size=sizes,
            color=colors,
            line=dict(color='#ffffff', width=2)
        ),
        text=[n.split(' ')[0] for n in module_names],
        textposition='bottom center',
        textfont=dict(size=10, color='#666666', family='IBM Plex Sans'),
        hovertext=module_names,
        hoverinfo='text',
        showlegend=False
    ))
    
    fig.update_layout(
        height=400,
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff',
        margin=dict(l=40, r=40, t=20, b=40),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-3.5, 3.5]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-3.5, 3.5]),
    )
    
    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------------
# tab 2: modules
# ----------------------------------------------------------------------------

with tab2:
    st.markdown("##### module configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="background-color: #fafafa; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">climate & atmosphere</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #666666;">status: active · 142 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #333333;">
                temperature, precipitation, sea level rise, extreme events
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #fafafa; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">water & delta</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #666666;">status: active · 186 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #333333;">
                groundwater, surface water, flood risk, drought indices
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #fafafa; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">land use & ecosystems</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #666666;">status: active · 203 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #333333;">
                land cover, biodiversity, carbon storage, nature areas
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #fafafa; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">energy</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #666666;">status: active · 167 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #333333;">
                generation, consumption, renewables, grid capacity
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #fafafa; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">agriculture & food</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #666666;">status: active · 178 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #333333;">
                crop yields, livestock, emissions, food security
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px; opacity: 0.5;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">built environment</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #999999;">status: inactive · 134 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #999999;">
                housing, infrastructure, urban heat, construction
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px; opacity: 0.5;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">transport</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #999999;">status: inactive · 98 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #999999;">
                mobility, emissions, electrification, infrastructure
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px; opacity: 0.5;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">health & social</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #999999;">status: inactive · 112 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #999999;">
                demographics, health impacts, vulnerability, wellbeing
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px; opacity: 0.5;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">industry & economy</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #999999;">status: inactive · 156 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #999999;">
                gdp, employment, industrial emissions, circular economy
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 24px; margin-bottom: 16px; opacity: 0.5;">
            <div style="font-size: 14px; font-weight: 600; color: #1a1a1a; margin-bottom: 4px;">governance & finance</div>
            <div style="font-family: 'IBM Plex Mono', monospace; font-size: 11px; color: #999999;">status: inactive · 108 parameters</div>
            <div style="margin-top: 12px; font-size: 13px; color: #999999;">
                policy instruments, investments, adaptation costs
            </div>
        </div>
        """, unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# tab 3: connections
# ----------------------------------------------------------------------------

with tab3:
    st.markdown("##### module connections")
    
    # connection matrix
    active_modules = [k for k, v in modules.items() if v]
    n_active = len(active_modules)
    
    # create dummy connection matrix
    np.random.seed(42)
    connection_matrix = np.random.choice([0, 1], size=(n_active, n_active), p=[0.4, 0.6])
    np.fill_diagonal(connection_matrix, 0)
    
    # make symmetric
    connection_matrix = np.triu(connection_matrix) + np.triu(connection_matrix, 1).T
    
    fig = go.Figure(data=go.Heatmap(
        z=connection_matrix,
        x=[m.split(' ')[0] for m in active_modules],
        y=[m.split(' ')[0] for m in active_modules],
        colorscale=[[0, '#fafafa'], [1, '#1a1a1a']],
        showscale=False,
        hovertemplate='%{y} → %{x}<br>connected: %{z}<extra></extra>'
    ))
    
    fig.update_layout(
        height=400,
        paper_bgcolor='#ffffff',
        plot_bgcolor='#ffffff',
        margin=dict(l=100, r=40, t=20, b=100),
        xaxis=dict(tickangle=45, tickfont=dict(size=11, family='IBM Plex Sans')),
        yaxis=dict(tickfont=dict(size=11, family='IBM Plex Sans')),
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.markdown("##### connection details")
    
    # sample connections table
    connections_data = pd.DataFrame({
        'source': ['climate', 'climate', 'water', 'land use', 'energy'],
        'target': ['water', 'agriculture', 'land use', 'agriculture', 'climate'],
        'variable': ['precipitation', 'temperature', 'groundwater', 'crop area', 'emissions'],
        'strength': ['strong', 'strong', 'medium', 'medium', 'weak'],
        'delay': ['0 yr', '0 yr', '1 yr', '0 yr', '5 yr'],
    })
    
    st.dataframe(
        connections_data,
        use_container_width=True,
        hide_index=True
    )


# ----------------------------------------------------------------------------
# tab 4: parameters
# ----------------------------------------------------------------------------

with tab4:
    st.markdown("##### parameter editor")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        param_module = st.selectbox(
            "select module",
            active_modules,
            key="param_module"
        )
        
        param_category = st.selectbox(
            "category",
            ["physical constants", "calibration factors", "scenario inputs", "initial conditions"],
            key="param_category"
        )
    
    with col2:
        st.markdown(f"##### {param_module} · {param_category}")
        
        # sample parameters
        params_data = pd.DataFrame({
            'parameter': ['temp_sensitivity', 'precip_factor', 'sea_level_offset', 'extreme_threshold', 'baseline_year'],
            'value': [2.5, 1.08, 0.0, 95.0, 1991],
            'unit': ['°C/doubling', 'ratio', 'm', 'percentile', 'year'],
            'min': [1.5, 0.8, -0.5, 90.0, 1980],
            'max': [4.5, 1.3, 0.5, 99.0, 2020],
            'source': ['IPCC AR6', 'KNMI23', 'calibrated', 'literature', 'config'],
        })
        
        st.dataframe(
            params_data,
            use_container_width=True,
            hide_index=True
        )
    
    st.markdown("---")
    
    st.markdown("##### quick adjustments")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.number_input("climate sensitivity (°C)", value=2.5, min_value=1.5, max_value=4.5, step=0.1)
    
    with col2:
        st.number_input("sea level rise (cm/decade)", value=3.5, min_value=1.0, max_value=10.0, step=0.5)
    
    with col3:
        st.number_input("emission reduction rate (%/yr)", value=2.0, min_value=0.0, max_value=10.0, step=0.5)


# ----------------------------------------------------------------------------
# tab 5: outputs
# ----------------------------------------------------------------------------

with tab5:
    st.markdown("##### simulation outputs")
    
    # placeholder output data
    years = np.arange(2020, 2055, 5)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # temperature projection
        temp_data = pd.DataFrame({
            'year': years,
            'mean': 10.5 + (years - 2020) * 0.03,
            'lower': 10.5 + (years - 2020) * 0.02,
            'upper': 10.5 + (years - 2020) * 0.04,
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=temp_data['year'], y=temp_data['upper'],
            mode='lines', line=dict(width=0), showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=temp_data['year'], y=temp_data['lower'],
            mode='lines', line=dict(width=0), fill='tonexty',
            fillcolor='rgba(26,26,26,0.1)', showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=temp_data['year'], y=temp_data['mean'],
            mode='lines+markers', line=dict(color='#1a1a1a', width=2),
            marker=dict(size=6), name='temperature'
        ))
        
        fig.update_layout(
            title=dict(text='mean temperature (°C)', font=dict(size=13, family='IBM Plex Sans')),
            height=300,
            paper_bgcolor='#ffffff',
            plot_bgcolor='#fafafa',
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(gridcolor='#e5e5e5', tickfont=dict(size=10)),
            yaxis=dict(gridcolor='#e5e5e5', tickfont=dict(size=10)),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # sea level
        sl_data = pd.DataFrame({
            'year': years,
            'mean': 0 + (years - 2020) * 0.35,
            'lower': 0 + (years - 2020) * 0.25,
            'upper': 0 + (years - 2020) * 0.50,
        })
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=sl_data['year'], y=sl_data['upper'],
            mode='lines', line=dict(width=0), showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=sl_data['year'], y=sl_data['lower'],
            mode='lines', line=dict(width=0), fill='tonexty',
            fillcolor='rgba(26,26,26,0.1)', showlegend=False
        ))
        fig.add_trace(go.Scatter(
            x=sl_data['year'], y=sl_data['mean'],
            mode='lines+markers', line=dict(color='#1a1a1a', width=2),
            marker=dict(size=6), name='sea level'
        ))
        
        fig.update_layout(
            title=dict(text='sea level rise (cm)', font=dict(size=13, family='IBM Plex Sans')),
            height=300,
            paper_bgcolor='#ffffff',
            plot_bgcolor='#fafafa',
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(gridcolor='#e5e5e5', tickfont=dict(size=10)),
            yaxis=dict(gridcolor='#e5e5e5', tickfont=dict(size=10)),
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.markdown("##### export")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.button("export csv", use_container_width=True)
    with col2:
        st.button("export netcdf", use_container_width=True)
    with col3:
        st.button("export report", use_container_width=True)
    with col4:
        st.button("save scenario", use_container_width=True)


# ============================================================================
# footer
# ============================================================================

st.markdown("---")
st.markdown(
    "<div style='text-align: center; font-family: IBM Plex Mono, monospace; font-size: 11px; color: #999999;'>"
    "netherlands world model · modeler interface · v0.1.0"
    "</div>",
    unsafe_allow_html=True
)
