import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import plotly.graph_objects as go
import plotly.express as px


# =====================================================
# MySQL connection
# =====================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# =====================================================
# Load Finance data
# =====================================================
df = pd.read_sql(
    "SELECT * FROM department_metrics WHERE department='Finance'",
    engine
)

df = df.drop_duplicates(
    subset=["department","year","metric","stage","region"]
)
df["year"] = df["year"].astype(int)

# =====================================================
# Helpers
# =====================================================
def metric_year(metric):
    return df[df["metric"] == metric].groupby("year")["value"].mean()

def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"

status_meaning = {
    "Green": "Good – Above desired benchmark",
    "Amber": "Average – Needs monitoring",
    "Red": "Poor – Below acceptable benchmark"
}

# =====================================================
# FORMULAS (USED ONLY FOR DERIVED KPIs)
# =====================================================
formulas = {
    "Total Revenue": "Sum of operating income",
    "Operating Profit (EBIT)": "Revenue − Operating Expenses",
    "Net Profit (PAT)": "Profit after tax",
    "Total Assets": "Balance sheet total",
    "Total Debt": "Borrowings & liabilities",
    "Capital Employed": "Equity + Long-term Debt",
    "Total Investments": "Financial investments",

    "ROI %": "Net Profit / Capital Employed × 100",
    "Operating Margin %": "EBIT / Revenue × 100",
    "Net Profit Margin %": "PAT / Revenue × 100",
    "Debt Ratio": "Total Debt / Total Assets",
    "Performance Improvement %": "YoY Revenue Growth %",
    "Asset Turnover Ratio": "Revenue / Total Assets",
    "Investment Coverage Ratio": "Investments / Total Assets"
}

# =====================================================
# BASE METRIC THRESHOLDS
# =====================================================
base_thresholds = {
    "Total Revenue": (200000, 180000),
    "Operating Profit (EBIT)": (60000, 50000),
    "Net Profit (PAT)": (45000, 38000),
    "Total Assets": (1500000, 1400000),
    "Total Debt": (80000, 100000),
    "Capital Employed": (900000, 850000),
    "Total Investments": (35000, 30000)
}

# =====================================================
# BASE METRIC PLOTTER 
# =====================================================
def plot_base_metric(metric, chart_type):
    s = metric_year(metric)
    dfm = pd.DataFrame({"year": s.index, "value": s.values})

    g, a = base_thresholds[metric]

    if metric == "Total Debt":
        dfm["Status"] = dfm["value"].apply(
            lambda x: "Green" if x <= g else "Amber" if x <= a else "Red"
        )
    else:
        dfm["Status"] = dfm["value"].apply(lambda x: traffic_light(x, g, a))

    # FORMULA REMOVED HERE
    dfm["hover"] = [
        f"<b>{metric}</b><br>"
        f"Year: {y}<br>"
        f"Value: {v:,.2f}<br>"
        f"Status: {s} ({status_meaning[s]})"
        for y, v, s in zip(dfm["year"], dfm["value"], dfm["Status"])
    ]

    fig = go.Figure()

    if chart_type == "bar":
        fig.add_trace(go.Bar(
            x=dfm["year"].astype(str),
            y=dfm["value"],
            marker_color=dfm["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
            hovertext=dfm["hover"],
            hoverinfo="text"
        ))

    elif chart_type == "hbar":
        fig.add_trace(go.Bar(
            y=dfm["year"].astype(str),
            x=dfm["value"],
            orientation="h",
            marker_color=dfm["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
            hovertext=dfm["hover"],
            hoverinfo="text"
        ))

    elif chart_type == "line":
        fig.add_trace(go.Scatter(
            x=dfm["year"],
            y=dfm["value"],
            mode="lines",
            line=dict(color="black", width=2),
            hoverinfo="skip"
        ))
        fig.add_trace(go.Scatter(
            x=dfm["year"],
            y=dfm["value"],
            mode="markers",
            marker=dict(
                size=12,
                color=dfm["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
            ),
            hovertext=dfm["hover"],
            hoverinfo="text"
        ))

    fig.update_layout(title=metric, showlegend=False)
    return fig

# =====================================================
# A. BASE FINANCIAL METRICS
# =====================================================
plot_base_metric("Total Revenue", "bar")
plot_base_metric("Operating Profit (EBIT)", "line")
plot_base_metric("Net Profit (PAT)", "hbar")
plot_base_metric("Total Assets", "line")
plot_base_metric("Total Debt", "bar")
plot_base_metric("Capital Employed", "hbar")
plot_base_metric("Total Investments", "bar")

# =====================================================
# KPI CALCULATIONS (UNCHANGED)
# =====================================================
rev = metric_year("Total Revenue")
ebit = metric_year("Operating Profit (EBIT)")
pat = metric_year("Net Profit (PAT)")
assets = metric_year("Total Assets")
debt = metric_year("Total Debt")
capital = metric_year("Capital Employed")
invest = metric_year("Total Investments")

kpis = {
    "ROI %": pat / capital * 100,
    "Operating Margin %": ebit / rev * 100,
    "Net Profit Margin %": pat / rev * 100,
    "Debt Ratio": debt / assets,
    "Performance Improvement %": rev.pct_change() * 100,
    "Asset Turnover Ratio": rev / assets,
    "Investment Coverage Ratio": invest / assets
}

kpi_thresholds = {
    "ROI %": (5, 3.7),
    "Operating Margin %": (30, 20),
    "Net Profit Margin %": (20, 19),
    "Debt Ratio": (0.4, 0.6),
    "Performance Improvement %": (15, 8),
    "Asset Turnover Ratio": (0.14, 0.13),
    "Investment Coverage Ratio": (0.15, 0.07)
}

# =====================================================
# KPI DATAFRAME HELPER (FORMULA KEPT)
# =====================================================
def kpi_df(kpi):
    s = kpis[kpi].dropna()
    dfk = pd.DataFrame({"year": s.index, "value": s.values})
    g, a = kpi_thresholds[kpi]

    if kpi == "Debt Ratio":
        dfk["Status"] = dfk["value"].apply(
            lambda x: "Green" if x <= g else "Amber" if x <= a else "Red"
        )
    else:
        dfk["Status"] = dfk["value"].apply(lambda x: traffic_light(x, g, a))

    dfk["hover"] = [
        f"<b>{kpi}</b><br>"
        f"Year: {y}<br>"
        f"Value: {v:.2f}<br>"
        f"Status: {s} ({status_meaning[s]})<br>"
        f"Formula: {formulas[kpi]}"
        for y, v, s in zip(dfk["year"], dfk["value"], dfk["Status"])
    ]
    return dfk

# =====================================================
# KPI GRAPHS
# =====================================================

# 1. ROI % — BAR
def roi_fig():
    dfk = kpi_df("ROI %")
    fig = go.Figure(go.Bar(
        x=dfk["year"].astype(str),
        y=dfk["value"],
        marker_color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="ROI %")
    return fig

# 2. Operating Margin % — AREA
def op_margin_fig():
    dfk = kpi_df("Operating Margin %")
    fig = go.Figure(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        fill="tozeroy",
        line=dict(color="black"),
        marker=dict(
            size=12,
            color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
        ),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Operating Margin %")
    return fig


# 3. Net Profit Margin % — LINE
def npm_fig():
    dfk = kpi_df("Net Profit Margin %")
    fig = go.Figure(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        mode="lines+markers",
        line=dict(color="black", width=2),
        marker=dict(
            size=12,
            color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
        ),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Net Profit Margin %")
    return fig

# 4. Debt Ratio — GAUGE
def debt_ratio_fig():
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=kpis["Debt Ratio"].iloc[-1],
        title={"text":"Debt Ratio"},
        gauge={
            "axis":{"range":[0,1]},
            "bar":{"color":"black"},
            "steps":[
                {"range":[0,0.4],"color":"green"},
                {"range":[0.4,0.6],"color":"orange"},
                {"range":[0.6,1],"color":"red"}
            ]
        }
    ))
    return fig

# 5. Performance Improvement % — AREA
def perf_improvement_fig():
    dfk = kpi_df("Performance Improvement %")
    fig = go.Figure(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        fill="tozeroy",
        line=dict(color="black"),
        marker=dict(
            size=12,
            color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
        ),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Performance Improvement %")
    return fig

# 6. Asset Turnover Ratio — LINE
def asset_turnover_fig():
    dfk = kpi_df("Asset Turnover Ratio")
    fig = go.Figure(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        mode="lines+markers",
        line=dict(color="black", width=2),
        marker=dict(
            size=12,
            color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
        ),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Asset Turnover Ratio")
    return fig


# 7. Investment Coverage Ratio — GAUGE
def invest_coverage_fig():
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=kpis["Investment Coverage Ratio"].iloc[-1],
        title={"text":"Investment Coverage Ratio"},
        gauge={
            "axis":{"range":[0,0.2]},
            "bar":{"color":"black"},
            "steps":[
                {"range":[0,0.05],"color":"red"},
                {"range":[0.05,0.1],"color":"orange"},
                {"range":[0.1,0.2],"color":"green"}
            ]
        }
    ))
    return fig

# =====================================================
# DASHBOARD EXPORT FUNCTIONS (NO LOGIC CHANGED)
# =====================================================
def get_finance_kpi_figures():
    figs = {}

    # -----------------------------
    # Base Metrics — now real plots
    # -----------------------------
    figs["Total Revenue"] = plot_base_metric("Total Revenue", "bar")
    figs["Operating Profit (EBIT)"] = plot_base_metric("Operating Profit (EBIT)", "line")
    figs["Net Profit (PAT)"] = plot_base_metric("Net Profit (PAT)", "hbar")
    figs["Total Assets"] = plot_base_metric("Total Assets", "line")
    figs["Total Debt"] = plot_base_metric("Total Debt", "bar")
    figs["Capital Employed"] = plot_base_metric("Capital Employed", "hbar")
    figs["Total Investments"] = plot_base_metric("Total Investments", "bar")

    # -----------------------------
    # KPI charts — keep existing
    # -----------------------------
    figs["ROI %"] = roi_fig()
    figs["Operating Margin %"] = op_margin_fig()
    figs["Net Profit Margin %"] = npm_fig()
    figs["Debt Ratio"] = debt_ratio_fig()
    figs["Performance Improvement %"] = perf_improvement_fig()
    figs["Asset Turnover Ratio"] = asset_turnover_fig()
    figs["Investment Coverage Ratio"] = invest_coverage_fig()

    return figs

def get_finance_kpis():
    return get_finance_kpi_figures()