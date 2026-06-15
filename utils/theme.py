"""
ApexF1 AI - Shared Theme
Deep Space Black / F1 Red / Premium Card UI
"""

import streamlit as st

PRIMARY_RED   = "#E10600"
BG_DARK       = "#0B0D12"
CARD_DARK     = "#161A22"
BORDER_DARK   = "#1F2430"
ACCENT_GOLD   = "#FFD700"
LIGHT_GREY    = "#8E8E93"
WHITE         = "#FFFFFF"

TEAM_COLORS = {
    "Red Bull":  "#3671C6",
    "McLaren":   "#FF8000",
    "Ferrari":   "#E10600",
    "Mercedes":  "#00D2BE",
    "Aston Martin": "#006F62",
    "Alpine":    "#FF87BC",
    "Williams":  "#64C4FF",
    "Haas":      "#B6BABD",
    "Sauber":    "#52E252",
    "RB":        "#6692FF",
}

TEAM_EMOJI = {
    "Red Bull":  "🔵",
    "McLaren":   "🟠",
    "Ferrari":   "🔴",
    "Mercedes":  "🩵",
    "Aston Martin": "🟢",
    "Alpine":    "🩷",
    "Williams":  "🩵",
    "Haas":      "⚪",
    "Sauber":    "🟢",
    "RB":        "🔷",
}

PLOTLY_TEMPLATE = "plotly_dark"


def inject_css():
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Titillium+Web:wght@300;400;600;700;900&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Titillium Web', 'Segoe UI', sans-serif;
    }}
    .stApp {{
        background-color: {BG_DARK};
        color: {WHITE};
    }}
    /* Sidebar */
    [data-testid="stSidebar"] {{
        background-color: {CARD_DARK};
        border-right: 2px solid {PRIMARY_RED};
    }}
    /* Metrics */
    [data-testid="stMetricValue"] {{
        color: {PRIMARY_RED};
        font-weight: 700;
        font-size: 1.6rem !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {LIGHT_GREY};
        font-size: 0.78rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    [data-testid="stMetric"] {{
        background-color: {CARD_DARK};
        border: 1px solid {BORDER_DARK};
        border-top: 3px solid {PRIMARY_RED};
        border-radius: 10px;
        padding: 16px 12px;
    }}
    /* Buttons */
    .stButton button {{
        background-color: {PRIMARY_RED};
        color: {WHITE};
        border: none;
        border-radius: 6px;
        font-weight: 700;
        letter-spacing: 0.5px;
        padding: 10px 20px;
    }}
    .stButton button:hover {{
        background-color: #ff1e17;
        transform: translateY(-1px);
    }}
    /* Tabs */
    .stTabs [data-baseweb="tab"] {{
        color: {LIGHT_GREY};
        font-weight: 600;
    }}
    .stTabs [aria-selected="true"] {{
        color: {WHITE} !important;
        border-bottom-color: {PRIMARY_RED} !important;
    }}
    /* Selectbox */
    .stSelectbox label, .stRadio label, .stMultiSelect label, .stSlider label {{
        color: {LIGHT_GREY} !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }}
    /* DataFrames */
    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER_DARK};
        border-radius: 8px;
    }}
    /* Divider */
    hr {{
        border-color: {BORDER_DARK} !important;
        margin: 24px 0;
    }}
    /* Custom classes */
    .apex-hero {{
        background: linear-gradient(135deg, {CARD_DARK} 0%, #0d1117 100%);
        border: 1px solid {BORDER_DARK};
        border-left: 4px solid {PRIMARY_RED};
        border-radius: 12px;
        padding: 28px 32px;
        margin-bottom: 24px;
    }}
    .apex-card {{
        background-color: {CARD_DARK};
        border: 1px solid {BORDER_DARK};
        border-radius: 10px;
        padding: 20px;
        height: 100%;
    }}
    .apex-standing-card {{
        background-color: {CARD_DARK};
        border: 1px solid {BORDER_DARK};
        border-radius: 10px;
        padding: 16px 20px;
        margin-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 16px;
    }}
    .apex-standing-p1 {{ border-left: 4px solid {ACCENT_GOLD}; }}
    .apex-standing-p2 {{ border-left: 4px solid #C0C0C0; }}
    .apex-standing-p3 {{ border-left: 4px solid #CD7F32; }}
    .apex-standing-rest {{ border-left: 4px solid {BORDER_DARK}; }}
    .apex-insight {{
        background-color: {CARD_DARK};
        border-left: 4px solid {PRIMARY_RED};
        padding: 14px 18px;
        border-radius: 6px;
        margin: 8px 0;
        font-size: 0.95rem;
        line-height: 1.6;
    }}
    .apex-prediction-card {{
        background: linear-gradient(135deg, {CARD_DARK}, #0d1117);
        border: 1px solid {PRIMARY_RED};
        border-radius: 12px;
        padding: 22px;
        text-align: center;
    }}
    .apex-section-label {{
        color: {LIGHT_GREY};
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 4px;
    }}
    .apex-quick-fact {{
        background-color: {CARD_DARK};
        border: 1px solid {BORDER_DARK};
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }}
    </style>
    """, unsafe_allow_html=True)


def insight_box(text):
    st.markdown(f"<div class='apex-insight'>🏁 <b>Insight:</b> {text}</div>",
                unsafe_allow_html=True)


def section_label(text):
    st.markdown(f"<p class='apex-section-label'>{text}</p>", unsafe_allow_html=True)


def team_color(team_name, default=PRIMARY_RED):
    return TEAM_COLORS.get(team_name, default)


def team_emoji(team_name, default="🏎️"):
    return TEAM_EMOJI.get(team_name, default)

def page_header(title, subtitle=""):
    st.markdown(
        f"""
        <div class="apex-hero">
            <h1 style="margin-bottom:0;color:white;">
                {title}
            </h1>
            <p style="color:#8E8E93;margin-top:8px;">
                {subtitle}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
