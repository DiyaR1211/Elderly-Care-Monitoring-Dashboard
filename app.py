

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os, sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)
from pipeline import (get_all_patients, get_kpi_summary, get_alerts_table,
                      get_condition_summary, get_age_living_summary,
                      get_flag_distribution, get_compound_risk_summary)

st.set_page_config(page_title="Elderly Care Monitor",
                   page_icon="🏥", layout="wide",
                   initial_sidebar_state="expanded")

# ═══════════════════════════════════════════════════════════
# CSS — complete override, no transparency issues
# ═══════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Hard reset ── */
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }

/* ── Force white main background ── */
.stApp { background: #F1F5F9 !important; }
.main  { background: #F1F5F9 !important; }
section[data-testid="stSidebar"] ~ .main { background: #F1F5F9 !important; }
.block-container {
    background: #F1F5F9 !important;
    padding: 1.5rem 2rem 3rem 2rem !important;
    max-width: 1400px !important;
}

/* ── ALL text default dark ── */
html, body, .stApp, .stMarkdown, p, div, span, h1, h2, h3,
label, .stText, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
    color: #0F172A !important;
}

/* ── SIDEBAR — dark navy, no transparency ── */
section[data-testid="stSidebar"] {
    background: #0F172A !important;
    border-right: 1px solid #1E293B !important;
    width: 250px !important;
    min-width: 250px !important;
}
section[data-testid="stSidebar"] > div {
    background: #0F172A !important;
    padding: 0 !important;
}
/* ALL sidebar text white */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown {
    color: #CBD5E1 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Sidebar selectbox */
section[data-testid="stSidebar"] .stSelectbox > label {
    color: #64748B !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #1E293B !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
    color: #E2E8F0 !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] span {
    color: #E2E8F0 !important;
}

/* Sidebar slider */
section[data-testid="stSidebar"] .stSlider > label {
    color: #64748B !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
section[data-testid="stSidebar"] [data-testid="stTickBarMin"],
section[data-testid="stSidebar"] [data-testid="stTickBarMax"] {
    color: #64748B !important;
}

/* Sidebar multiselect */
section[data-testid="stSidebar"] .stMultiSelect > label {
    color: #64748B !important;
    font-size: 10px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
section[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: #1E3A5F !important;
}

/* ── Sidebar collapse button ── */
[data-testid="collapsedControl"] {
    background: #1E293B !important;
    border-radius: 0 8px 8px 0 !important;
    border: 1px solid #334155 !important;
}
[data-testid="collapsedControl"] svg {
    fill: #94A3B8 !important;
    color: #94A3B8 !important;
}

/* ── Sidebar radio nav ── */
section[data-testid="stSidebar"] .stRadio {
    margin: 0 !important;
    padding: 0 8px !important;
}
section[data-testid="stSidebar"] .stRadio > div {
    gap: 2px !important;
    display: flex !important;
    flex-direction: column !important;
}
section[data-testid="stSidebar"] .stRadio label {
    display: flex !important;
    align-items: center !important;
    padding: 9px 14px !important;
    border-radius: 9px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #94A3B8 !important;
    cursor: pointer !important;
    transition: background 0.12s, color 0.12s !important;
    margin: 0 !important;
    line-height: 1.3 !important;
    white-space: nowrap !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
    background: #1E293B !important;
    color: #E2E8F0 !important;
}
/* Selected nav item */
section[data-testid="stSidebar"] .stRadio label[data-selected="true"],
section[data-testid="stSidebar"] .stRadio [aria-checked="true"] + div label,
section[data-testid="stSidebar"] .stRadio input:checked + div {
    background: linear-gradient(90deg,#2563EB,#1D4ED8) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    box-shadow: 0 2px 10px rgba(37,99,235,0.4) !important;
}
/* Hide the radio circle dots */
section[data-testid="stSidebar"] .stRadio [data-testid="stMarkdownContainer"] { display:none !important; }
section[data-testid="stSidebar"] .stRadio input[type="radio"] {
    display: none !important;
    width: 0 !important;
    height: 0 !important;
    opacity: 0 !important;
    position: absolute !important;
}
section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] > div:first-child {
    display: none !important;
}
section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] {
    background: transparent !important;
    border: none !important;
    padding: 0 !important;
}
section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"]:has(input:checked) > div:last-child {
    background: linear-gradient(90deg,#2563EB,#1D4ED8) !important;
    color: white !important;
    font-weight: 700 !important;
    border-radius: 9px !important;
    box-shadow: 0 2px 10px rgba(37,99,235,0.4) !important;
}
section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] > div:last-child {
    padding: 9px 14px !important;
    border-radius: 9px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #94A3B8 !important;
    width: 100% !important;
    transition: all 0.12s !important;
}
section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] > div:last-child:hover {
    background: #1E293B !important;
    color: #E2E8F0 !important;
}

/* ── KPI cards ── */
.kpi-card {
    border-radius: 16px !important;
    padding: 20px 18px 14px !important;
    border: none !important;
    box-shadow: 0 4px 20px rgba(0,0,0,0.10) !important;
    min-height: 115px;
    position: relative;
    overflow: hidden;
}
.kpi-lbl {
    font-size: 10px !important;
    font-weight: 700 !important;
    color: rgba(255,255,255,0.75) !important;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-bottom: 6px;
    display: block;
}
.kpi-num {
    font-size: 36px !important;
    font-weight: 800 !important;
    color: #FFFFFF !important;
    line-height: 1.05;
    display: block;
    margin-bottom: 4px;
}
.kpi-hint {
    font-size: 11px !important;
    color: rgba(255,255,255,0.65) !important;
    display: block;
}

/* ── Chart containers ── */
.chart-card {
    background: #FFFFFF !important;
    border-radius: 16px !important;
    border: 1px solid #E2E8F0 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05) !important;
    padding: 4px !important;
    margin-bottom: 8px !important;
}

/* ── Page heading ── */
.pg-title {
    font-size: 24px !important;
    font-weight: 800 !important;
    color: #0F172A !important;
    margin: 0 0 2px !important;
    line-height: 1.2;
}
.pg-sub {
    font-size: 13px !important;
    color: #64748B !important;
    margin: 0 0 20px !important;
}

/* ── Section heading ── */
.sec-h {
    font-size: 13px !important;
    font-weight: 700 !important;
    color: #1E293B !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 24px 0 10px !important;
    padding-bottom: 6px;
    border-bottom: 2px solid #E2E8F0;
}

/* ── Alert level pills ── */
.pill-imm  { background:#FEE2E2; color:#991B1B !important; font-size:11px !important; font-weight:700 !important; padding:3px 10px; border-radius:20px; display:inline-block; }
.pill-high { background:#FEF3C7; color:#92400E !important; font-size:11px !important; font-weight:700 !important; padding:3px 10px; border-radius:20px; display:inline-block; }
.pill-mon  { background:#DBEAFE; color:#1E40AF !important; font-size:11px !important; font-weight:700 !important; padding:3px 10px; border-radius:20px; display:inline-block; }
.pill-stab { background:#DCFCE7; color:#166534 !important; font-size:11px !important; font-weight:700 !important; padding:3px 10px; border-radius:20px; display:inline-block; }

/* ── Info box ── */
.info-box {
    background: #EFF6FF !important;
    border-left: 4px solid #2563EB !important;
    border-radius: 10px !important;
    padding: 14px 18px !important;
    margin-bottom: 18px !important;
    font-size: 13px !important;
    color: #1E3A5F !important;
    line-height: 1.7;
}

/* ── Alert summary cards ── */
.alert-sum {
    border-radius: 14px;
    padding: 18px;
    text-align: center;
    border: 1px solid;
}

/* ── Patient banner ── */
.pt-banner {
    background: #FFFFFF !important;
    border-radius: 16px;
    padding: 20px 24px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    margin-bottom: 16px;
}
.pt-banner * { color: #0F172A !important; }
.m-pill * { color: #0F172A !important; }
.m-pill-lbl { color: #64748B !important; }
.pt-id   { font-size:20px !important; font-weight:800 !important; color:#0F172A !important; display:block; }
.pt-meta { font-size:12px !important; color:#475569 !important; margin-top:3px; display:block; }

/* ── Metric pill ── */
.m-pill {
    background: #F8FAFC !important;
    border-radius: 12px;
    padding: 14px 8px;
    text-align: center;
    border: 1px solid #E2E8F0;
}
.m-pill-lbl { font-size:9px !important; font-weight:700 !important; color:#64748B !important; text-transform:uppercase; letter-spacing:0.07em; display:block; margin-bottom:4px; }
.m-pill-val { font-size:22px !important; font-weight:800 !important; line-height:1.1; display:block; color:#0F172A !important; }

/* ── Rule card ── */
.rule-card {
    background: #FFFFFF !important;
    border-radius: 12px;
    padding: 14px 18px;
    margin-bottom: 10px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.04);
}

/* ── EDA card ── */
.eda-card {
    background: #FFFFFF !important;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #FFFFFF !important;
    border-radius: 12px !important;
    padding: 4px !important;
    border: 1px solid #E2E8F0 !important;
    gap: 2px !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: #475569 !important;
    padding: 7px 16px !important;
    background: transparent !important;
    font-family: 'Inter', sans-serif !important;
}
.stTabs [aria-selected="true"] {
    background: #2563EB !important;
    color: #FFFFFF !important;
}

/* ── Checkbox ── */
.stCheckbox label { color: #1E293B !important; font-size:13px !important; font-weight:500 !important; }
.stCheckbox label span { color: #1E293B !important; }

/* ── Text input ── */
.stTextInput input {
    background: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
    color: #0F172A !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}
.stTextInput label { color: #0F172A !important; font-size:13px !important; }

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid #E2E8F0 !important;
}

/* ── Divider ── */
hr { border-color: #E2E8F0 !important; }

/* ══ DROPDOWN COMPLETE OVERRIDE ══ */

/* Box background + border */
div[data-baseweb="select"] > div:first-child {
    background-color: #1E293B !important;
    border-color: #334155 !important;
    border-radius: 8px !important;
}

/* Selected value text */
div[data-baseweb="select"] div[class$="ValueContainer"] *,
div[data-baseweb="select"] div[class*="ValueContainer"] *,
div[data-baseweb="select"] span[class*="value"],
div[data-baseweb="select"] div[class*="single"],
div[data-baseweb="select"] p {
    color: #FFFFFF !important;
    font-size: 13px !important;
    font-weight: 500 !important;
}

/* Placeholder */
div[data-baseweb="select"] div[class*="placeholder"],
div[data-baseweb="select"] [class*="Placeholder"] {
    color: #64748B !important;
}

/* Arrow chevron */
div[data-baseweb="select"] svg { fill: #94A3B8 !important; }

/* Dropdown popup container */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
ul[data-baseweb="menu"],
div[data-baseweb="menu"] {
    background-color: #1E293B !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
}

/* Each option item */
ul[data-baseweb="menu"] li,
div[data-baseweb="menu"] li,
[role="option"],
[data-baseweb="menu-item"] {
    color: #FFFFFF !important;
    background-color: #1E293B !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
}

/* Hovered / focused option */
ul[data-baseweb="menu"] li:hover,
div[data-baseweb="menu"] li:hover,
[role="option"]:hover,
[data-baseweb="menu-item"]:hover,
[data-baseweb="menu-item"]:focus,
[aria-selected="true"] {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
}

/* Multiselect selected tags */
[data-baseweb="tag"] {
    background-color: #2563EB !important;
    border: none !important;
    border-radius: 6px !important;
}
[data-baseweb="tag"] *,
[data-baseweb="tag"] span {
    color: #FFFFFF !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

/* Input text inside multiselect */
div[data-baseweb="select"] input {
    color: #FFFFFF !important;
    caret-color: #FFFFFF !important;
}

/* Force all text inside any select component white */
section[data-testid="stSidebar"] div[data-baseweb="select"] *:not(svg):not(path) {
    color: #FFFFFF !important;
}

/* ── Hide Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden !important; }
[data-testid="stDecoration"] { display: none !important; }

/* ── Radio ── */
.stRadio label { color: #1E293B !important; font-size:13px !important; }
.stRadio > label { color: #64748B !important; font-size:10px !important; font-weight:700 !important; text-transform:uppercase !important; letter-spacing:0.07em !important; }
section[data-testid="stSidebar"] .stRadio label { color: #94A3B8 !important; }
</style>
""", unsafe_allow_html=True)

# ── Chart theme ───────────────────────────────────────────
CHART = dict(
    plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
    font=dict(family='Inter', size=13, color='#1E293B'),
    margin=dict(t=52, b=36, l=20, r=20),
    hoverlabel=dict(bgcolor='#1E293B', font_size=13, font_color='#FFFFFF',
                    font_family='Inter', bordercolor='#334155'),
    xaxis=dict(showgrid=False, linecolor='#CBD5E1', zeroline=False,
               tickfont=dict(size=12, color='#334155'),
               title_font=dict(size=12, color='#475569')),
    yaxis=dict(gridcolor='#E2E8F0', linecolor='#CBD5E1', zeroline=False,
               tickfont=dict(size=12, color='#334155'),
               title_font=dict(size=12, color='#475569')),
    title_font=dict(size=14, color='#0F172A', family='Inter'),
    legend=dict(font=dict(size=12, color='#334155'),
                bgcolor='rgba(255,255,255,0.9)',
                borderwidth=1, bordercolor='#E2E8F0')
)

CC = {'cognitive':'#EF4444','cardiac':'#F59E0B',
      'mobility':'#3B82F6','diabetes':'#22C55E'}
CL = {'Alone':'#EF4444','Assisted':'#22C55E'}
CA = {'Immediate':'#EF4444','High Priority':'#F59E0B',
      'Monitor':'#3B82F6','Stable':'#22C55E'}

def chart_wrap(fig, height=320):
    fig.update_layout(**CHART, height=height)
    # Force all axis fonts dark on every chart
    fig.update_xaxes(tickfont=dict(size=12, color='#334155', family='Inter'),
                     title_font=dict(size=12, color='#475569', family='Inter'))
    fig.update_yaxes(tickfont=dict(size=12, color='#334155', family='Inter'),
                     title_font=dict(size=12, color='#475569', family='Inter'))
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='padding:24px 20px 10px'>
      <div style='font-size:22px;font-weight:800;color:#F1F5F9;
                  letter-spacing:-0.5px;line-height:1'>🏥 CareMonitor</div>
      <div style='font-size:11px;color:#475569;margin-top:4px;font-weight:500'>
        Elderly Risk Dashboard · v3</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:1px;background:#1E293B;margin:8px 0 16px'></div>",
                unsafe_allow_html=True)

    st.markdown("<div style='padding:0 20px 4px;font-size:10px;font-weight:700;"
                "color:#334155;text-transform:uppercase;letter-spacing:0.1em'>"
                "Navigation</div>", unsafe_allow_html=True)

    if 'page' not in st.session_state:
        st.session_state.page = 'overview'

    nav_items = [
        ('overview', '📊', 'Risk Overview'),
        ('alerts',   '🔴', 'Alerts & Actions'),
        ('patient',  '🔍', 'Patient Drill-Down'),
        ('segments', '📈', 'Segment Analysis'),
        ('eda',      '🔬', 'EDA Connection'),
    ]

    # Inject active-state highlight for current page
    page_idx = {'overview':1,'alerts':2,'patient':3,'segments':4,'eda':5}
    active_n  = page_idx.get(st.session_state.page, 1)
    st.markdown(f"""
    <style>
    section[data-testid="stSidebar"] .stButton:nth-of-type({active_n}) > button {{
        background: linear-gradient(90deg,#2563EB,#1D4ED8) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 8px rgba(37,99,235,0.35) !important;
    }}
    </style>""", unsafe_allow_html=True)

    for key, icon, label in nav_items:
        if st.button(f"{icon}  {label}", key=f"nb_{key}",
                     use_container_width=True):
            st.session_state.page = key
            st.rerun()

    st.markdown("<div style='height:1px;background:#1E293B;margin:16px 0'></div>",
                unsafe_allow_html=True)
    st.markdown("<div style='padding:0 20px 8px;font-size:10px;font-weight:700;"
                "color:#334155;text-transform:uppercase;letter-spacing:0.1em'>"
                "Filters</div>", unsafe_allow_html=True)

    with st.container():
        condition_f = st.selectbox("Condition",
            ["All","cognitive","cardiac","mobility","diabetes"])
        living_f = st.selectbox("Living Condition", ["All","Alone","Assisted"])
        age_r    = st.slider("Age Range", 65, 90, (65, 90))
        alert_f  = st.multiselect("Alert Levels",
            ["Immediate","High Priority","Monitor","Stable"],
            default=["Immediate","High Priority","Monitor","Stable"],
            placeholder="All levels shown")

    st.markdown("<div style='height:1px;background:#1E293B;margin:16px 0'></div>",
                unsafe_allow_html=True)
    st.markdown("""
    <div style='padding:0 20px 20px;font-size:12px;line-height:2.4'>
      <div style='font-size:10px;font-weight:700;color:#334155;
                  text-transform:uppercase;letter-spacing:0.1em;
                  margin-bottom:6px'>Alert Legend</div>
      <div><span style='color:#EF4444;font-weight:700;font-size:14px'>●</span>
           <span style='color:#94A3B8'> Immediate</span></div>
      <div><span style='color:#F59E0B;font-weight:700;font-size:14px'>●</span>
           <span style='color:#94A3B8'> High Priority</span></div>
      <div><span style='color:#3B82F6;font-weight:700;font-size:14px'>●</span>
           <span style='color:#94A3B8'> Monitor</span></div>
      <div><span style='color:#22C55E;font-weight:700;font-size:14px'>●</span>
           <span style='color:#94A3B8'> Stable</span></div>
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# DATA
# ══════════════════════════════════════════════════════════
@st.cache_data
def load(cond, liv, amin, amax):
    return get_all_patients({'condition':cond,'living':liv,
                              'age_min':amin,'age_max':amax})

df_full = load(condition_f, living_f, age_r[0], age_r[1])
df = df_full[df_full['alert_level'].isin(alert_f)].copy() if alert_f else df_full.copy()
kpis = get_kpi_summary(df)
page = st.session_state.page

# ── KPI bar ───────────────────────────────────────────────
def kpi_bar():
    cols = st.columns(6)
    # gradient backgrounds for each card
    gradients = [
        "linear-gradient(135deg,#2563EB 0%,#1D4ED8 100%)",
        "linear-gradient(135deg,#EF4444 0%,#DC2626 100%)" if kpis["mean_risk_score"]>50
            else "linear-gradient(135deg,#F59E0B 0%,#D97706 100%)",
        "linear-gradient(135deg,#EF4444 0%,#B91C1C 100%)",
        "linear-gradient(135deg,#F59E0B 0%,#B45309 100%)",
        "linear-gradient(135deg,#EF4444 0%,#DC2626 100%)" if kpis["mean_adherence"]<0.65
            else "linear-gradient(135deg,#22C55E 0%,#15803D 100%)",
        "linear-gradient(135deg,#8B5CF6 0%,#6D28D9 100%)",
    ]
    items = [
        ("Total Patients",   str(kpis["total_patients"]),   "monitored"),
        ("Mean Risk Score",  str(kpis["mean_risk_score"]),  "baseline 45.3"),
        ("Immediate Alerts", str(kpis["immediate_alerts"]), "act today"),
        ("Action Needed",    str(kpis["action_needed"]),    "imm + high priority"),
        ("Mean Adherence",   str(kpis["mean_adherence"]),   "baseline 0.69"),
        ("Danger Zone",      str(kpis["danger_zone_count"]),"2+ flags (H5)"),
    ]
    for col,(lbl,val,hint),grad in zip(cols,items,gradients):
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="background:{grad}">
              <span class="kpi-lbl">{lbl}</span>
              <span class="kpi-num">{val}</span>
              <span class="kpi-hint">{hint}</span>
            </div>""", unsafe_allow_html=True)
    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: RISK OVERVIEW
# ══════════════════════════════════════════════════════════
if page == 'overview':
    st.markdown('<div class="pg-title">📊 Risk Overview</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="pg-sub">Monitoring <b>{kpis["total_patients"]}</b> patients &nbsp;·&nbsp; '
        f'Condition: <b>{condition_f}</b> &nbsp;·&nbsp; Living: <b>{living_f}</b> &nbsp;·&nbsp; '
        f'Age: <b>{age_r[0]}–{age_r[1]}</b></div>', unsafe_allow_html=True)
    kpi_bar()

    c1, c2 = st.columns(2)
    with c1:
        fig = px.histogram(df, x='risk_score', nbins=28,
                           color_discrete_sequence=['#3B82F6'],
                           title='Risk Score Distribution')
        fig.update_traces(opacity=0.85, marker_line_width=0)
        fig.add_vline(x=df['risk_score'].mean(), line_dash='dash',
                      line_color='#EF4444', line_width=2,
                      annotation_text=f"  Mean {df['risk_score'].mean():.1f}",
                      annotation_font=dict(color='#EF4444', size=12))
        chart_wrap(fig)

    with c2:
        ac = df['alert_level'].value_counts().reset_index()
        ac.columns = ['Alert','Count']
        fig2 = px.pie(ac, values='Count', names='Alert',
                      color='Alert', color_discrete_map=CA,
                      hole=0.55, title='Alert Level Breakdown')
        fig2.update_traces(textposition='outside', textinfo='label+percent',
                           textfont=dict(size=12, color='#334155'),
                           pull=[0.03]*len(ac))
        fig2.update_layout(showlegend=False, paper_bgcolor='#FFFFFF',
                           title_font=dict(size=13, color='#0F172A'),
                           margin=dict(t=48, b=32, l=60, r=60))
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    c3, c4 = st.columns(2)
    with c3:
        cs = get_condition_summary(df)
        fig3 = px.bar(cs, x='primary_condition', y='mean_risk',
                      color='primary_condition', color_discrete_map=CC,
                      text='mean_risk', title='Mean Risk by Condition (H4)',
                      labels={'primary_condition':'Condition','mean_risk':'Mean Risk Score'})
        fig3.update_traces(texttemplate='%{text:.1f}', textposition='outside',
                           width=0.55, textfont=dict(size=12, color='#334155'))
        fig3.update_layout(showlegend=False)
        chart_wrap(fig3)

    with c4:
        al = get_age_living_summary(df)
        fig4 = px.bar(al, x='age_group', y='mean_risk', color='living_condition',
                      color_discrete_map=CL, barmode='group', text='mean_risk',
                      title='Risk by Age × Living Condition (H2, H3)',
                      labels={'age_group':'Age Group','mean_risk':'Mean Risk Score',
                              'living_condition':'Living'})
        fig4.update_traces(texttemplate='%{text:.1f}', textposition='outside',
                           width=0.35, textfont=dict(size=11, color='#334155'))
        chart_wrap(fig4)

    c5, c6 = st.columns(2)
    with c5:
        fig5 = px.box(df, x='primary_condition', y='risk_score',
                      color='primary_condition', color_discrete_map=CC,
                      title='Risk Distribution by Condition',
                      labels={'primary_condition':'Condition','risk_score':'Risk Score'},
                      points='outliers')
        fig5.update_layout(showlegend=False)
        chart_wrap(fig5)

    with c6:
        cs2 = get_condition_summary(df)
        fig6 = make_subplots(specs=[[{"secondary_y": True}]])
        fig6.add_trace(go.Bar(x=cs2['primary_condition'], y=cs2['mean_adherence'],
                               name='Adherence', marker_color='#3B82F6', opacity=0.85,
                               text=cs2['mean_adherence'].round(2), textposition='outside',
                               textfont=dict(size=11, color='#334155')), secondary_y=False)
        fig6.add_trace(go.Scatter(x=cs2['primary_condition'], y=cs2['mean_risk'],
                                   name='Risk Score', mode='lines+markers',
                                   line=dict(color='#EF4444', width=2.5),
                                   marker=dict(size=8, color='#EF4444')), secondary_y=True)
        fig6.update_layout(title='Adherence vs Risk by Condition (H4)', **CHART, height=320)
        fig6.update_yaxes(title_text="Adherence Rate", secondary_y=False,
                          range=[0, 1.2],
                          title_font=dict(size=12, color='#3B82F6'),
                          tickfont=dict(size=12, color='#3B82F6'))
        fig6.update_yaxes(title_text="Mean Risk Score", secondary_y=True,
                          range=[30, 65],
                          title_font=dict(size=12, color='#EF4444'),
                          tickfont=dict(size=12, color='#EF4444'))
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(fig6, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Heatmap
    st.markdown('<div class="sec-h">🗺️ Risk Heatmap — Age Group × Condition</div>',
                unsafe_allow_html=True)
    heat = (df.groupby(['age_group','primary_condition'])['risk_score']
              .mean().reset_index()
              .pivot(index='age_group', columns='primary_condition', values='risk_score'))
    fh = px.imshow(heat, text_auto='.1f', color_continuous_scale='RdYlGn_r',
                   title='Mean Risk Score Heatmap — Age Group × Condition',
                   labels={'color':'Risk', 'x':'Condition', 'y':'Age Group'})
    fh.update_traces(textfont=dict(size=16, color='#0F172A', family='Inter'))
    fh.update_layout(
        height=300, paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        title_font=dict(size=14, color='#0F172A', family='Inter'),
        font=dict(size=13, color='#1E293B', family='Inter'),
        margin=dict(t=52, b=60, l=80, r=120),
        xaxis=dict(tickfont=dict(size=13, color='#334155'),
                   title_font=dict(size=12, color='#475569'),
                   side='bottom'),
        yaxis=dict(tickfont=dict(size=13, color='#334155'),
                   title_font=dict(size=12, color='#475569')),
        coloraxis_colorbar=dict(
            tickfont=dict(color='#334155', size=12),
            title_font=dict(color='#475569', size=12)))
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.plotly_chart(fh, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: ALERTS
# ══════════════════════════════════════════════════════════
elif page == 'alerts':
    st.markdown('<div class="pg-title">🔴 Alerts & Actions</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">Patients requiring caregiver attention, sorted by priority</div>',
                unsafe_allow_html=True)
    kpi_bar()

    # Summary cards
    a1,a2,a3,a4 = st.columns(4)
    for col,lvl,clr,bg,brd in [
        (a1,'Immediate',    '#991B1B','#FEE2E2','#FCA5A5'),
        (a2,'High Priority','#92400E','#FEF3C7','#FCD34D'),
        (a3,'Monitor',      '#1E40AF','#DBEAFE','#93C5FD'),
        (a4,'Stable',       '#166534','#DCFCE7','#86EFAC')]:
        n = len(df[df['alert_level']==lvl])
        with col:
            st.markdown(f"""
            <div style="background:{bg};border-radius:16px;padding:20px;
                        text-align:center;border:1px solid {brd}">
              <div style="font-size:10px;font-weight:700;color:{clr};
                          text-transform:uppercase;letter-spacing:0.08em;
                          margin-bottom:6px">{lvl}</div>
              <div style="font-size:38px;font-weight:800;color:{clr};
                          line-height:1">{n}</div>
              <div style="font-size:11px;color:{clr};opacity:0.75;
                          margin-top:4px">patients</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
    st.markdown('<div class="sec-h">📋 Patient Alert Table</div>', unsafe_allow_html=True)

    sf1, sf2 = st.columns([3,1])
    with sf1:
        search = st.text_input("🔎  Search by Patient ID or Condition",
                               placeholder="e.g. P001 or cognitive")
    with sf2:
        show_stable = st.checkbox("Include Stable patients", value=False)

    alerts_df = get_alerts_table(df)
    if not show_stable:
        alerts_df = alerts_df[alerts_df['alert_level']!='Stable']
    if search:
        mask = (alerts_df['patient_id'].str.contains(search, case=False) |
                alerts_df['primary_condition'].str.contains(search, case=False))
        alerts_df = alerts_df[mask]

    def sty_al(v):
        m = {'Immediate':'background:#FEE2E2;color:#991B1B;font-weight:700',
             'High Priority':'background:#FEF3C7;color:#92400E;font-weight:700',
             'Monitor':'background:#DBEAFE;color:#1E40AF;font-weight:700',
             'Stable':'background:#DCFCE7;color:#166534;font-weight:700'}
        return m.get(v,'')
    def sty_rs(v):
        if isinstance(v,(int,float)):
            if v>60: return 'color:#991B1B;font-weight:700'
            if v>45: return 'color:#92400E'
        return 'color:#1E293B'
    def sty_ad(v):
        if isinstance(v,(int,float)):
            if v<0.60: return 'color:#991B1B;font-weight:700'
            if v<0.70: return 'color:#92400E'
        return 'color:#1E293B'

    styled = (alerts_df.style
              .applymap(sty_al, subset=['alert_level'])
              .applymap(sty_rs, subset=['risk_score'])
              .applymap(sty_ad, subset=['medication_adherence']))
    st.dataframe(styled, use_container_width=True, height=400)
    st.caption(f"Showing {len(alerts_df)} patients  ·  Use Patient Drill-Down tab for individual profiles")

    st.markdown('<div class="sec-h">📘 Alert Rule Justifications</div>',
                unsafe_allow_html=True)
    rules = [
        ("🔴 Immediate — Cognitive + Adherence < 0.60","#FEE2E2","#991B1B",
         "H4 showed cognitive patients average 0.53 adherence vs 0.74 overall. "
         "Risk-adherence correlation = −0.48. Non-adherence actively drives deterioration."),
        ("🔴 Immediate — Age 85+ Living Alone","#FEE2E2","#991B1B",
         "H3: 85+ alone patients reach mean risk 52.4 — highest cohort in the dataset. "
         "H2 confirmed isolation adds 8.3pts across ALL health metrics."),
        ("🟡 High Priority — 3+ Simultaneous Flags","#FEF3C7","#92400E",
         "H5: mean risk 40.4→48.8→57.0→63.9 as flags increase 1→2→3→4. "
         "Compounding is non-linear — 3 moderate risks exceed 1 severe one."),
        ("🔵 Monitor — 2 Simultaneous Flags","#DBEAFE","#1E40AF",
         "H5: 63.4% of 85+ patients carry 2+ flags. Early detection "
         "catches patients before they escalate to Immediate."),
    ]
    for title, bg, clr, body in rules:
        st.markdown(f"""
        <div class="rule-card" style="border-left:4px solid {clr}">
          <div style="font-size:13px;font-weight:700;color:{clr};margin-bottom:5px">{title}</div>
          <div style="font-size:12px;color:#475569;line-height:1.65">{body}</div>
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: PATIENT DRILL-DOWN
# ══════════════════════════════════════════════════════════
elif page == 'patient':
    st.markdown('<div class="pg-title">🔍 Patient Drill-Down</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">Full individual risk profile for any patient</div>',
                unsafe_allow_html=True)

    f1, f2, f3 = st.columns([1.4, 1.4, 3])
    with f1:
        jlvl = st.selectbox("Alert Level",
            ["All","Immediate","High Priority","Monitor","Stable"])
    with f2:
        jcnd = st.selectbox("Condition",
            ["All","cognitive","cardiac","mobility","diabetes"])

    fp = df.copy()
    if jlvl!="All": fp = fp[fp['alert_level']==jlvl]
    if jcnd!="All": fp = fp[fp['primary_condition']==jcnd]
    pids = sorted(fp['patient_id'].tolist())

    with f3:
        if not pids:
            st.warning("No patients match selected filters.")
            st.stop()
        imm = fp[fp['alert_level']=='Immediate']['patient_id'].tolist()
        def_i = pids.index(imm[0]) if imm else 0
        sel = st.selectbox("Select Patient ID", pids, index=def_i)

    p = df[df['patient_id']==sel].iloc[0]
    amap = {'Immediate':('#EF4444','#FEE2E2','#FCA5A5'),
            'High Priority':('#D97706','#FEF3C7','#FCD34D'),
            'Monitor':('#2563EB','#DBEAFE','#93C5FD'),
            'Stable':('#16A34A','#DCFCE7','#86EFAC')}
    ac, abg, abrd = amap.get(p['alert_level'],('#555','#F5F5F5','#DDD'))

    st.markdown(f"""
    <div class="pt-banner" style="border-left:5px solid {ac}">
      <div style="display:flex;justify-content:space-between;align-items:center">
        <div>
          <div class="pt-id">Patient {p['patient_id']}</div>
          <div class="pt-meta">
            Age {p['age']} &nbsp;·&nbsp; {p['living_condition']}
            &nbsp;·&nbsp; {str(p['primary_condition']).title()}
            &nbsp;·&nbsp; Group: {p['age_group']}
            &nbsp;·&nbsp; Active flags: {int(p['risk_flag_count'])}
          </div>
        </div>
        <div style="background:{abg};color:{ac};padding:8px 22px;
                    border-radius:24px;font-size:13px;font-weight:800;
                    border:1.5px solid {abrd}">
          {p['alert_level']}
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    # Metric pills
    mcols = st.columns(7)
    pills = [
        ("Risk Score", f"{p['risk_score']:.1f}",
         "#EF4444" if p['risk_score']>60 else "#F59E0B" if p['risk_score']>45 else "#22C55E"),
        ("Activity",   str(p['activity_score']),
         "#EF4444" if p['activity_score']<25 else "#22C55E"),
        ("Sleep Hrs",  str(p['sleep_hours']),
         "#EF4444" if p['sleep_hours']<4.5 else "#22C55E"),
        ("Adherence",  f"{p['medication_adherence']:.2f}",
         "#EF4444" if p['medication_adherence']<0.60 else "#22C55E"),
        ("Systolic BP",str(p['systolic_bp']),
         "#EF4444" if p['systolic_bp']>155 else "#22C55E"),
        ("Risk Flags", str(int(p['risk_flag_count'])),
         "#EF4444" if p['risk_flag_count']>=3 else "#F59E0B" if p['risk_flag_count']==2 else "#22C55E"),
        ("Falls/Month",str(int(p['falls_last_month'])),
         "#EF4444" if p['falls_last_month']>0 else "#22C55E"),
    ]
    for col,(lbl,val,clr) in zip(mcols,pills):
        with col:
            st.markdown(f"""
            <div class="m-pill">
              <span class="m-pill-lbl">{lbl}</span>
              <span class="m-pill-val" style="color:{clr}">{val}</span>
            </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # Radar + flags
    ch1, ch2 = st.columns(2)
    cohort = df[df['primary_condition']==p['primary_condition']]

    with ch1:
        mets = ['activity_score','sleep_hours','medication_adherence',
                'social_interaction_score','risk_score']
        lbls = ['Activity','Sleep','Adherence','Social','Risk']
        def nm(s,v): mn,mx=s.min(),s.max(); return (v-mn)/(mx-mn) if mx!=mn else 0.5
        pv=[nm(df[m],p[m]) for m in mets]; pv.append(pv[0])
        cv=[nm(df[m],cohort[m].mean()) for m in mets]; cv.append(cv[0])
        lbls2=lbls+[lbls[0]]
        fr=go.Figure()
        fr.add_trace(go.Scatterpolar(r=cv,theta=lbls2,fill='toself',
            name=f'{str(p["primary_condition"]).title()} avg',
            line=dict(color='#3B82F6',width=2),
            fillcolor='rgba(59,130,246,0.1)'))
        fr.add_trace(go.Scatterpolar(r=pv,theta=lbls2,fill='toself',
            name=f'Patient {p["patient_id"]}',
            line=dict(color='#EF4444',width=2),
            fillcolor='rgba(239,68,68,0.1)'))
        fr.update_layout(
            polar=dict(
                bgcolor='#FFFFFF',
                radialaxis=dict(visible=True, range=[0,1],
                    tickfont=dict(size=11, color='#64748B'),
                    gridcolor='#E2E8F0', tickcolor='#CBD5E1'),
                angularaxis=dict(
                    tickfont=dict(size=12, color='#334155', family='Inter'),
                    gridcolor='#E2E8F0')),
            showlegend=True, height=320,
            paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
            font=dict(family='Inter', size=12, color='#334155'),
            margin=dict(t=40, b=20, l=40, r=40),
            legend=dict(font=dict(size=12, color='#334155', family='Inter'),
                        bgcolor='rgba(255,255,255,0.9)',
                        borderwidth=1, bordercolor='#E2E8F0'),
            title=dict(text=f"vs {str(p['primary_condition']).title()} Cohort",
                       font=dict(size=13, color='#0F172A', family='Inter')))
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(fr, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with ch2:
        fnames=['Low Activity','Poor Sleep','Low Adherence','High BP','Recent Fall']
        fcols2=['flag_low_activity','flag_poor_sleep','flag_low_adherence',
                'flag_high_bp','flag_fall']
        fvals=[int(p[fc]) for fc in fcols2]
        fclrs=['#EF4444' if v==1 else '#22C55E' for v in fvals]
        ftxt=['🚨 Flagged' if v==1 else '✓ Clear' for v in fvals]
        ff=go.Figure(go.Bar(x=fnames,y=fvals,marker_color=fclrs,
                             text=ftxt,textposition='outside',
                             textfont=dict(size=11,color='#334155')))
        ff.update_layout(
            title=dict(text=f"Risk Flag Status — {sel}",
                       font=dict(size=13,color='#0F172A')),
            plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
            font=dict(family='Inter', size=13, color='#1E293B'),
            margin=dict(t=52, b=36, l=20, r=20),
            hoverlabel=dict(bgcolor='#1E293B', font_size=13,
                            font_family='Inter', bordercolor='#334155'),
            xaxis=dict(showgrid=False, linecolor='#CBD5E1', zeroline=False,
                       tickfont=dict(size=12, color='#334155')),
            height=320)
        ff.update_yaxes(tickvals=[0,1], ticktext=['Clear','Flagged'],
                        range=[0,1.55], gridcolor='#F1F5F9',
                        tickfont=dict(size=12, color='#334155'))
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        st.plotly_chart(ff, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Population comparison
    st.markdown('<div class="sec-h">📊 Patient vs Full Population</div>',
                unsafe_allow_html=True)
    cp1,cp2,cp3 = st.columns(3)
    for col,title,metric,pval,clr in [
        (cp1,"Risk Score","risk_score",p['risk_score'],"#EF4444"),
        (cp2,"Medication Adherence","medication_adherence",p['medication_adherence'],"#3B82F6"),
        (cp3,"Activity Score","activity_score",p['activity_score'],"#22C55E")]:
        with col:
            pop_mean = df[metric].mean()
            diff = pval - pop_mean
            diff_s = f"+{diff:.2f}" if diff>=0 else f"{diff:.2f}"
            diff_c = ("#EF4444" if (metric=='risk_score' and diff>0) or
                      (metric!='risk_score' and diff<0) else "#22C55E")
            fc=go.Figure()
            fc.add_trace(go.Histogram(x=df[metric],nbinsx=20,name='Population',
                                       marker_color='#E2E8F0',opacity=0.9,
                                       marker_line_width=0))
            fc.add_vline(x=pval,line_color=clr,line_width=2.5,
                         annotation_text=f"Patient: {pval:.2f}",
                         annotation_font=dict(color=clr,size=11))
            fc.add_vline(x=pop_mean,line_color='#94A3B8',line_width=1.5,
                         line_dash='dash',
                         annotation_text=f"Mean: {pop_mean:.2f}",
                         annotation_font=dict(color='#94A3B8',size=10))
            fc.update_layout(
                plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
                font=dict(family='Inter', size=12, color='#334155'),
                margin=dict(t=48, b=28, l=20, r=20),
                height=230,
                xaxis=dict(showgrid=False, linecolor='#CBD5E1', zeroline=False,
                           tickfont=dict(size=11, color='#334155')),
                yaxis=dict(gridcolor='#E2E8F0', linecolor='#CBD5E1',
                           tickfont=dict(size=11, color='#334155')),
                hoverlabel=dict(bgcolor='#1E293B', font_size=12,
                                font_color='#FFFFFF', font_family='Inter'),
                legend=dict(font=dict(size=11, color='#334155')),
                title=dict(
                    text=f'{title}  ({diff_s} vs mean)',
                    font=dict(size=12, color='#0F172A', family='Inter')))
            st.markdown('<div class="chart-card">', unsafe_allow_html=True)
            st.plotly_chart(fc, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # Action box
    st.markdown('<div class="sec-h">✅ Recommended Caregiver Action</div>',
                unsafe_allow_html=True)
    cog_n=(f"Cognitive impairment with adherence {p['medication_adherence']:.2f} "
           f"(threshold 0.60) — medication review required. "
           if p['primary_condition']=='cognitive' and p['medication_adherence']<0.60 else "")
    age_n=(f"Age {p['age']} living alone — priority check-in required. "
           if p['age']>=85 and p['living_condition']=='Alone' else "")
    acts={
        'Immediate':    ("#FEE2E2","#991B1B","🔴 Immediate Intervention Required",
                         f"{cog_n}{age_n}Risk score {p['risk_score']:.1f}. "
                         f"{int(p['risk_flag_count'])} active risk flags."),
        'High Priority':("#FEF3C7","#92400E","🟡 Schedule Review Within 48 Hours",
                         f"{int(p['risk_flag_count'])} simultaneous risk flags. "
                         f"Risk score {p['risk_score']:.1f}. "
                         f"Adherence {p['medication_adherence']:.2f}."),
        'Monitor':      ("#DBEAFE","#1E40AF","🔵 Increase Check-in Frequency",
                         f"2 active risk flags — move to bi-weekly check-ins. "
                         f"Monitor adherence ({p['medication_adherence']:.2f}) "
                         f"and activity ({p['activity_score']})."),
        'Stable':       ("#DCFCE7","#166534","🟢 Routine Monitoring",
                         f"No active flags. Risk {p['risk_score']:.1f} is normal. "
                         f"Continue standard weekly schedule."),
    }
    bg,clr,title,body=acts[p['alert_level']]
    st.markdown(f"""
    <div style="background:{bg};border-radius:14px;padding:18px 22px;
                border-left:5px solid {clr};border:1px solid {clr}33">
      <div style="font-size:14px;font-weight:700;color:{clr};margin-bottom:6px">{title}</div>
      <div style="font-size:13px;color:#334155;line-height:1.7">{body}</div>
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════
# PAGE: SEGMENT ANALYSIS
# ══════════════════════════════════════════════════════════
elif page == 'segments':
    st.markdown('<div class="pg-title">📈 Segment Analysis</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">Deep breakdowns by condition, age, flags, and behavioral patterns</div>',
                unsafe_allow_html=True)
    kpi_bar()

    sa,sb = st.columns(2)
    with sa:
        fig_sc=px.scatter(df,x='medication_adherence',y='risk_score',
            color='primary_condition',size='risk_flag_count',size_max=14,
            color_discrete_map=CC,
            hover_data=['patient_id','age','living_condition','alert_level'],
            title='Adherence vs Risk — All Patients (H4)',
            labels={'medication_adherence':'Medication Adherence','risk_score':'Risk Score'})
        z=np.polyfit(df['medication_adherence'],df['risk_score'],1)
        xr=np.linspace(df['medication_adherence'].min(),df['medication_adherence'].max(),100)
        fig_sc.add_trace(go.Scatter(x=xr,y=np.poly1d(z)(xr),mode='lines',
            name='Trend',line=dict(color='#0F172A',dash='dash',width=1.5)))
        corr=df['medication_adherence'].corr(df['risk_score'])
        fig_sc.add_annotation(x=0.93,y=0.93,xref='paper',yref='paper',
            text=f"r = {corr:.2f}",showarrow=False,
            font=dict(size=12,color='#1E293B'),
            bgcolor='#F8FAFC',bordercolor='#E2E8F0',borderwidth=1,
            borderpad=6)
        chart_wrap(fig_sc, 360)

    with sb:
        fd=get_flag_distribution(df)
        fig_fd=px.bar(fd,x='risk_flag_count',y='patient_count',
            color='mean_risk',color_continuous_scale='RdYlGn_r',
            text='patient_count',title='Risk Flag Distribution (H5)',
            labels={'risk_flag_count':'Simultaneous Flags',
                    'patient_count':'Patients','mean_risk':'Mean Risk'})
        fig_fd.update_traces(textposition='outside',width=0.55,
                              textfont=dict(size=12,color='#334155'))
        for _,row in fd.iterrows():
            fig_fd.add_annotation(x=row['risk_flag_count'],
                y=row['patient_count']+0.5,
                text=f"μ={row['mean_risk']:.0f}",
                showarrow=False,yshift=16,
                font=dict(size=9,color='#64748B'))
        fig_fd.update_layout(coloraxis_showscale=False)
        chart_wrap(fig_fd, 360)

    comp=get_compound_risk_summary(df)
    order=['Both Good','Low Activity Only','Poor Sleep Only','Both Poor']
    comp['compound_risk_group']=pd.Categorical(
        comp['compound_risk_group'],categories=order,ordered=True)
    comp=comp.sort_values('compound_risk_group')
    pal={'Both Good':'#22C55E','Low Activity Only':'#3B82F6',
         'Poor Sleep Only':'#F59E0B','Both Poor':'#EF4444'}
    fig_cg=px.bar(comp,x='compound_risk_group',y='mean_risk',
        color='compound_risk_group',color_discrete_map=pal,
        text='mean_risk',title='Activity + Sleep Compound Risk Groups (H1)',
        labels={'compound_risk_group':'Group','mean_risk':'Mean Risk Score'})
    fig_cg.update_traces(texttemplate='%{text:.1f}',textposition='outside',
                          width=0.5,textfont=dict(size=13,color='#334155'))
    fig_cg.update_layout(showlegend=False)
    chart_wrap(fig_cg, 300)

    sc1,sc2=st.columns(2)
    with sc1:
        fig_ss=px.scatter(df,x='social_interaction_score',y='risk_score',
            color='living_condition',color_discrete_map=CL,
            hover_data=['patient_id','age','primary_condition'],
            title='Social Interaction vs Risk Score',
            labels={'social_interaction_score':'Social Score','risk_score':'Risk Score'})
        chart_wrap(fig_ss, 300)
    with sc2:
        fig_ab=px.scatter(df,x='activity_score',y='sleep_hours',
            color='risk_level',size='risk_score',
            color_discrete_map={'Low':'#22C55E','Medium':'#F59E0B','High':'#EF4444'},
            hover_data=['patient_id','primary_condition','alert_level'],
            title='Activity vs Sleep — Colored by Risk Level',
            labels={'activity_score':'Activity Score','sleep_hours':'Sleep Hours'})
        chart_wrap(fig_ab, 300)

# ══════════════════════════════════════════════════════════
# PAGE: EDA CONNECTION
# ══════════════════════════════════════════════════════════
elif page == 'eda':
    st.markdown('<div class="pg-title">🔬 EDA Connection</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-sub">How every feature in this dashboard was derived from Project 1 findings</div>',
                unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    Every alert rule, KPI threshold, and chart in this system was derived from
    statistically tested hypotheses in the <b>Elderly Health Risk EDA (Project 1)</b>.
    This is not an arbitrary dashboard — it is a <b>data-driven monitoring system</b>
    where analysis directly informs product decisions.
    </div>""", unsafe_allow_html=True)

    findings=[
        ("H1","#22C55E","#F0FDF4","#BBF7D0",
         "Low Activity + Poor Sleep Compound Risk",
         "Both Poor group: mean risk 54.6 vs Both Good: 36.1 — an 18.5pt gap confirming non-additive compounding.",
         "Compound risk group tracked in Segment Analysis. Both Poor patients counted in Danger Zone KPI."),
        ("H2","#EF4444","#FEF2F2","#FECACA",
         "Living Alone Increases Risk Across All Metrics",
         "Living alone adds +8.3pts risk. Activity −10.43, social −3.13, adherence −0.10 — every metric worse.",
         "Living condition sidebar filter. Age × Living Condition chart. Isolation weighted in alert rules."),
        ("H3","#EF4444","#FEF2F2","#FECACA",
         "85+ Living Alone is the Highest Risk Cohort",
         "85+ alone patients reach mean risk 52.4 — highest of any age × living segment in the dataset.",
         "Direct Immediate rule: age ≥ 85 AND living alone → flagged regardless of other metrics."),
        ("H4","#F59E0B","#FFFBEB","#FDE68A",
         "Cognitive Patients: Lowest Adherence, Highest Risk",
         "Cognitive adherence 0.53 vs 0.74 average. Risk-adherence correlation −0.48.",
         "Direct Immediate rule: cognitive + adherence < 0.60. Adherence KPI benchmarked to 0.69 baseline."),
        ("H5","#3B82F6","#EFF6FF","#BFDBFE",
         "2+ Simultaneous Flags = Danger Zone",
         "63.4% of 85+ carry 2+ flags. Mean risk: 1 flag=40.4 → 2=48.8 → 3=57.0 → 4=63.9.",
         "Risk flag count per patient: 2→Monitor, 3+→High Priority. Danger Zone KPI card."),
    ]
    for hyp,clr,bg,brd,title,finding,impl in findings:
        st.markdown(f"""
        <div class="eda-card" style="border-left:5px solid {clr}">
          <div style="display:flex;gap:14px;align-items:flex-start">
            <div style="background:{bg};color:{clr};border:1.5px solid {brd};
                        border-radius:8px;padding:5px 12px;font-size:12px;
                        font-weight:800;white-space:nowrap;margin-top:2px;
                        letter-spacing:0.03em">{hyp}</div>
            <div style="flex:1">
              <div style="font-size:14px;font-weight:700;color:#0F172A;
                          margin-bottom:6px">{title}</div>
              <div style="font-size:12px;color:#475569;line-height:1.65;margin-bottom:5px">
                <span style="font-weight:600;color:#1E293B">EDA Finding:</span> {finding}</div>
              <div style="font-size:12px;color:#2563EB;line-height:1.65">
                <span style="font-weight:600">Dashboard:</span> {impl}</div>
            </div>
          </div>
        </div>""", unsafe_allow_html=True)