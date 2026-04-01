import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import plotly.graph_objects as go

# =====================================================
# MySQL connection
# =====================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

df = pd.read_sql(
    "SELECT * FROM department_metrics WHERE department='Operations'",
    engine
)

df = df.drop_duplicates(
    subset=["department", "year", "metric", "stage", "region"]
)

df["year"] = df["year"].astype(int)

# =====================================================
# Traffic light function
# =====================================================
def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"

# =====================================================
# Status meaning
# =====================================================
status_meaning = {
    "Green": "Good – Above desired benchmark",
    "Amber": "Average – Needs monitoring",
    "Red": "Poor – Below acceptable benchmark"
}

# =====================================================
# Pivot table
# =====================================================
pivot = df.pivot_table(
    index="year",
    columns="metric",
    values="value",
    aggfunc="mean"
)

# =====================================================
# LINE chart helper (supports precomputed hover)
# =====================================================
def plot_line(df, y_col, title, yaxis, green, amber):
    df = df.copy()

    if "Status" not in df.columns:
        df["Status"] = df[y_col].apply(lambda x: traffic_light(x, green, amber))

    if "hover" not in df.columns:
        df["hover"] = df.apply(
            lambda r: (
                f"{title}<br>"
                f"Year: {r['year']}<br>"
                f"Value: {r[y_col]:.2f}<br>"
                f"Status: {r['Status']}<br>"
                f"Meaning: {status_meaning[r['Status']]}"
            ),
            axis=1
        )

    fig = px.line(
        df,
        x="year",
        y=y_col,
        markers=True,
        hover_name="hover"
    )

    fig.update_traces(
        line=dict(color="black"),
        marker=dict(
            size=12,
            color=df["Status"].map(
                {"Green": "green", "Amber": "orange", "Red": "red"}
            ),
            line=dict(width=1, color="black")
        )
    )

    fig.update_layout(
        title=title,
        yaxis_title=yaxis,
        xaxis=dict(type="category")
    )

    return fig


# =====================================================
# SECTION 1 — NON-DERIVED KPIs (5 TABS)
# =====================================================

def utilization_rate_fig():
    dfk = pivot[["Utilization Rate"]].dropna().reset_index()
    return plot_line(dfk, "Utilization Rate", "Utilization Rate (Operations)", "Percentage", 86, 83)

def efficiency_gain_fig():
    dfk = pivot[["Efficiency Gain"]].dropna().reset_index()
    return plot_line(dfk, "Efficiency Gain", "Efficiency Gain (Operations)", "Index", 0.1, 0.08)

def automation_rate_fig():
    auto = pivot[["Automation Rate"]].dropna().reset_index()
    fig = px.area(auto, x="year", y="Automation Rate", markers=True)
    fig.update_layout(title="Automation Rate (Operations)", yaxis_title="Percentage")
    return fig

def operating_margin_fig():
    margin = pivot[["Operating Margin"]].dropna().reset_index()
    margin["Status"] = margin["Operating Margin"].apply(lambda x: traffic_light(x, 25, 24.98))
    margin["hover"] = margin.apply(
        lambda r: (
            f"Operating Margin (Operations)<br>"
            f"Year: {r['year']}<br>"
            f"Value: {r['Operating Margin']:.2f}<br>"
            f"Status: {r['Status']}<br>"
            f"Meaning: {status_meaning[r['Status']]}"
        ),
        axis=1
    )

    fig = go.Figure(go.Bar(
        x=margin["year"].astype(str),
        y=margin["Operating Margin"],
        marker_color=margin["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=margin["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Operating Margin (Operations)")
    return fig

def digital_revenue_fig():
    dfk = pivot[["Digital Revenue"]].dropna().reset_index()
    return plot_line(dfk, "Digital Revenue", "Digital Revenue (Operations)", "Revenue", 50, 45)

# =====================================================
# SECTION 2 — DERIVED KPIs (7 TABS)
# =====================================================

def create_hover(df, kpi, col):
    return df.apply(
        lambda r: (
            f"{kpi}<br>"
            f"Year: {r['year']}<br>"
            f"Value: {r[col]:.2f}<br>"
            f"Status: {r['Status']}<br>"
            f"Meaning: {status_meaning[r['Status']]}"
        ),
        axis=1
    )

def epi_fig():
    pivot["EPI"] = pivot["Utilization Rate"] * pivot["Efficiency Gain"]
    dfk = pivot[["EPI"]].dropna().reset_index()
    dfk["Status"] = dfk["EPI"].apply(lambda x: traffic_light(x, 10, 6.5))
    dfk["hover"] = create_hover(dfk, "Effective Productivity Index (EPI)", "EPI")
    return plot_line(dfk, "EPI", "Effective Productivity Index (Operations)", "Index", 10, 6.5)

def automation_impact_fig():
    pivot["Automation Impact"] = pivot["Automation Rate"] * pivot["Efficiency Gain"]
    dfk = pivot[["Automation Impact"]].dropna().reset_index()
    dfk["Status"] = dfk["Automation Impact"].apply(lambda x: traffic_light(x, 7, 4))
    dfk["hover"] = create_hover(dfk, "Automation Impact Score", "Automation Impact")
    return plot_line(dfk, "Automation Impact", "Automation Impact Score (Operations)", "Score", 7, 4)

def operational_leverage_fig():
    pivot["Op Leverage"] = pivot["Operating Margin"] / pivot["Utilization Rate"]
    dfk = pivot[["Op Leverage"]].dropna().reset_index()
    dfk["Status"] = dfk["Op Leverage"].apply(lambda x: traffic_light(x, 0.295, 0.287))
    dfk["hover"] = create_hover(dfk, "Operational Leverage Ratio", "Op Leverage")
    return plot_line(dfk, "Op Leverage", "Operational Leverage Ratio (Operations)", "Ratio", 0.295, 0.287)

def revenue_efficiency_fig():
    pivot["Revenue Efficiency"] = pivot["Revenue per Employee"] * pivot["Utilization Rate"]
    dfk = pivot[["Revenue Efficiency"]].dropna().reset_index()
    dfk["Status"] = dfk["Revenue Efficiency"].apply(lambda x: traffic_light(x, 350, 300))
    dfk["hover"] = create_hover(dfk, "Revenue Efficiency per Utilized Employee", "Revenue Efficiency")

    fig = go.Figure(go.Bar(
        x=dfk["year"].astype(str),
        y=dfk["Revenue Efficiency"],
        marker_color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Revenue Efficiency per Utilized Employee")
    return fig

def offshore_advantage_fig():
    pivot["Offshore Advantage"] = pivot["Offshore %"] / pivot["Onsite %"]
    dfk = pivot[["Offshore Advantage"]].dropna().reset_index()
    dfk["Status"] = dfk["Offshore Advantage"].apply(lambda x: traffic_light(x, 3, 2.7))
    dfk["hover"] = create_hover(dfk, "Offshore Cost Advantage Index", "Offshore Advantage")

    fig = go.Figure(go.Bar(
        x=dfk["Offshore Advantage"],
        y=dfk["year"].astype(str),
        orientation="h",
        marker_color=dfk["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=dfk["hover"],
        hoverinfo="text"
    ))
    fig.update_layout(title="Offshore Cost Advantage Index")
    return fig

def digital_growth_fig():
    dig = pivot["Digital Revenue"].pct_change() * 100
    dig = dig.dropna().reset_index(name="Growth")
    dig["Status"] = dig["Growth"].apply(lambda x: traffic_light(x, 9.2, 8))
    dig["hover"] = create_hover(dig, "Digital Revenue Growth Momentum", "Growth")

    fig = px.area(dig, x="year", y="Growth", markers=True, hover_name="hover")
    fig.update_layout(title="Digital Revenue Growth Momentum", yaxis_title="Growth %")
    return fig

def transformation_score_fig():
    pivot["Transformation Score"] = (
        pivot["Automation Rate"] +
        pivot["Digital Revenue"] +
        pivot["Efficiency Gain"]
    ) / 3

    dfk = pivot[["Transformation Score"]].dropna().reset_index()
    dfk["Status"] = dfk["Transformation Score"].apply(lambda x: traffic_light(x, 35, 30))
    dfk["hover"] = create_hover(dfk, "Transformation Maturity Score", "Transformation Score")
    return plot_line(dfk, "Transformation Score", "Transformation Maturity Score (Operations)", "Score", 60, 45)

def get_operations_kpis():
    return {
        "Utilization Rate": utilization_rate_fig(),
        "Efficiency Gain": efficiency_gain_fig(),
        "Automation Rate": automation_rate_fig(),
        "Operating Margin": operating_margin_fig(),
        "Digital Revenue": digital_revenue_fig(),
        "EPI": epi_fig(),
        "Automation Impact": automation_impact_fig(),
        "Operational Leverage": operational_leverage_fig(),
        "Revenue Efficiency": revenue_efficiency_fig(),
        "Offshore Advantage": offshore_advantage_fig(),
        "Digital Growth": digital_growth_fig(),
        "Transformation Score": transformation_score_fig()
    }