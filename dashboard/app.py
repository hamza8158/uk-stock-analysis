"""
app.py
Interactive UK Stock Market Dashboard built with Plotly Dash.
Run with: python3 dashboard/app.py
Then open: http://127.0.0.1:8050
"""

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from dash import Dash, dcc, html, Input, Output
import os, sys

# ── Load data ──────────────────────────────────────────────────────────────────
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
df = pd.read_csv("data/stock_data.csv", parse_dates=["date"])

sectors  = sorted(df["sector"].unique())
tickers  = sorted(df["ticker"].unique())
years    = sorted(df["year"].unique())

# ── Colour map ─────────────────────────────────────────────────────────────────
SECTOR_COLORS = {
    "Finance":    "#00d4ff",
    "Energy":     "#f7971e",
    "Healthcare": "#a8ff78",
    "Technology": "#c471ed",
    "Consumer":   "#ff6b6b",
    "Mining":     "#f9ca24",
    "Telecom":    "#12c2e9",
}

# ── App layout ─────────────────────────────────────────────────────────────────
app = Dash(__name__)
app.title = "UK Stock Market Dashboard"

app.layout = html.Div(style={"backgroundColor": "#0a0e1a", "minHeight": "100vh",
                              "fontFamily": "Segoe UI, sans-serif", "color": "#e0e0e0",
                              "padding": "24px"}, children=[

    # ── Header ─────────────────────────────────────────────────────────────────
    html.Div([
        html.H1("📈 UK Stock Market Analysis Dashboard",
                style={"color": "#00d4ff", "fontSize": "1.8rem",
                       "marginBottom": "4px", "letterSpacing": "1px"}),
        html.P("FTSE 100 Performance Analysis 2020–2024 | Hamza Khan",
               style={"color": "#888", "fontSize": "0.9rem", "marginTop": "0"}),
    ], style={"marginBottom": "24px", "borderBottom": "1px solid #1e2a3a",
              "paddingBottom": "16px"}),

    # ── KPI Cards ──────────────────────────────────────────────────────────────
    html.Div(id="kpi-cards", style={"display": "flex", "gap": "16px",
                                     "marginBottom": "24px", "flexWrap": "wrap"}),

    # ── Filters ────────────────────────────────────────────────────────────────
    html.Div([
        html.Div([
            html.Label("Sector", style={"color": "#aaa", "fontSize": "0.8rem",
                                         "textTransform": "uppercase", "letterSpacing": "1px"}),
            dcc.Dropdown(
                id="sector-filter",
                options=[{"label": "All Sectors", "value": "ALL"}] +
                        [{"label": s, "value": s} for s in sectors],
                value="ALL", clearable=False,
                style={"backgroundColor": "#111827", "color": "#000", "border": "1px solid #1e2a3a"}
            ),
        ], style={"flex": "1", "minWidth": "180px"}),

        html.Div([
            html.Label("Stock", style={"color": "#aaa", "fontSize": "0.8rem",
                                        "textTransform": "uppercase", "letterSpacing": "1px"}),
            dcc.Dropdown(
                id="ticker-filter",
                options=[{"label": t, "value": t} for t in tickers],
                value=["BP", "AstraZeneca", "Halma"],
                multi=True,
                style={"backgroundColor": "#111827", "color": "#000", "border": "1px solid #1e2a3a"}
            ),
        ], style={"flex": "2", "minWidth": "250px"}),

        html.Div([
            html.Label("Year Range", style={"color": "#aaa", "fontSize": "0.8rem",
                                             "textTransform": "uppercase", "letterSpacing": "1px"}),
            dcc.RangeSlider(
                id="year-slider",
                min=2020, max=2024, step=1,
                marks={int(y): str(y) for y in years},
                value=[2020, 2024],
                tooltip={"placement": "bottom"}
            ),
        ], style={"flex": "2", "minWidth": "250px"}),
    ], style={"display": "flex", "gap": "20px", "marginBottom": "24px",
              "backgroundColor": "#111827", "padding": "20px",
              "borderRadius": "12px", "border": "1px solid #1e2a3a",
              "alignItems": "flex-end", "flexWrap": "wrap"}),

    # ── Row 1: Price trend + Sector returns ───────────────────────────────────
    html.Div([
        html.Div([
            html.H3("Normalised Price Performance", style={"color": "#00d4ff",
                    "fontSize": "0.95rem", "marginBottom": "8px"}),
            dcc.Graph(id="price-chart", style={"height": "350px"}),
        ], style={"flex": "2", "backgroundColor": "#111827", "padding": "16px",
                  "borderRadius": "12px", "border": "1px solid #1e2a3a"}),

        html.Div([
            html.H3("Sector Total Returns", style={"color": "#00d4ff",
                    "fontSize": "0.95rem", "marginBottom": "8px"}),
            dcc.Graph(id="sector-bar", style={"height": "350px"}),
        ], style={"flex": "1", "backgroundColor": "#111827", "padding": "16px",
                  "borderRadius": "12px", "border": "1px solid #1e2a3a"}),
    ], style={"display": "flex", "gap": "16px", "marginBottom": "16px", "flexWrap": "wrap"}),

    # ── Row 2: Heatmap + Volatility scatter ───────────────────────────────────
    html.Div([
        html.Div([
            html.H3("Annual Sector Returns Heatmap", style={"color": "#00d4ff",
                    "fontSize": "0.95rem", "marginBottom": "8px"}),
            dcc.Graph(id="heatmap", style={"height": "320px"}),
        ], style={"flex": "1", "backgroundColor": "#111827", "padding": "16px",
                  "borderRadius": "12px", "border": "1px solid #1e2a3a"}),

        html.Div([
            html.H3("Risk vs Return", style={"color": "#00d4ff",
                    "fontSize": "0.95rem", "marginBottom": "8px"}),
            dcc.Graph(id="scatter", style={"height": "320px"}),
        ], style={"flex": "1", "backgroundColor": "#111827", "padding": "16px",
                  "borderRadius": "12px", "border": "1px solid #1e2a3a"}),
    ], style={"display": "flex", "gap": "16px", "marginBottom": "16px", "flexWrap": "wrap"}),

    # ── Row 3: Candlestick + Volume ───────────────────────────────────────────
    html.Div([
        html.H3("Candlestick Chart", style={"color": "#00d4ff",
                "fontSize": "0.95rem", "marginBottom": "8px"}),
        html.Div([
            html.Label("Select Single Stock:", style={"color": "#aaa", "fontSize": "0.8rem"}),
            dcc.Dropdown(
                id="candle-ticker",
                options=[{"label": t, "value": t} for t in tickers],
                value="AstraZeneca", clearable=False,
                style={"backgroundColor": "#111827", "color": "#000",
                       "border": "1px solid #1e2a3a", "width": "250px"}
            ),
        ], style={"marginBottom": "8px"}),
        dcc.Graph(id="candlestick", style={"height": "380px"}),
    ], style={"backgroundColor": "#111827", "padding": "16px",
              "borderRadius": "12px", "border": "1px solid #1e2a3a",
              "marginBottom": "16px"}),

    # ── Footer ─────────────────────────────────────────────────────────────────
    html.P("⚠️ This dashboard uses synthetic data modelled on FTSE 100 patterns. "
           "For portfolio demonstration purposes only.",
           style={"color": "#555", "fontSize": "0.78rem", "textAlign": "center",
                  "marginTop": "8px"}),
])


# ══════════════════════════════════════════════════════════════════════════════
# CALLBACKS
# ══════════════════════════════════════════════════════════════════════════════

DARK_LAYOUT = dict(
    paper_bgcolor="#111827", plot_bgcolor="#0f1117",
    font=dict(color="#ccc", family="monospace"),
    xaxis=dict(gridcolor="#1e2130", showgrid=True),
    yaxis=dict(gridcolor="#1e2130", showgrid=True),
    margin=dict(l=40, r=20, t=20, b=40),
)


def filter_df(sector, year_range):
    filtered = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]
    if sector != "ALL":
        filtered = filtered[filtered["sector"] == sector]
    return filtered


# KPI Cards
@app.callback(Output("kpi-cards", "children"),
              Input("sector-filter", "value"),
              Input("year-slider", "value"))
def update_kpis(sector, year_range):
    filtered = filter_df(sector, year_range)
    avg_return   = filtered["daily_return"].mean()
    total_return = filtered["daily_return"].sum()
    avg_vol      = filtered["volatility_20d"].mean()
    best_stock   = filtered.groupby("ticker")["daily_return"].sum().idxmax()

    cards = [
        ("Avg Daily Return", f"{avg_return:.4f}%", "#00d4ff"),
        ("Total Return",     f"{total_return:.0f}%", "#a8ff78"),
        ("Avg Volatility",   f"{avg_vol:.3f}%", "#f7971e"),
        ("Best Performer",   best_stock, "#c471ed"),
    ]
    return [
        html.Div([
            html.P(label, style={"color": "#888", "fontSize": "0.75rem",
                                  "textTransform": "uppercase", "margin": "0"}),
            html.H3(value, style={"color": color, "fontSize": "1.4rem", "margin": "4px 0 0 0"}),
        ], style={"backgroundColor": "#111827", "padding": "16px 20px",
                  "borderRadius": "10px", "border": f"1px solid {color}33",
                  "flex": "1", "minWidth": "140px"})
        for label, value, color in cards
    ]


# Price trend
@app.callback(Output("price-chart", "figure"),
              Input("ticker-filter", "value"),
              Input("year-slider", "value"))
def update_price_chart(tickers_sel, year_range):
    fig = go.Figure()
    if not tickers_sel:
        return fig
    for ticker in tickers_sel:
        sub = df[(df["ticker"] == ticker) &
                 (df["year"] >= year_range[0]) &
                 (df["year"] <= year_range[1])].sort_values("date")
        if len(sub) == 0:
            continue
        norm = sub["close"] / sub["close"].iloc[0] * 100
        sector = sub["sector"].iloc[0]
        fig.add_trace(go.Scatter(x=sub["date"], y=norm, name=ticker,
                                 line=dict(color=SECTOR_COLORS.get(sector, "#00d4ff"), width=2)))
    fig.add_hline(y=100, line_dash="dash", line_color="#555", line_width=1)
    fig.update_layout(**DARK_LAYOUT, showlegend=True,
                      legend=dict(bgcolor="#111827", bordercolor="#333"))
    fig.update_yaxes(title_text="Normalised Price (Base=100)")
    return fig


# Sector bar
@app.callback(Output("sector-bar", "figure"),
              Input("year-slider", "value"))
def update_sector_bar(year_range):
    filtered = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]
    sector_ret = filtered.groupby("sector")["daily_return"].sum().sort_values()
    colors = ["#ff6b6b" if v < 0 else "#00d4ff" for v in sector_ret.values]
    fig = go.Figure(go.Bar(x=sector_ret.values, y=sector_ret.index,
                            orientation="h", marker_color=colors,
                            text=[f"{v:.0f}%" for v in sector_ret.values],
                            textposition="outside"))
    fig.update_layout(**DARK_LAYOUT)
    fig.update_xaxes(title_text="Total Return (%)")
    return fig


# Heatmap
@app.callback(Output("heatmap", "figure"),
              Input("sector-filter", "value"))
def update_heatmap(_):
    pivot = df.groupby(["year","sector"])["daily_return"].sum().unstack().fillna(0)
    fig = go.Figure(go.Heatmap(
        z=pivot.values.T,
        x=[str(y) for y in pivot.index],
        y=pivot.columns.tolist(),
        colorscale="RdYlGn",
        text=[[f"{v:.0f}%" for v in row] for row in pivot.values.T],
        texttemplate="%{text}",
        showscale=True,
    ))
    fig.update_layout(**DARK_LAYOUT)
    return fig


# Scatter
@app.callback(Output("scatter", "figure"),
              Input("year-slider", "value"))
def update_scatter(year_range):
    filtered = df[(df["year"] >= year_range[0]) & (df["year"] <= year_range[1])]
    stats = filtered.groupby(["ticker","sector"]).agg(
        avg_vol=("volatility_20d","mean"),
        total_ret=("daily_return","sum")
    ).reset_index().dropna()
    fig = go.Figure()
    for sec in stats["sector"].unique():
        sub = stats[stats["sector"] == sec]
        fig.add_trace(go.Scatter(
            x=sub["avg_vol"], y=sub["total_ret"],
            mode="markers+text",
            name=sec,
            text=sub["ticker"],
            textposition="top center",
            textfont=dict(size=8, color="#ccc"),
            marker=dict(size=10, color=SECTOR_COLORS.get(sec, "#00d4ff")),
        ))
    fig.add_hline(y=0, line_dash="dash", line_color="#555")
    fig.update_layout(**DARK_LAYOUT,
                      xaxis_title="Avg Volatility (%)",
                      yaxis_title="Total Return (%)",
                      legend=dict(bgcolor="#111827"))
    return fig


# Candlestick
@app.callback(Output("candlestick", "figure"),
              Input("candle-ticker", "value"),
              Input("year-slider", "value"))
def update_candlestick(ticker, year_range):
    sub = df[(df["ticker"] == ticker) &
             (df["year"] >= year_range[0]) &
             (df["year"] <= year_range[1])].sort_values("date")
    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=sub["date"], open=sub["open"], high=sub["high"],
        low=sub["low"], close=sub["close"], name=ticker,
        increasing_line_color="#00d4ff", decreasing_line_color="#ff6b6b",
    ))
    if "ma_50" in sub.columns:
        fig.add_trace(go.Scatter(x=sub["date"], y=sub["ma_50"],
                                 line=dict(color="#f7971e", width=1.5),
                                 name="MA 50"))
    if "ma_200" in sub.columns:
        fig.add_trace(go.Scatter(x=sub["date"], y=sub["ma_200"],
                                 line=dict(color="#ff6b6b", width=1.5),
                                 name="MA 200"))
    fig.update_layout(**DARK_LAYOUT,
                      xaxis_rangeslider_visible=False,
                      legend=dict(bgcolor="#111827"))
    fig.update_yaxes(title_text="Price (p)")
    return fig


if __name__ == "__main__":
    print("📈 UK Stock Market Dashboard running at http://127.0.0.1:8050")
    app.run(debug=True)