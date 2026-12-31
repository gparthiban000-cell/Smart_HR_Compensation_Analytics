
import streamlit as st
import plotly.express as px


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

    st.title("Bonus & Incentive Analysis")

    st.write(
        "Understand how bonus payments are distributed by type, "
        "department and performance category."
    )

    # ==========================================
    # LOAD BONUS DATA
    # ==========================================

    b = (
        data["bonus"]
        .merge(data["employee"], on="Employee_ID", how="left")
        .merge(data["department"], on="Department_ID", how="left")
    )

    if b.empty:
        st.info("No bonus records match the selected filters.")
        return

    # ==========================================
    # BONUS KPI SUMMARY
    # ==========================================

    st.subheader("Bonus Performance Summary")

    total_bonus = b["Bonus_Amount_INR"].sum()
    transactions = len(b)
    average_bonus = b["Bonus_Amount_INR"].mean()

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Total Bonus Paid",
        f"₹{total_bonus:,.0f}"
    )

    k2.metric(
        "Bonus Transactions",
        f"{transactions:,}"
    )

    k3.metric(
        "Average Bonus",
        f"₹{average_bonus:,.0f}"
    )

    st.divider()

    # ==========================================
    # DEPARTMENT BONUS DISTRIBUTION
    # ==========================================

    st.subheader("Department-wise Bonus Distribution")

    st.caption(
        "Explore how total incentive payments are distributed "
        "across departments."
    )

    dept = (
        b.groupby("Department_Name", as_index=False)
        ["Bonus_Amount_INR"]
        .sum()
        .sort_values(
            "Bonus_Amount_INR",
            ascending=False
        )
    )

    fig = px.treemap(
        dept,
        path=["Department_Name"],
        values="Bonus_Amount_INR",
        color="Bonus_Amount_INR",
        color_continuous_scale="Viridis"
    )

    fig.update_layout(
        height=480,
        margin=dict(l=15, r=15, t=25, b=20)
    )

    fig = apply_chart_theme(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # BONUS TYPE & PERFORMANCE ANALYSIS
    # ==========================================

    st.subheader("Incentive Analysis")

    left, right = st.columns(2)

    # ==========================================
    # BONUS CONTRIBUTION BY TYPE
    # ==========================================

    with left:

        st.caption("Bonus contribution by type")

        bytype = (
            b.groupby("Bonus_Type", as_index=False)
            ["Bonus_Amount_INR"]
            .sum()
        )

        fig = px.pie(
            bytype,
            names="Bonus_Type",
            values="Bonus_Amount_INR",
            hole=0.5
        )

        fig.update_layout(
            height=420,
            margin=dict(l=10, r=10, t=25, b=20),
            legend=dict(
                orientation="h",
                y=-0.15
            )
        )

        fig = apply_chart_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ==========================================
    # BONUS BY PERFORMANCE CATEGORY
    # ==========================================

    with right:

        st.caption("Bonus paid by performance category")

        perf = (
            b.groupby("Performance_Category", as_index=False)
            ["Bonus_Amount_INR"]
            .sum()
        )

        fig = px.bar(
            perf,
            x="Performance_Category",
            y="Bonus_Amount_INR",
            color="Performance_Category",
            labels={
                "Bonus_Amount_INR": "Bonus amount (INR)"
            }
        )

        fig.update_layout(
            height=420,
            margin=dict(l=15, r=15, t=25, b=20)
        )

        fig = apply_chart_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()


    # ==========================================
    # BONUS TRANSACTION DETAILS
    # ==========================================

    st.subheader("Bonus Transaction Details")

    st.caption(
        "Detailed employee-level incentive payment records."
    )

    # Prepare transaction records
    bonus_records = b[
        [
            "Bonus_ID",
            "Employee_ID",
            "Employee_Name",
            "Department_Name",
            "Bonus_Type",
            "Bonus_Amount_INR",
            "Bonus_Date",
            "Performance_Category"
        ]
    ].copy()

    # ==========================================
    # TRANSACTION FILTERS
    # ==========================================

    st.markdown("### 🔎 Filter Bonus Transactions")

    f1, f2, f3, f4 = st.columns(4)

    with f1:
        departments = ["All Departments"] + sorted(
            bonus_records["Department_Name"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_department = st.selectbox(
            "Department",
            departments,
            key="bonus_transaction_department"
        )

    with f2:
        bonus_types = ["All Types"] + sorted(
            bonus_records["Bonus_Type"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_type = st.selectbox(
            "Bonus Type",
            bonus_types,
            key="bonus_transaction_type"
        )

    with f3:
        performance_categories = ["All Categories"] + sorted(
            bonus_records["Performance_Category"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_performance = st.selectbox(
            "Performance Category",
            performance_categories,
            key="bonus_transaction_performance"
        )

    with f4:
        employees = ["All Employees"] + sorted(
            bonus_records["Employee_Name"]
            .dropna()
            .unique()
            .tolist()
        )

        selected_employee = st.selectbox(
            "Employee",
            employees,
            key="bonus_transaction_employee"
        )

    # ==========================================
    # APPLY SELECTED FILTERS
    # ==========================================

    if selected_department != "All Departments":
        bonus_records = bonus_records[
            bonus_records["Department_Name"] == selected_department
        ]

    if selected_type != "All Types":
        bonus_records = bonus_records[
            bonus_records["Bonus_Type"] == selected_type
        ]

    if selected_performance != "All Categories":
        bonus_records = bonus_records[
            bonus_records["Performance_Category"] == selected_performance
        ]

    if selected_employee != "All Employees":
        bonus_records = bonus_records[
            bonus_records["Employee_Name"] == selected_employee
        ]

    # ==========================================
    # FILTERED RECORD COUNT
    # ==========================================

    st.markdown("---")

    st.metric(
        "Matching Bonus Transactions",
        f"{len(bonus_records):,}"
    )

    # ==========================================
    # DISPLAY FILTERED TABLE
    # ==========================================

    bonus_records = bonus_records.sort_values(
        "Bonus_Date",
        ascending=False
    )

    if bonus_records.empty:

        st.warning("No bonus transactions match the selected filters.")

    else:

        st.dataframe(
            bonus_records,
            use_container_width=True,
            hide_index=True
        )

