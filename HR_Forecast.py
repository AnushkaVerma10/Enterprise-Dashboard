import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.linear_model import LinearRegression


# =================================================
# DATABASE CONNECTION
# =================================================
engine = create_engine(
    "mysql+mysqlconnector://hruser:hr123@localhost/project_db"
)


# =================================================
# LOAD HR DATA
# =================================================
df = pd.read_sql(
    "SELECT year, metric, stage, value FROM department_metrics WHERE department='HR'",
    engine
)

df["year"] = df["year"].astype(int)


# =================================================
# HELPER: METRIC SERIES
# =================================================
def metric_series(metric, stage=None):
    data = df[df["metric"] == metric]
    if stage:
        data = data[data["stage"] == stage]
    return data.groupby("year")["value"].mean().sort_index()


# =================================================
# REGRESSION FORECAST
# =================================================
def regression_forecast(series, year):
    series = series.dropna()

    base_year = series.index.min()
    X = (series.index - base_year).values.reshape(-1, 1)
    y = series.values

    model = LinearRegression()
    model.fit(X, y)

    pred = model.predict([[year - base_year]])[0]
    return pred, model.coef_[0], model.intercept_, base_year


# =================================================
# FORECAST OPTIONS (HR METRICS ONLY)
# =================================================
options = {
    "Average Performance Score (Post Training)": lambda: metric_series(
        "Average Performance Score (Post Training)"
    ),
    "Avg Billable Hours per Employee per Month": lambda: metric_series(
        "Avg Billable Hours per Employee per Month"
    ),
    "Defects per 1,000 Units / LOC": lambda: metric_series(
        "Defects per 1,000 Units / LOC"
    ),
    "Employees Performance Improvement Percentage": lambda: metric_series(
        "Employees Performance Improvement Percentage"
    ),
    "Employees Trained": lambda: metric_series("Employees Trained"),
    "Headcount": lambda: metric_series("Headcount"),
    "KPI Achievement Percentage": lambda: metric_series(
        "KPI Achievement Percentage"
    ),
    "Performance Score": lambda: metric_series("Performance Score"),
    "Productivity Improvement (After Training)": lambda: metric_series(
        "Productivity Improvement (After Training)"
    ),
    "Revenue": lambda: metric_series("Revenue"),
    "Revenue per Employee": lambda: metric_series("Revenue per Employee"),
    "Total Employees": lambda: metric_series("Total Employees"),
    "Training Coverage": lambda: metric_series("Training Coverage"),
    "Training Completion Rate": lambda: metric_series(
        "Training Completion Rate"
    ),
}


# =================================================
# DASHBOARD-CALLABLE FORECAST FUNCTION
# =================================================
def run_hr_forecast(metric_name, target_year):
    series = pd.to_numeric(options[metric_name](), errors="coerce").dropna()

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
