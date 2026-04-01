import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px
import plotly.graph_objects as go

# --------------------------
# MySQL connection
# --------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

df = pd.read_sql(
    "SELECT * FROM department_metrics WHERE department='HR'",
    engine
)

df = df.drop_duplicates(
    subset=["department", "year", "metric", "stage", "region"]
)

df['year'] = df['year'].astype(int)

# --------------------------
# Traffic light function
# --------------------------
def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"

# --------------------------
# Traffic light meanings
# --------------------------
status_meaning = {
    "Green": "Good – Above desired benchmark",
    "Amber": "Average – Needs monitoring",
    "Red": "Poor – Below acceptable benchmark"
}

# --------------------------
# KPI hover text helper (no formula)
# --------------------------
def create_hover_text(df, kpi_name, value_col, status_col):
    return [
        f"{kpi_name}<br>Value: {v}<br>Status: {s} – {status_meaning.get(s,'')}"
        for v, s in zip(df[value_col], df[status_col])
    ]

# --------------------------
# Plot helper
# --------------------------
def plot_kpi(df, x_col, y_col, status_col, hover_col, title, yaxis_title, chart_type='line'):
    if chart_type == 'line':
        fig = px.line(df, x=x_col, y=y_col, markers=True, hover_name=hover_col)
        fig.update_traces(
            line=dict(color='black'),
            marker=dict(
                size=12,
                color=df[status_col].map({"Green": "green", "Amber": "orange", "Red": "red"})
            )
        )
    elif chart_type == 'bar':
        fig = px.bar(df, x=x_col, y=y_col, hover_name=hover_col)
        fig.update_traces(
            marker_color='black',
            marker_line_color=df[status_col].map({"Green": "green", "Amber": "orange", "Red": "red"}),
            marker_line_width=4,
            text=None
        )
    fig.update_layout(title=title, yaxis_title=yaxis_title, xaxis=dict(type='category'))
    fig.show()

# --------------------------
# 1. Average Performance Score
# --------------------------
def avg_performance_score_fig():
    perf = df[df["metric"] == "Average Performance Score (Post Training)"].copy()
    perf["Status"] = perf["value"].apply(lambda x: traffic_light(x, 4, 3.7))
    perf["hover_text"] = create_hover_text(perf, "Average Performance Score", "value", "Status")

    fig = px.line(perf, x="year", y="value", markers=True, hover_name="hover_text")
    fig.update_traces(
        line=dict(color='black'),
        marker=dict(size=12, color=perf["Status"].map({"Green":"green","Amber":"orange","Red":"red"}))
    )
    fig.update_layout(title="Average Performance Score (Post Training)")
    return fig

# --------------------------
# 2. Productivity Improvement
# --------------------------
def productivity_improvement_fig():
    prod = df[df["metric"] == "Productivity Improvement (After Training)"].copy()
    prod["Status"] = prod["value"].apply(lambda x: traffic_light(x, 0.15, 0.1))
    prod["hover_text"] = create_hover_text(prod, "Productivity Improvement", "value", "Status")

    fig = px.line(prod, x="year", y="value", markers=True, hover_name="hover_text")
    fig.update_traces(
        line=dict(color='black'),
        marker=dict(size=12, color=prod["Status"].map({"Green":"green","Amber":"orange","Red":"red"}))
    )
    fig.update_layout(title="Productivity Improvement (After Training)")
    return fig
# --------------------------
# 3. Employees Performance Improvement % (Horizontal Bar)
# --------------------------
def employee_performance_improvement_fig():
    emp = df[df["metric"] == "Employees Performance Improvement Percentage"].copy()
    emp["Status"] = emp["value"].apply(lambda x: traffic_light(x, 75, 65))
    emp["hover_text"] = create_hover_text(emp, "Employees Performance Improvement %", "value", "Status")

    fig = px.bar(
        emp,
        y="year",
        x="value",
        orientation='h',
        hover_name="hover_text",
        color="Status",
        color_discrete_map={"Green":"green","Amber":"orange","Red":"red"}
    )
    fig.update_layout(title="Employees Performance Improvement %")
    return fig

# --------------------------
# 4. Total Employees
# --------------------------
def total_employees_fig():
    t = df[df["metric"] == "Total Employees"].copy()
    t["Status"] = t["value"].apply(lambda x: traffic_light(x, 610000, 590000))
    t["hover_text"] = create_hover_text(t, "Total Employees", "value", "Status")

    fig = px.line(t, x="year", y="value", markers=True, hover_name="hover_text")
    fig.update_traces(
        line=dict(color='black'),
        marker=dict(size=12, color=t["Status"].map({"Green":"green","Amber":"orange","Red":"red"}))
    )
    fig.update_layout(title="Total Employees")
    return fig

# --------------------------
# 5. Employees Trained
# --------------------------
def employees_trained_fig():
    tr = df[df["metric"] == "Employees Trained"].copy()
    tr["Status"] = tr["value"].apply(lambda x: traffic_light(x, 560000, 520000))
    tr["hover_text"] = create_hover_text(tr, "Employees Trained", "value", "Status")

    fig = px.line(tr, x="year", y="value", markers=True, hover_name="hover_text")
    fig.update_traces(
        line=dict(color='black'),
        marker=dict(size=12, color=tr["Status"].map({"Green":"green","Amber":"orange","Red":"red"}))
    )
    fig.update_layout(title="Employees Trained")
    return fig

# --------------------------
# 6. Employee Effectiveness – Revenue per Employee (Bar Chart with traffic light fill)
# --------------------------
def revenue_per_employee_fig():
    r = df[df["metric"] == "Revenue per Employee"].groupby("year", as_index=False)["value"].mean()
    r["Status"] = r["value"].apply(lambda x: traffic_light(x, 4, 3.5))
    r["hover_text"] = create_hover_text(r, "Revenue per Employee", "value", "Status")

    fig = px.bar(
        r,
        x="year",
        y="value",
        hover_name="hover_text",
        color="Status",
        color_discrete_map={"Green":"green","Amber":"orange","Red":"red"}
    )
    fig.update_layout(title="Revenue per Employee")
    return fig


# --------------------------
# 7. KPI Achievement %
# --------------------------
def kpi_achievement_trend_fig():
    kpi = df[df["metric"] == "KPI Achievement Percentage"].pivot_table(
        index="year", columns="stage", values="value", aggfunc="mean"
    ).reset_index()

    fig = go.Figure()

    for stage in ["Before", "After"]:
        stage_df = kpi[["year", stage]].copy()
        stage_df["Status"] = stage_df[stage].apply(lambda x: traffic_light(x, 80, 70))
        stage_df["hover_text"] = create_hover_text(stage_df, f"KPI Achievement {stage}", stage, "Status")

        fig.add_trace(go.Scatter(
            x=stage_df["year"],
            y=stage_df[stage],
            mode="lines+markers",
            name=stage,
            line=dict(color='black'),
            marker=dict(size=12, color=stage_df["Status"].map({"Green":"green","Amber":"orange","Red":"red"})),
            hovertext=stage_df["hover_text"],
            hoverinfo="text"
        ))

    fig.update_layout(title="KPI Achievement Trend")
    return fig


# --------------------------
# Traffic light function
# --------------------------
def traffic_light(val, green, amber):
    if val >= green:
        return "Green"
    elif val >= amber:
        return "Amber"
    else:
        return "Red"

# --------------------------
# Traffic light status meanings
# --------------------------
status_meaning = {
    "Green": "Good – Above desired benchmark",
    "Amber": "Average – Needs monitoring",
    "Red": "Poor – Below acceptable benchmark"
}

# --------------------------
# KPI formulas reference
# --------------------------
kpi_formulas = {
    "Performance Score Improvement %": "Formula = (After - Before) / Before * 100",
    "Revenue per Employee Growth %": "Formula = (Current - Previous) / Previous * 100",
    "Productivity Growth %": "Formula = (Current - Previous) / Previous * 100",
    "Training Coverage Growth %": "Formula = (Current - Previous) / Previous * 100",
    "Quality Improvement %": "Formula = (Before - After) / Before * 100",
    "KPI Achievement Improvement %": "Formula = (After - Before) / Before * 100"
}

# --------------------------
# Helper function to create hover text
# --------------------------
def create_hover_text(df, kpi_name, value_col, status_col):
    formula = kpi_formulas[kpi_name]
    return [
        f"{kpi_name}<br>Value: {v:.2f}<br>Status: {s} – {status_meaning.get(s,'')} ({formula})"
        for v, s in zip(df[value_col], df[status_col])
    ]

# --------------------------
# Helper function to plot KPI (Line/Bar) with traffic light markers
# --------------------------
def plot_kpi(df, x_col, y_col, status_col, hover_col, title, yaxis_title, chart_type='line'):
    if chart_type == 'line':
        fig = px.line(df, x=x_col, y=y_col, markers=True, hover_name=hover_col)
        fig.update_traces(
            line=dict(color='black'),
            marker=dict(
                size=12,
                color=df[status_col].map({"Green": "green", "Amber": "orange", "Red": "red"})
            )
        )
    elif chart_type == 'bar':
        fig = px.bar(df, x=x_col, y=y_col, hover_name=hover_col)
        fig.update_traces(
            marker_color='black',
            marker_line_color=df[status_col].map({"Green": "green", "Amber": "orange", "Red": "red"}),
            marker_line_width=4,
            text=None
        )
    fig.update_layout(title=title, yaxis_title=yaxis_title, xaxis=dict(type='category'))
    return fig

# --------------------------
# 1. Performance Improvement % (Line chart)
# --------------------------
def performance_improvement_fig():
    perf = df[df["metric"] == "Performance Score"]
    perf_pivot = perf.pivot_table(index="year", columns="stage", values="value", aggfunc="mean").reset_index()
    perf_pivot["Improvement_%"] = (perf_pivot["After"] - perf_pivot["Before"]) / perf_pivot["Before"] * 100
    perf_pivot["Status"] = perf_pivot["Improvement_%"].apply(lambda x: traffic_light(x, 20, 18))
    perf_pivot["hover_text"] = create_hover_text(
        perf_pivot, "Performance Score Improvement %", "Improvement_%", "Status"
    )

    return plot_kpi(
        perf_pivot,
        "year",
        "Improvement_%",
        "Status",
        "hover_text",
        "Performance Score Improvement %",
        "% Improvement",
        "line"
    )

# --------------------------
# 3. Revenue per Employee Growth % (Vertical Bar chart, colored inside, hover only)
# --------------------------
def revenue_per_employee_growth_fig():
    rev = df[df["metric"] == "Revenue per Employee"]
    rev_year = rev.groupby("year")["value"].mean()
    rev_growth = rev_year.pct_change() * 100

    rev_df = pd.DataFrame({"year": rev_growth.index, "Growth": rev_growth})
    rev_df["Status"] = rev_df["Growth"].apply(lambda x: traffic_light(x, 12, 6))
    rev_df["hover_text"] = create_hover_text(
        rev_df, "Revenue per Employee Growth %", "Growth", "Status"
    )

    fig = go.Figure(go.Bar(
        x=rev_df["year"].astype(str),
        y=rev_df["Growth"],
        marker_color=rev_df["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=rev_df["hover_text"],
        hoverinfo="text"
    ))

    fig.update_layout(title="Revenue per Employee Growth %")
    return fig

# --------------------------
# 4. Training Coverage Growth % (Horizontal Bar chart, hover only)
# --------------------------
def training_coverage_growth_fig():
    coverage = df[df["metric"] == "Training Coverage"]
    cov_year = coverage.groupby("year")["value"].mean()
    cov_growth = cov_year.pct_change() * 100

    cov_df = pd.DataFrame({"year": cov_growth.index, "Growth": cov_growth})
    cov_df["Status"] = cov_df["Growth"].apply(lambda x: traffic_light(x, 5, 2))
    cov_df["hover_text"] = create_hover_text(
        cov_df, "Training Coverage Growth %", "Growth", "Status"
    )

    fig = go.Figure(go.Bar(
        x=cov_df["Growth"],
        y=cov_df["year"].astype(str),
        orientation="h",
        marker_color=cov_df["Status"].map({"Green":"green","Amber":"orange","Red":"red"}),
        hovertext=cov_df["hover_text"],
        hoverinfo="text"
    ))

    fig.update_layout(title="Training Coverage Growth %")
    return fig

# --------------------------
# 5. Productivity Growth % (Area chart with traffic light markers)
# --------------------------
def productivity_growth_fig():
    prod = df[df["metric"] == "Productivity Improvement (After Training)"]
    prod_year = prod.groupby("year")["value"].mean()
    prod_growth = prod_year.pct_change() * 100
    prod_growth.iloc[0] = 0

    prod_df = pd.DataFrame({"year": prod_growth.index, "Growth": prod_growth})
    prod_df["Status"] = prod_df["Growth"].apply(lambda x: traffic_light(x, 10, 5))
    prod_df["hover_text"] = create_hover_text(
        prod_df, "Productivity Growth %", "Growth", "Status"
    )

    fig = go.Figure(go.Scatter(
        x=prod_df["year"],
        y=prod_df["Growth"],
        mode="lines+markers",
        fill="tozeroy",
        line=dict(color="black"),
        marker=dict(
            size=12,
            color=prod_df["Status"].map({"Green":"green","Amber":"orange","Red":"red"})
        ),
        hovertext=prod_df["hover_text"],
        hoverinfo="text"
    ))

    fig.update_layout(title="Productivity Growth %")
    return fig

# --------------------------
# 6. Quality Improvement % (Line chart)
# --------------------------
def quality_improvement_fig():
    defects = df[df["metric"] == "Defects per 1,000 Units / LOC"]
    def_pivot = defects.pivot_table(index="year", columns="stage", values="value", aggfunc="mean").reset_index()

    def_pivot["Quality_Improvement_%"] = (
        (def_pivot["Before"] - def_pivot["After"]) / def_pivot["Before"] * 100
    )

    def_pivot["Status"] = def_pivot["Quality_Improvement_%"].apply(lambda x: traffic_light(x, 39, 35))
    def_pivot["hover_text"] = create_hover_text(
        def_pivot, "Quality Improvement %", "Quality_Improvement_%", "Status"
    )

    return plot_kpi(
        def_pivot,
        "year",
        "Quality_Improvement_%",
        "Status",
        "hover_text",
        "Quality Improvement %",
        "% Reduction in Defects",
        "line"
    )

# --------------------------
# 7. KPI Achievement Improvement % (Gauge chart)
# --------------------------
def kpi_achievement_gauge_fig():
    kpi = df[df["metric"] == "KPI Achievement Percentage"]
    kpi_pivot = kpi.pivot_table(index="year", columns="stage", values="value", aggfunc="mean").reset_index()

    kpi_pivot["Improvement_%"] = (
        (kpi_pivot["After"] - kpi_pivot["Before"]) / kpi_pivot["Before"] * 100
    )

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=kpi_pivot["Improvement_%"].iloc[-1],
        title={'text': "KPI Achievement Improvement %"},
        gauge={
            'axis': {'range': [0, kpi_pivot["Improvement_%"].max() + 10]},
            'bar': {'color': "black"},
            'steps': [
                {'range': [0, 7], 'color': 'red'},
                {'range': [7, 15], 'color': 'orange'},
                {'range': [15, kpi_pivot["Improvement_%"].max() + 10], 'color': 'green'}
            ]
        }
    ))

    return fig

def get_hr_kpis():
    return {
        # ------------------------
        # TRAINING & PERFORMANCE
        # ------------------------
        "Average Performance Score": avg_performance_score_fig(),
        "Productivity Improvement (After Training)": productivity_improvement_fig(),
        "Employees Performance Improvement %": employee_performance_improvement_fig(),

        # ------------------------
        # WORKFORCE SIZE & COVERAGE
        # ------------------------
        "Total Employees": total_employees_fig(),
        "Employees Trained": employees_trained_fig(),

        # ------------------------
        # EFFICIENCY & VALUE
        # ------------------------
        "Revenue per Employee": revenue_per_employee_fig(),

        # ------------------------
        # KPI & QUALITY IMPROVEMENTS
        # ------------------------
        "KPI Achievement Trend": kpi_achievement_trend_fig(),
        "Performance Score Improvement %": performance_improvement_fig(),
        "Revenue per Employee Growth %": revenue_per_employee_growth_fig(),
        "Training Coverage Growth %": training_coverage_growth_fig(),
        "Productivity Growth %": productivity_growth_fig(),
        "Quality Improvement %": quality_improvement_fig(),
        "KPI Achievement Improvement %": kpi_achievement_gauge_fig()
    }

kpi_formulas = {
    "Average Performance Score": "Average of post-training performance scores",
    "Productivity Improvement (After Training)": "Formula: Current - Previous",
    "Employees Performance Improvement %": "Formula: Improvement % = ...",
    "Total Employees": "Total headcount",
    "Employees Trained": "Total trained employees",
    "Revenue per Employee": "Revenue / Employee",
    "KPI Achievement Trend": "Improvement % = (After-Before)/Before *100",
    "Performance Score Improvement %": "Improvement % = (After-Before)/Before *100",
    "Revenue per Employee Growth %": "Growth % = (Current-Previous)/Previous *100",
    "Training Coverage Growth %": "Growth % = (Current-Previous)/Previous *100",
    "Productivity Growth %": "Growth % = (Current-Previous)/Previous *100",
    "Quality Improvement %": "Reduction % = (Before-After)/Before *100",
    "KPI Achievement Improvement %": "Improvement % = (After-Before)/Before *100"
}

def create_hover_text(df, kpi_name, value_col, status_col):
    formula = kpi_formulas.get(kpi_name, "Calculated from raw data")  # <-- safe fallback
    return [
        f"{kpi_name}<br>Value: {v:.2f}<br>Status: {s} – {status_meaning.get(s,'')} ({formula})"
        for v, s in zip(df[value_col], df[status_col])
    ]
