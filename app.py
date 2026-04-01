#streamlit run app.py
import streamlit as st
import plotly.graph_objects as go

# -----------------------------
# IMPORT DEPARTMENT MODULES
# -----------------------------
from HR.HR_KPI import get_hr_kpis
from HR.HR_Forecast import run_hr_forecast

from Finance.Finance_KPI import get_finance_kpis
from Finance.Finance_Forecast import run_finance_forecast

from Marketing.Marketing_KPI import get_marketing_kpis
from Marketing.Marketing_Forecast import run_marketing_forecast

from Operations.Operations_KPI import get_operations_kpis
from Operations.Operations_Forecast import run_operations_forecast

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Enterprise Dashboard", layout="wide")
st.markdown("## Enterprise Analytics Dashboard ")
st.markdown(
    "<span style='color:gray'>Integrated KPI Monitoring & Forecasting Platform</span>",
    unsafe_allow_html=True
)
st.divider()

st.markdown(
    """
    <style>
    .kpi-card {
        background-color: #f5f6f8;
        padding: 16px;
        border-radius: 12px;
        box-shadow: 0px 2px 6px rgba(0,0,0,0.08);
        margin-bottom: 16px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <style>
    .badge {
        display: inline-block;
        padding: 4px 10px;
        font-size: 12px;
        font-weight: 600;
        border-radius: 12px;
        background-color: #e0e0e0;
        color: #333;
        margin-left: 8px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# MAIN MODE SELECTION
# -----------------------------
st.sidebar.header("Dashboard Controls")

mode = st.sidebar.radio(
    "Mode",
    ["KPI Analysis", "Forecasting"],
    index=0
)
# -----------------------------
# KPI GRAPHS & ANALYSIS
# -----------------------------
if mode == "KPI Analysis":

    department = st.sidebar.selectbox(
        "Department",
        ["Finance", "HR", "Operations", "Marketing"]
    )

    dept_kpi_map = {
        "Marketing": get_marketing_kpis,
        "Operations": get_operations_kpis,
        "HR": get_hr_kpis,
        "Finance": get_finance_kpis
    }

    st.subheader(f"{department} Performance Overview")
    st.caption("Traffic-light benchmarking & KPI trends")

    kpis = dept_kpi_map[department]()

    cols = st.columns(2)
    for i, (name, fig) in enumerate(kpis.items()):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                st.plotly_chart(fig, width="stretch")

# -----------------------------
# FORECASTING MODE
# -----------------------------
if mode == "Forecasting":

    department = st.sidebar.selectbox(
        "Department",
        ["Finance", "HR", "Operations", "Marketing"]
    )

    dept_forecast_map = {
        "Marketing": run_marketing_forecast,
        "Operations": run_operations_forecast,
        "HR": run_hr_forecast,
        "Finance": run_finance_forecast
    }

    # Load metrics dynamically
    if department == "Finance":
        from Finance.Finance_Forecast import df as finance_df
        metrics = sorted(finance_df["metric"].dropna().unique())
    else:
        dept_data_map = {
            "Marketing": run_marketing_forecast.__globals__["df"],
            "Operations": run_operations_forecast.__globals__["df"],
            "HR": run_hr_forecast.__globals__["df"]
        }
        metrics = sorted(dept_data_map[department]["metric"].dropna().unique())

    # -----------------------------
    # Remove Revenue Share metrics for Marketing
    # -----------------------------
    if department == "Marketing":
        metrics = [m for m in metrics if "Revenue Share" not in m]

    st.subheader("Forecast Configuration")

    c1, c2 = st.columns(2)
    with c1:
        metric = st.selectbox("Metric", metrics)
    with c2:
        year = st.number_input("Forecast Year", 2025, 2050, 2030)

    st.divider()

    if st.button("Run Forecast", width="stretch"):

        result = dept_forecast_map[department](metric, year)

        if result["series"].empty:
            st.warning(f"No data available for {metric}")
        else:
            st.subheader("Forecast Results")

            m1, m2, m3 = st.columns(3)
            m1.metric("Forecast Value", result["forecast_value"])
            m2.metric("Trend", result["trend"])
            m3.metric("Year", result["year"])

            with st.expander("Regression Equation"):
                st.code(result["equation"])

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=result["series"].index,
                y=result["series"].values,
                mode="lines+markers",
                name="Historical"
            ))
            fig.add_trace(go.Scatter(
                x=[result["year"]],
                y=[result["forecast_value"]],
                mode="markers",
                marker=dict(size=14, symbol="star", color="red"),
                name="Forecast"
            ))

            fig.update_layout(
                title=f"{metric} Forecast",
                xaxis_title="Year",
                yaxis_title="Value",
                legend_orientation="h"
            )

            st.plotly_chart(fig, width="stretch")