import pandas as pd
from sqlalchemy import create_engine
import plotly.graph_objects as go

# =====================================================
# MySQL connection
# =====================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# =====================================================
# Load Marketing data
# =====================================================
df = pd.read_sql(
    "SELECT * FROM department_metrics WHERE department='Marketing'",
    engine
)

df = df.drop_duplicates(subset=["department", "year", "metric"])
df["year"] = df["year"].astype(int)
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df = df.dropna(subset=["value"])

# =====================================================
# Helpers
# =====================================================
def metric_year(metric):
    return (
        df[df["metric"] == metric]
        .groupby("year")["value"]
        .mean()
        .sort_index()
    )

# Traffic light function
def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"
def create_hover_text(df, kpi_name, value_col, status_col):
    status_meaning = {
        "Green": "Good – Above desired benchmark",
        "Amber": "Average – Needs monitoring",
        "Red": "Poor – Below acceptable benchmark"
    }
    return [
        f"{kpi_name}<br>Value: {v:.2f}<br>Status: {s} – {status_meaning.get(s,'')}"
        for v, s in zip(df[value_col], df[status_col])
    ]

# =====================================================
# STATUS MEANING
# =====================================================
status_meaning = {
    "Green": "Good – Above desired benchmark",
    "Amber": "Average – Needs monitoring",
    "Red": "Poor – Below acceptable benchmark"
}

# =====================================================
# FORMULAS (HOVER)
# =====================================================
formulas = {
    "Website Visits": "Total website visits in the year",
    "Followers": "Total social media followers",
    "Website Visits Growth %": "(Current − Previous) / Previous × 100",
    "Follower Growth %": "(Current − Previous) / Previous × 100",
    "Deal Intensity Index": "Large Deals Signed / Website Visits"
}

# =====================================================
# BASE METRIC THRESHOLDS
# =====================================================
base_thresholds = {
    "Website Visits": (70, 55),
    "Followers": (15, 11)
}

# =====================================================
# BASE METRIC PLOTTER
# =====================================================
def plot_base_metric(metric):
    s = metric_year(metric)
    dfm = pd.DataFrame({"year": s.index, "value": s.values})

    g, a = base_thresholds[metric]
    dfm["Status"] = dfm["value"].apply(lambda x: traffic_light(x, g, a))

    dfm["hover"] = [
    f"<b>{metric}</b><br>"
    f"Year: {y}<br>"
    f"Value: {v:.2f}<br>"
    f"<b>Status:</b> {s}<br>"
    f"<i>{status_meaning[s]}</i><br>"
    f"<b>Formula:</b> {formulas[metric]}"
    for y, v, s in zip(dfm["year"], dfm["value"], dfm["Status"])
]

    fig = go.Figure()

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
            color=dfm["Status"].map({"Green": "green", "Amber": "orange", "Red": "red"})
        ),
        hovertext=dfm["hover"],
        hoverinfo="text"
    ))

    fig.update_layout(
        title=metric,
        xaxis_title="Year",
        yaxis_title=metric,
        showlegend=False
    )

    return fig

# =====================================================
# KPI CALCULATIONS
# =====================================================
visits = metric_year("Website Visits")
followers = metric_year("Followers")
deals = metric_year("Large Deals Signed")

kpis = {
    "Website Visits Growth %": visits.pct_change() * 100,
    "Follower Growth %": followers.pct_change() * 100,
    "Deal Intensity Index": deals.div(visits)
}

kpi_thresholds = {
    "Website Visits Growth %": (15, 8),
    "Follower Growth %": (16, 14),
    "Deal Intensity Index": (0.9, 0.5)
}

# =====================================================
# KPI PLOTTER
# =====================================================
def plot_kpi(kpi):
    s = kpis[kpi].dropna()
    dfk = pd.DataFrame({"year": s.index, "value": s.values})

    g, a = kpi_thresholds[kpi]
    dfk["Status"] = dfk["value"].apply(lambda x: traffic_light(x, g, a))

    dfk["hover"] = [
        f"{kpi}<br>"
        f"Year: {y}<br>"
        f"Value: {v:.2f}<br>"
        f"Status: {s}<br>"
        f"{formulas[kpi]}"
        for y, v, s in zip(dfk["year"], dfk["value"], dfk["Status"])
    ]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        mode="lines",
        line=dict(color="black", width=2),
        hoverinfo="skip"
    ))

    fig.add_trace(go.Scatter(
        x=dfk["year"],
        y=dfk["value"],
        mode="markers",
        marker=dict(
            size=12,
            color=dfk["Status"].map({"Green": "green", "Amber": "orange", "Red": "red"})
        ),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))

    fig.update_layout(
        title=kpi,
        xaxis_title="Year",
        yaxis_title=kpi,
        showlegend=False
    )

    return fig

# =====================================================
# RUN DASHBOARD
# =====================================================

# BASE METRICS
def website_visits_fig():
    return plot_base_metric("Website Visits")

def followers_fig():
    return plot_base_metric("Followers")

import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# --------------------------
# MySQL connection
# --------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# --------------------------
# Load marketing data
# --------------------------
df = pd.read_sql(
    "SELECT * FROM department_metrics WHERE department='Marketing'",
    engine
)

# --------------------------
# Data hygiene (MANDATORY)
# --------------------------
df["year"] = df["year"].astype(int)
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df = df.dropna(subset=["value"])

# --------------------------
# Traffic light logic
# --------------------------
def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"

# --------------------------
# KPI formulas (hover text)
# --------------------------
kpi_formulas = {
    "Website Visits Growth %": "(Current − Previous) / Previous × 100",
    "Follower Growth %": "(Current − Previous) / Previous × 100",
    "Revenue Growth %": "(Current − Previous) / Previous × 100",
    "Large Deals Signed": "Count of high-value deals closed",
    "Client Concentration – Top 5 Clients": "(Top 5 Revenue / Total Revenue) × 100",
    "Follower-to-Visit Conversion Index": "Followers / Website Visits",
    "Deal Intensity Index": "Large Deals Signed / Website Visits"
}

# --------------------------
# Plot helpers
# --------------------------
def plot_line_or_area(df, title, y_label, chart="line"):
    fig = px.area(df, x="year", y="value") if chart == "area" else px.line(
        df, x="year", y="value", markers=True
    )

    fig.update_traces(
        hovertemplate=
        "<b>%{customdata[0]}</b><br>" +          # KPI name
        "<b>Year:</b> %{x}<br>" +
        f"{y_label}: %{{y:.2f}}<br>" +
        "<b>Status:</b> %{customdata[1]}<br>" +
        "<i>%{customdata[2]}</i><br>" +
        f"<b>Formula:</b> {kpi_formulas[title]}<extra></extra>",
        line=dict(color="black"),
        marker=dict(
            size=10,
            color=df["Status"].map({
                "Green": "green",
                "Amber": "orange",
                "Red": "red"
            })
        ),
        customdata=list(
            zip(
                [title] * len(df),
                df["Status"],
                df["Status"].map(status_meaning)
            )
        )
    )

    fig.update_layout(
        title=title,
        yaxis_title=y_label,
        showlegend=False
    )

    return fig

def plot_bar(df, title, y_label):
    fig = px.bar(df, x="year", y="value")

    fig.update_traces(
        hovertemplate=
        "<b>%{customdata[0]}</b><br>" +
        "<b>Year:</b> %{x}<br>" +
        f"{y_label}: %{{y}}<br>" +
        "<b>Status:</b> %{customdata[1]}<br>" +
        "<i>%{customdata[2]}</i><br>" +
        f"<b>Formula:</b> {kpi_formulas[title]}<extra></extra>",
        marker_color=df["Status"].map({
            "Green": "green",
            "Amber": "orange",
            "Red": "red"
        }),
        customdata=list(
            zip(
                [title] * len(df),
                df["Status"],
                df["Status"].map(status_meaning)
            )
        )
    )

    fig.update_layout(
        title=title,
        yaxis_title=y_label,
        showlegend=False
    )

    return fig

# --------------------------
# Helper: extract metric
# --------------------------
def get_metric(name):
    return (
        df[df["metric"] == name]
        .groupby("year", as_index=False)["value"]
        .mean()
    )

# ==========================
# KPI 1: Website Visits Growth % (AREA)
# ==========================
def website_visits_growth_fig():
    web = get_metric("Website Visits")
    web["value"] = web["value"].pct_change() * 100
    web = web.dropna()
    web["Status"] = web["value"].apply(lambda x: traffic_light(x, 15, 8))
    return plot_line_or_area(web, "Website Visits Growth %", "Growth %", chart="area")

# ==========================
# KPI 2: Follower Growth % (LINE)
# ==========================
def follower_growth_fig():
    fol = get_metric("Followers")
    fol["value"] = fol["value"].pct_change() * 100
    fol = fol.dropna()
    fol["Status"] = fol["value"].apply(lambda x: traffic_light(x, 16, 13))
    return plot_line_or_area(fol, "Follower Growth %", "Growth %")

# ==========================
# KPI 3: Revenue Growth % (LINE)
# ==========================
def revenue_growth_fig():
    rev = get_metric("Revenue Growth")
    rev["value"] = rev["value"] * 100
    rev["Status"] = rev["value"].apply(lambda x: traffic_light(x, 15, 7))
    return plot_line_or_area(rev, "Revenue Growth %", "Growth %")

# ==========================
# KPI 4: Large Deals Signed (BAR)
# ==========================
def large_deals_fig():
    deals = get_metric("Large Deals Signed")
    deals["Status"] = deals["value"].apply(lambda x: traffic_light(x, 50, 30))
    return plot_bar(deals, "Large Deals Signed", "Number of Deals")

# ==========================
# KPI 5: Client Concentration – Top 5 (LINE)
# ==========================
def client_concentration_fig():
    top5 = get_metric("Top 5 Clients Revenue")
    top5["Status"] = top5["value"].apply(lambda x: traffic_light(x, 12, 10))
    return plot_line_or_area(
        top5,
        "Client Concentration – Top 5 Clients",
        "Revenue Share (%)"
    )

# ==========================
# KPI 6: Follower-to-Visit Conversion Index (LINE)
# ==========================
def follower_visit_conversion_fig():
    conv = pd.merge(
        get_metric("Followers"),
        get_metric("Website Visits"),
        on="year"
    )
    conv["value"] = conv["value_x"] / conv["value_y"]
    conv["Status"] = conv["value"].apply(lambda x: traffic_light(x, 0.208, 0.205))
    return plot_line_or_area(
        conv,
        "Follower-to-Visit Conversion Index",
        "Index"
    )

# ==========================
# KPI 7: Deal Intensity Index (LINE)
# ==========================
def deal_intensity_fig():
    intensity = pd.merge(
        get_metric("Large Deals Signed"),
        get_metric("Website Visits"),
        on="year"
    )
    intensity["value"] = intensity["value_x"] / intensity["value_y"]
    intensity["Status"] = intensity["value"].apply(lambda x: traffic_light(x, 0.8, 0.5))
    return plot_line_or_area(
        intensity,
        "Deal Intensity Index",
        "Deals per Visit"
    )

def get_marketing_kpis():
    return {
        # -----------------
        # BASE METRICS
        # -----------------
        "Website Visits": website_visits_fig(),
        "Followers": followers_fig(),
        "Large Deals Signed": large_deals_fig(),

        # -----------------
        # KPIs
        # -----------------
        "Website Visits Growth %": website_visits_growth_fig(),
        "Follower Growth %": follower_growth_fig(),
        "Revenue Growth %": revenue_growth_fig(),
        "Client Concentration – Top 5": client_concentration_fig(),
        "Follower-to-Visit Conversion": follower_visit_conversion_fig(),
        "Deal Intensity Index": deal_intensity_fig()
    }