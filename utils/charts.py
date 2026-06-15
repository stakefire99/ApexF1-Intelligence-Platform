"""
ApexF1 AI - Chart Utilities
Reusable Plotly chart builders styled for the Carbon Black / Red theme.
"""

import plotly.graph_objects as go
import plotly.express as px
from utils.theme import PLOTLY_TEMPLATE, PRIMARY_RED, team_color


def bar_chart(df, x, y, title=None, color=None, orientation="v"):
    fig = px.bar(
        df, x=x, y=y, title=title, color=color, orientation=orientation,
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=[PRIMARY_RED, "#FF8000", "#1E41FF", "#00D2BE", "#FFD500"],
    )
    fig.update_layout(
        plot_bgcolor="#1A1A1D", paper_bgcolor="#1A1A1D",
        font_color="white", title_font_size=18,
    )
    return fig


def radar_chart(categories, values_a, values_b, name_a, name_b):
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_a, theta=categories, fill="toself", name=name_a,
        line_color=PRIMARY_RED,
    ))
    fig.add_trace(go.Scatterpolar(
        r=values_b, theta=categories, fill="toself", name=name_b,
        line_color="#1E41FF",
    ))
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        paper_bgcolor="#1A1A1D", font_color="white",
        showlegend=True,
    )
    return fig


def trend_line(df, x, y, color=None, title=None, markers=True):
    fig = px.line(
        df, x=x, y=y, color=color, title=title, markers=markers,
        template=PLOTLY_TEMPLATE,
        color_discrete_sequence=[PRIMARY_RED, "#1E41FF", "#FF8000", "#00D2BE", "#FFD500"],
    )
    fig.update_layout(
        plot_bgcolor="#1A1A1D", paper_bgcolor="#1A1A1D",
        font_color="white", title_font_size=18,
    )
    return fig


def probability_chart(labels, probabilities, title="Win Probability"):
    colors = [PRIMARY_RED, "#1E41FF", "#FF8000", "#00D2BE", "#FFD500", "#8E8E93"]
    fig = go.Figure(go.Bar(
        x=probabilities, y=labels, orientation="h",
        marker_color=colors[: len(labels)],
        text=[f"{p:.1f}%" for p in probabilities],
        textposition="outside",
    ))
    fig.update_layout(
        title=title, template=PLOTLY_TEMPLATE,
        plot_bgcolor="#1A1A1D", paper_bgcolor="#1A1A1D",
        font_color="white", xaxis_title="Probability (%)",
        yaxis=dict(autorange="reversed"),
    )
    return fig


def heatmap(df, title=None):
    fig = px.imshow(
        df, text_auto=True, aspect="auto", title=title,
        color_continuous_scale=["#1A1A1D", "#E10600"],
        template=PLOTLY_TEMPLATE,
    )
    fig.update_layout(
        plot_bgcolor="#1A1A1D", paper_bgcolor="#1A1A1D", font_color="white",
    )
    return fig


def scatter_grid_vs_finish(df, title="Starting Grid vs Finishing Position"):
    fig = px.scatter(
        df, x="grid", y="positionOrder", color="constructor_name" if "constructor_name" in df else None,
        title=title, template=PLOTLY_TEMPLATE, opacity=0.6,
        color_discrete_sequence=[PRIMARY_RED, "#1E41FF", "#FF8000", "#00D2BE"],
    )
    fig.add_shape(
        type="line", x0=1, y0=1, x1=20, y1=20,
        line=dict(color="white", dash="dash"),
    )
    fig.update_layout(
        plot_bgcolor="#1A1A1D", paper_bgcolor="#1A1A1D",
        font_color="white", xaxis_title="Grid Position",
        yaxis_title="Finishing Position",
    )
    return fig
