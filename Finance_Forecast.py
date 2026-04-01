import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression

# -------------------------------------------------
# DATABASE CONNECTION
# -------------------------------------------------
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)

# -------------------------------------------------
# LOAD FINANCE DATA
# -------------------------------------------------
df = pd.read_sql(
    "SELECT year, metric, value FROM department_metrics WHERE department='Finance'",
    engine
)

df["year"] = df["year"].astype(int)

# -------------------------------------------------
# HELPER: Metric → Series(year indexed)
# -------------------------------------------------
def metric_series(metric_name):
    return (
        df[df["metric"] == metric_name]
        .set_index("year")["value"]
        .sort_index()
    )

# -------------------------------------------------
# KPI CALCULATIONS
# -------------------------------------------------
def calculate_kpi(kpi_name):

    revenue = metric_series("Total Revenue")
    pat = metric_series("Net Profit (PAT)")
    ebit = metric_series("Operating Profit (EBIT)")
    assets = metric_series("Total Assets")
    debt = metric_series("Total Debt")
    capital = metric_series("Capital Employed")
    investments = metric_series("Total Investments")

    if kpi_name == "Operating Margin %":
        return (ebit / revenue) * 100

    if kpi_name == "Net Profit Margin %":
        return (pat / revenue) * 100

    if kpi_name == "ROI %":
        return (pat / capital) * 100

    if kpi_name == "Debt Ratio":
        return (debt / assets) * 100

    if kpi_name == "Performance Improvement %":
        return pat.pct_change() * 100

    if kpi_name == "Asset Turnover Ratio":
        return revenue / assets

    if kpi_name == "Investment Coverage Ratio":
        return (pat / investments) * 100

    raise ValueError("Invalid KPI")

# -------------------------------------------------
# REGRESSION FORECAST
# -------------------------------------------------
def regression_forecast(series, target_year):

    series = series.dropna()

    base_year = series.index.min()
    X = (series.index - base_year).values.reshape(-1, 1)
    y = series.values

    model = LinearRegression()
    model.fit(X, y)

    prediction = model.predict([[target_year - base_year]])[0]

    return prediction, model.coef_[0], model.intercept_, base_year

# -------------------------------------------------
# AVAILABLE METRICS & KPIs
# -------------------------------------------------
options = {
    # Base Metrics
    "Total Revenue": lambda: metric_series("Total Revenue"),
    "Operating Profit (EBIT)": lambda: metric_series("Operating Profit (EBIT)"),
    "Net Profit (PAT)": lambda: metric_series("Net Profit (PAT)"),
    "Total Assets": lambda: metric_series("Total Assets"),
    "Total Debt": lambda: metric_series("Total Debt"),
    "Capital Employed": lambda: metric_series("Capital Employed"),
    "Total Investments": lambda: metric_series("Total Investments"),

    # KPIs
    "Operating Margin %": lambda: calculate_kpi("Operating Margin %"),
    "Net Profit Margin %": lambda: calculate_kpi("Net Profit Margin %"),
    "ROI %": lambda: calculate_kpi("ROI %"),
    "Debt Ratio": lambda: calculate_kpi("Debt Ratio"),
    "Performance Improvement %": lambda: calculate_kpi("Performance Improvement %"),
    "Asset Turnover Ratio": lambda: calculate_kpi("Asset Turnover Ratio"),
    "Investment Coverage Ratio": lambda: calculate_kpi("Investment Coverage Ratio")
}
# -------------------------------------------------
# DASHBOARD ENTRY FUNCTION 
# -------------------------------------------------
def run_finance_forecast(metric_name, target_year):
    """
    Dashboard-callable forecast function for Finance (metrics only)
    """
    # Filter metric
    series_df = df[df["metric"].str.strip() == metric_name].copy()
    series_df["value"] = pd.to_numeric(series_df["value"], errors="coerce")
    series_df = series_df.dropna(subset=["value", "year"])

    if series_df.empty:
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

    # Regression on actual years
    years = series_df["year"].values
    values = series_df["value"].values
    base_year = years.min()
    X = (years - base_year).reshape(-1, 1)
    y = values

    model = LinearRegression()
    model.fit(X, y)

    forecast_value = model.predict(np.array([[target_year - base_year]]))[0]
    slope = model.coef_[0]
    intercept = model.intercept_

    series = pd.Series(values, index=years)

    return {
        "metric": metric_name,
        "year": target_year,
        "forecast_value": round(forecast_value, 2),
        "trend": "Increasing" if slope > 0 else "Decreasing",
        "equation": f"Value = {slope:.4f} × (Year − {base_year}) + {intercept:.2f}",
        "slope": slope,
        "intercept": intercept,
        "base_year": int(base_year),
        "series": series
    }

# -----------------------------
# Helper function for Forecast dropdown
# -----------------------------
def get_finance_metrics():
    """
    Returns a sorted list of all unique Finance metrics
    """
    # df must exist in this module as in your current Finance_KPI.py
    return sorted(df["metric"].dropna().unique())
