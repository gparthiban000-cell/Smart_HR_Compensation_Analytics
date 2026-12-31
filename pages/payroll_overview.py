
import streamlit as st
import plotly.express as px

from utils.data_loader import prepare_payroll
from utils.formatting import inr


# ==========================================
# APPLY PROFESSIONAL DARK CHART THEME
# ==========================================


def apply_chart_theme(fig):

    # Main chart background and general text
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
            font=dict(
                color="#FFFFFF",
                size=19
            )
        ),

        legend=dict(
            bgcolor="#29251F",
            font=dict(
                color="#FFFFFF",
                size=13
            )
        ),

        hoverlabel=dict(
            bgcolor="#211E19",
            bordercolor="#C6A15B",
            font=dict(
                color="#FFFFFF",
                size=13
            )
        )
    )

    # X-axis text and gridlines
    fig.update_xaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    # Y-axis text and gridlines
    fig.update_yaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    # Pie chart labels and text
    fig.update_traces(
        textfont=dict(
            color="#FFFFFF",
            size=13
        ),
        selector=dict(type="pie")
    )

    return fig


def show(data):

    # ==========================================
    # PAGE HEADER
    # ==========================================

    st.title("Payroll Overview")

    st.write(
        "A high-level view of payroll cost, take-home "
        "payments and payment status."
    )

    p = prepare_payroll(data)

    if p.empty:
        st.info("No payroll records match the selected filters.")
        return

    # ==========================================
    # EXISTING CALCULATIONS
    # ==========================================

    gross = p["Gross_Salary_Before_Bonus_INR"].sum()
    bonus = p["Bonus_Amount_INR"].sum()
    deductions = p["Total_Deductions_INR"].sum()
    net = p["Net_Payment_INR"].sum()

    employees = data["employee"]["Employee_ID"].nunique()

    # ==========================================
    # MONTHLY PAYROLL DATA
    # ==========================================

    monthly = (
        p.groupby("Payroll_Month", as_index=False)
        .agg(
            Gross_Payroll=(
                "Gross_Salary_Before_Bonus_INR", "sum"
            ),
            Net_Payments=("Net_Payment_INR", "sum"),
            Bonus=("Bonus_Amount_INR", "sum")
        )
    )

    # ==========================================
    # EXECUTIVE FINANCIAL SUMMARY
    # ==========================================

    st.subheader("Financial Overview")

    main_col, side_col = st.columns(
        [1.5, 1],
        gap="large"
    )

    with main_col:

        with st.container(border=True):

            st.caption("TOTAL GROSS PAYROLL")

            st.markdown(
                f"""
                <div style="
                    font-size:38px;
                    font-weight:800;
                    color:#C6A15B;
                    padding:8px 0 12px 0;
                ">
                    {inr(gross)}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.divider()

            metric_a, metric_b = st.columns(2)

            metric_a.metric(
                "Employees",
                f"{employees:,}"
            )

            metric_b.metric(
                "Bonus paid",
                inr(bonus)
            )

    with side_col:

        with st.container(border=True):

            st.caption("NET PAYMENTS")

            st.metric(
                "Take-home payments",
                inr(net)
            )

        with st.container(border=True):

            st.caption("TOTAL DEDUCTIONS")

            st.metric(
                "Payroll deductions",
                inr(deductions)
            )

    st.divider()

    # ==========================================
    # MONTHLY PAYROLL MOVEMENT
    # ==========================================

    st.subheader("Monthly payroll movement")

    fig_monthly = px.line(
        monthly,
        x="Payroll_Month",
        y=[
            "Gross_Payroll",
            "Net_Payments",
            "Bonus"
        ],
        markers=True,
        labels={
            "value": "Amount (INR)",
            "Payroll_Month": "Month",
            "variable": "Measure"
        }
    )

    fig_monthly.update_layout(
        height=390,
        hovermode="x unified",
        margin=dict(l=20, r=20, t=30, b=20),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0
        )
    )

    fig_monthly = apply_chart_theme(fig_monthly)

    st.plotly_chart(
        fig_monthly,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # DEPARTMENT AND PAYMENT ANALYSIS
    # ==========================================

    st.subheader("Department & Payment Analysis")

    department_col, payment_col = st.columns(
        [1.4, 0.8],
        gap="large"
    )

    # Department payroll

    with department_col:

        st.markdown("#### Gross payroll by department")

        dept = (
            p.groupby(
                "Department_Name",
                as_index=False
            )["Gross_Salary_Before_Bonus_INR"]
            .sum()
            .sort_values(
                "Gross_Salary_Before_Bonus_INR",
                ascending=True
            )
        )

        fig_dept = px.bar(
            dept,
            x="Gross_Salary_Before_Bonus_INR",
            y="Department_Name",
            color="Department_Name",
            orientation="h",
            labels={
                "Gross_Salary_Before_Bonus_INR":
                    "Gross payroll (INR)"
            }
        )

        fig_dept.update_layout(
            height=390,
            showlegend=False,
            margin=dict(l=15, r=15, t=25, b=20)
        )

        fig_dept = apply_chart_theme(fig_dept)

        st.plotly_chart(
            fig_dept,
            use_container_width=True
        )

    # Payment status

    with payment_col:

        st.markdown("#### Payment status")

        status = (
            p["Payment_Status"]
            .value_counts()
            .rename_axis("Payment_Status")
            .reset_index(name="Records")
        )

        fig_status = px.pie(
            status,
            names="Payment_Status",
            values="Records",
            hole=0.58
        )

        fig_status.update_layout(
            height=390,
            margin=dict(l=10, r=10, t=25, b=20),
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

        fig_status = apply_chart_theme(fig_status)

        st.plotly_chart(
            fig_status,
            use_container_width=True
        )

    st.divider()

    # ==========================================
    # PAYROLL RECORDS
    # ==========================================

    st.subheader("Payroll records")

    payroll_columns = [
        "Payroll_ID",
        "Employee_ID",
        "Employee_Name",
        "Department_Name",
        "Payroll_Month",
        "Gross_Salary_Before_Bonus_INR",
        "Bonus_Amount_INR",
        "Total_Deductions_INR",
        "Net_Payment_INR",
        "Payment_Status"
    ]

    payroll_table = p[payroll_columns].sort_values(
        "Payroll_Month",
        ascending=False
    )

    st.dataframe(
        payroll_table,
        use_container_width=True,
        hide_index=True
    )
