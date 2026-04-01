import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression

# ==================================================
# DATABASE CONNECTION
# ==================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# ==================================================
# LOAD OPERATIONS DATA
# ==================================================
df = pd.read_sql(
    """
    SELECT year, metric, value
    FROM department_metrics
    WHERE department = 'Operations'
    """,
    engine
)

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df = df.dropna(subset=["year", "value"])

# ==================================================
# HELPER: METRIC → SERIES
# ==================================================
def metric_series(metric_name):
    return (
        df[df["metric"] == metric_name]
        .groupby("year")["value"]
        .mean()
        .sort_index()
    )

# ==================================================
# KPI CALCULATIONS
# ==================================================
def calculate_kpi(kpi_name):

    utilization = metric_series("Utilization Rate")
    efficiency  = metric_series("Efficiency Gain")
    automation  = metric_series("Automation Rate")
    op_margin   = metric_series("Operating Margin")
    rev_emp     = metric_series("Revenue per Employee")
    onsite      = metric_series("Onsite %")
    offshore    = metric_series("Offshore %")
    digital     = metric_series("Digital Revenue")

    if kpi_name == "Effective Productivity Index (EPI)":
        return utilization * efficiency

    if kpi_name == "Automation Impact Score":
        return automation * efficiency

    if kpi_name == "Operational Leverage Ratio":
        return op_margin / utilization

    if kpi_name == "Revenue Efficiency":
        return rev_emp * utilization

    if kpi_name == "Offshore Advantage Index":
        return offshore / onsite

    if kpi_name == "Digital Revenue Growth %":
        return digital.pct_change() * 100

    if kpi_name == "Transformation Maturity Score":
        return (automation + digital + efficiency) / 3

    raise ValueError("Invalid KPI")

# ==================================================
# REGRESSION FORECAST
# ==================================================
def regression_forecast(series, target_year):

    series = series.dropna()
    base_year = int(series.index.min())

    X = (series.index - base_year).values.reshape(-1, 1)
    y = series.values

    model = LinearRegression()
    model.fit(X, y)

    prediction = model.predict(
        np.array([[target_year - base_year]])
    )[0]

    return prediction, model.coef_[0], model.intercept_, base_year

# ==================================================
# FORECAST OPTIONS (METRICS + KPIs)
# ==================================================
options = {}

# 🔹 Base metrics (auto)
for metric in sorted(df["metric"].unique()):
    options[metric] = lambda m=metric: metric_series(m)

# 🔹 KPIs
kpi_list = [
    "Effective Productivity Index (EPI)",
    "Automation Impact Score",
    "Operational Leverage Ratio",
    "Revenue Efficiency",
    "Offshore Advantage Index",
    "Digital Revenue Growth %",
    "Transformation Maturity Score"
]

for kpi in kpi_list:
    options[f"{kpi} (KPI)"] = lambda k=kpi: calculate_kpi(k)

# ==================================================
# DASHBOARD ENTRY POINT
# ==================================================
def run_operations_forecast(metric_name, target_year):
    """
    Dashboard-callable forecast function
    Metrics-only; auto-loads data from df
    """

    # 🔹 Only metrics directly from df
    metric_df = df[df["metric"].str.strip() == metric_name].copy()

    metric_df["year"] = metric_df["year"].astype(int)
    metric_df = metric_df.sort_values("year")

    series = metric_df.set_index("year")["value"]


    # Handle empty series
    if series.empty:
        return {
            "metric": metric_name,
            "year": target_year,
            "forecast_value": None,
            "trend": None,
            "equation": "N/A",
            "slope": None,
            "intercept": None,
            "base_year": None,
            "series": pd.Series(dtype=float)
        }

    # Regression forecast
    forecast, slope, intercept, base_year = regression_forecast(series, target_year)

    return {
        "metric": metric_name,
        "year": target_year,
        "forecast_value": round(forecast, 2),
        "trend": "Increasing" if slope > 0 else "Decreasing",
        "equation": f"Value = {slope:.4f} × (Year − {base_year}) + {intercept:.2f}",
        "slope": slope,
        "intercept": intercept,
        "base_year": base_year,
        "series": series
    }