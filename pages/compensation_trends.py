
import streamlit as st
import plotly.express as px
import numpy as np
import pandas as pd

from utils.data_loader import prepare_payroll


# ==========================================
# COMMON CHART THEME
# ==========================================

def apply_chart_theme(fig):

    fig.update_layout(
        template="hr_dark",
        paper_bgcolor="#211E19",
        plot_bgcolor="#29251F",

        font=dict(
            family="Inter, Segoe UI, Arial, sans-serif",
            color="#FFFFFF",
            size=14
        ),

        title=dict(
            font=dict(color="#FFFFFF", size=19)
        ),

        legend=dict(
            bgcolor="#29251F",
            font=dict(color="#FFFFFF", size=13)
        ),

        hoverlabel=dict(
            bgcolor="#211E19",
            bordercolor="#C6A15B",
            font=dict(color="#FFFFFF", size=13)
        )
    )

    fig.update_xaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    fig.update_yaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    fig.update_traces(
        textfont=dict(color="#FFFFFF", size=13)
    )

    return fig


def show(data):

    # ==========================================
    # PAGE HEADER
    # ==========================================

    st.title("Compensation Trends & Forecast")

    st.write(
        "Review historical monthly payroll and create a simple "
        "trend-based estimate for upcoming months."
    )

    # ==========================================
    # LOAD PAYROLL DATA
    # ==========================================

    p = prepare_payroll(data)

    if p.empty:
        st.info("No payroll records match the selected filters.")
        return

    monthly = (
        p.groupby("Payroll_Month", as_index=False)
        .agg(
            Gross_Payroll=("Gross_Salary_Before_Bonus_INR", "sum"),
            Net_Payments=("Net_Payment_INR", "sum"),
            Bonus=("Bonus_Amount_INR", "sum")
        )
        .sort_values("Payroll_Month")
    )

    # ==========================================
    # HISTORICAL PAYROLL SUMMARY
    # ==========================================

    st.subheader("Historical Payroll Summary")

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Total Gross Payroll",
        f"₹{monthly['Gross_Payroll'].sum():,.0f}"
    )

    k2.metric(
        "Average Monthly Payroll",
        f"₹{monthly['Gross_Payroll'].mean():,.0f}"
    )

    k3.metric(
        "Payroll Months",
        f"{len(monthly):,}"
    )

    st.divider()

    # ==========================================
    # HISTORICAL MONTHLY PAYROLL
    # ==========================================

    st.subheader("Historical Monthly Payroll")

    st.caption(
        "Track monthly gross payroll and net payments "
        "over the selected reporting period."
    )

    fig = px.line(
        monthly,
        x="Payroll_Month",
        y=["Gross_Payroll", "Net_Payments"],
        markers=True,
        labels={
            "value": "Amount (INR)",
            "Payroll_Month": "Month",
            "variable": "Measure"
        }
    )

    fig.update_layout(
        height=450,
        margin=dict(l=15, r=15, t=25, b=20)
    )

    fig = apply_chart_theme(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # FORECAST SETTINGS
    # ==========================================

    st.subheader("Payroll Forecast Settings")

    months = st.slider(
        "Forecast months",
        min_value=1,
        max_value=12,
        value=3
    )

    if len(monthly) < 3:
        st.info(
            "At least three months of payroll history "
            "are required for a trend estimate."
        )
        return

    # ==========================================
    # LINEAR TREND FORECAST
    # ==========================================

    y = monthly["Gross_Payroll"].to_numpy(dtype=float)

    x = np.arange(len(y), dtype=float)

    slope, intercept = np.polyfit(x, y, 1)

    future_x = np.arange(
        len(y),
        len(y) + months,
        dtype=float
    )

    pred = np.maximum(
        0,
        slope * future_x + intercept
    )

    last = monthly["Payroll_Month"].max()

    future_dates = pd.date_range(
        last + pd.offsets.MonthBegin(1),
        periods=months,
        freq="MS"
    )

    forecast = pd.DataFrame({
        "Payroll_Month": future_dates,
        "Gross_Payroll": pred,
        "Type": "Trend estimate"
    })

    history = monthly[
        ["Payroll_Month", "Gross_Payroll"]
    ].copy()

    history["Type"] = "Actual"

    combined = pd.concat(
        [history, forecast],
        ignore_index=True
    )

    # ==========================================
    # ACTUAL VS FORECAST
    # ==========================================

    st.subheader("Actual vs Forecast Payroll")

    st.caption(
        "Compare historical gross payroll with the estimated "
        "payroll for upcoming months."
    )

    fig = px.line(
        combined,
        x="Payroll_Month",
        y="Gross_Payroll",
        color="Type",
        markers=True,
        labels={
            "Gross_Payroll": "Gross payroll (INR)",
            "Payroll_Month": "Month"
        }
    )

    fig.update_layout(
        height=450,
        margin=dict(l=15, r=15, t=25, b=20)
    )

    fig = apply_chart_theme(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # FORECAST RESULTS
    # ==========================================

    st.subheader("Upcoming Payroll Estimates")

    st.dataframe(
        forecast.style.format({
            "Gross_Payroll": "₹{:,.0f}"
        }),
        use_container_width=True,
        hide_index=True
    )

    # ==========================================
    # FORECAST LIMITATION
    # ==========================================

    st.warning(
        "This is a basic linear trend estimate, not a guaranteed "
        "payroll forecast. It does not model hiring, resignations, "
        "increments, seasonality or policy changes."
    )
