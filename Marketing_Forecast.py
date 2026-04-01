import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression

# ==================================================
# DATABASE CONNECTIONmysql+mysqlconnector://hruser:hr123@localhost/project_db
# ==================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# ==================================================
# LOAD MARKETING DATA
# ==================================================
df = pd.read_sql(
    """
    SELECT year, metric, value
    FROM department_metrics
    WHERE department = 'Marketing'
    """,
    engine
)

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["value"] = pd.to_numeric(df["value"], errors="coerce")
df = df.dropna(subset=["year", "value"])

# ==================================================
# HELPER: METRIC → TIME SERIES
# ==================================================
def metric_series(metric):
    return (
        df[df["metric"] == metric]
        .groupby("year")["value"]
        .mean()
        .sort_index()
    )

# ==================================================
# KPI CALCULATIONS
# ==================================================
def calculate_kpi(name):

    visits = metric_series("Website Visits")
    followers = metric_series("Followers")
    deals = metric_series("Large Deals Signed")
    revenue_growth = metric_series("Revenue Growth")
    top5 = metric_series("Top 5 Clients Revenue")

    if name == "Website Visits Growth %":
        return visits.pct_change() * 100

    if name == "Follower Growth %":
        return followers.pct_change() * 100

    if name == "Revenue Growth %":
        return revenue_growth * 100

    if name == "Client Concentration – Top 5 Clients":
        return top5

    if name == "Follower-to-Visit Conversion Index":
        return followers / visits

    if name == "Deal Intensity Index":
        return deals / visits

    raise ValueError("Invalid KPI name")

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
# FORECAST OPTIONS (METRICS ONLY)
# ==================================================
options = {}

# 🔹 Base Metrics (auto-detected)
for metric in sorted(df["metric"].unique()):
    options[metric] = lambda m=metric: metric_series(m)

# ==================================================
# DASHBOARD-FRIENDLY ENTRY POINT
# ==================================================
def run_marketing_forecast(metric_name, target_year):
    """
    Dashboard-callable forecast function for Marketing (metrics-only)
    """

    # 🔹 Load the metric series directly from df
    metric_df = df[df["metric"].str.strip() == metric_name].copy()

    metric_df["year"] = metric_df["year"].astype(int)
    metric_df = metric_df.sort_values("year")

    series = metric_df.set_index("year")["value"]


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

    # 🔹 Regression forecast
    forecast_value, slope, intercept, base_year = regression_forecast(series, target_year)

    return {
        "metric": metric_name,
        "year": target_year,
        "forecast_value": round(forecast_value, 2),
        "trend": "Increasing" if slope > 0 else "Decreasing",
        "equation": f"Value = {slope:.4f} × (Year − {base_year}) + {intercept:.2f}",
        "slope": slope,
        "intercept": intercept,
        "base_year": base_year,
        "series": series
    }