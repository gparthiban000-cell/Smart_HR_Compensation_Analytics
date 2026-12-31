
import streamlit as st
import pandas as pd
import plotly.express as px


# ==========================================
# PLOTLY CHART THEME
# ==========================================

def apply_chart_theme(fig):

    fig.update_layout(
        template="hr_dark",

        # Transparent background for glassmorphism
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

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
            bgcolor="rgba(0,0,0,0)",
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
        ),

        margin=dict(l=35, r=25, t=55, b=40)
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

    return fig


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_salary_column(columns, possible_names):

    for name in possible_names:

        if name in columns:
            return name

    return None


def format_salary(value):

    if pd.isna(value):
        return "N/A"

    return f"₹{value:,.0f}"


# ==========================================
# SALARY HISTORY PAGE
# ==========================================

def show_salary_history(data):

    # ==========================================
    # PAGE HEADER
    # ==========================================

    st.title("Employee Salary History")

    st.caption(
        "M&P Solutions | Salary Progression and Historical Analysis"
    )

    st.divider()

    # ==========================================
    # DATA VALIDATION
    # ==========================================

    if (
        not isinstance(data, dict)
        or "employee" not in data
        or "salary" not in data
    ):

        st.error(
            "Employee or salary data is not available."
        )

        return

    employees = data["employee"].copy()
    salary = data["salary"].copy()

    if employees.empty or salary.empty:

        st.warning(
            "No employee or salary records found."
        )

        return

    required_employee_columns = [
        "Employee_ID",
        "Employee_Name"
    ]

    missing_employee_columns = [
        col for col in required_employee_columns
        if col not in employees.columns
    ]

    if missing_employee_columns:

        st.error(
            f"Missing employee columns: {missing_employee_columns}"
        )

        return

    if "Employee_ID" not in salary.columns:

        st.error(
            "Employee_ID is missing from the salary table."
        )

        return

    # ==========================================
    # EMPLOYEE SELECTION
    # ==========================================

    st.subheader("👤 Select Employee")

    employee_options = employees[
        ["Employee_ID", "Employee_Name"]
    ].drop_duplicates().copy()

    employee_options["Display"] = (
        employee_options["Employee_ID"].astype(str)
        + " - "
        + employee_options["Employee_Name"].astype(str)
    )

    selected_employee = st.selectbox(
        "Choose Employee",
        employee_options["Display"].tolist()
    )

    selected_row = employee_options[
        employee_options["Display"] == selected_employee
    ].iloc[0]

    selected_id = selected_row["Employee_ID"]

    employee_name = selected_row["Employee_Name"]

    # ==========================================
    # FILTER SALARY HISTORY
    # ==========================================

    history = salary[
        salary["Employee_ID"].astype(str)
        == str(selected_id)
    ].copy()

    if history.empty:

        st.warning(
            "No salary history available for this employee."
        )

        return

    # ==========================================
    # DATE CONVERSION
    # ==========================================

    if "Effective_From" in history.columns:

        history["Effective_From"] = pd.to_datetime(
            history["Effective_From"],
            errors="coerce"
        )

    if "Effective_To" in history.columns:

        history["Effective_To"] = pd.to_datetime(
            history["Effective_To"],
            errors="coerce"
        )

    if "Effective_From" in history.columns:

        history = history.sort_values(
            "Effective_From",
            ascending=True,
            na_position="first"
        )

    # ==========================================
    # IDENTIFY SALARY COLUMN NAMES
    # ==========================================

    gross_column = get_salary_column(
        history.columns,
        [
            "Gross_Salary_INR",
            "Gross_Salary_Before_Bonus_INR"
        ]
    )

    net_column = get_salary_column(
        history.columns,
        [
            "Net_Salary_INR",
            "Net_Payment_INR"
        ]
    )

    deduction_column = get_salary_column(
        history.columns,
        [
            "Deductions_INR",
            "Total_Deductions_INR"
        ]
    )

    # ==========================================
    # CONVERT SALARY VALUES TO NUMERIC
    # ==========================================

    salary_columns = [
        "Basic_Salary_INR",
        "HRA_INR",
        "DA_INR",
        "Other_Allowances_INR",
        "Gross_Salary_INR",
        "Gross_Salary_Before_Bonus_INR",
        "Deductions_INR",
        "Total_Deductions_INR",
        "Net_Salary_INR",
        "Net_Payment_INR"
    ]

    for column in salary_columns:

        if column in history.columns:

            history[column] = pd.to_numeric(
                history[column],
                errors="coerce"
            )

    # ==========================================
    # SALARY OVERVIEW
    # ==========================================

    st.divider()

    st.subheader(
        f"💰 Salary Overview - {employee_name}"
    )

    latest = history.iloc[-1]

    basic = latest.get(
        "Basic_Salary_INR",
        None
    )

    gross = (
        latest[gross_column]
        if gross_column is not None
        else None
    )

    net = (
        latest[net_column]
        if net_column is not None
        else None
    )

    col1, col2, col3 = st.columns(
        3,
        gap="large"
    )

    col1.metric(
        "Latest Basic Salary",
        format_salary(basic)
    )

    col2.metric(
        "Latest Gross Salary",
        format_salary(gross)
    )

    col3.metric(
        "Latest Net Payment",
        format_salary(net)
    )

    # ==========================================
    # COMPLETE SALARY HISTORY
    # ==========================================

    st.divider()

    st.subheader("📋 Complete Salary History")

    display_columns = [
        "Salary_Year",
        "Effective_From",
        "Effective_To",
        "Basic_Salary_INR",
        "HRA_INR",
        "DA_INR",
        "Other_Allowances_INR",
        gross_column,
        deduction_column,
        net_column
    ]

    # Remove unavailable columns and duplicates

    available_columns = list(dict.fromkeys([
        col for col in display_columns
        if col is not None and col in history.columns
    ]))

    if available_columns:

        st.dataframe(
            history[available_columns],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No salary columns are available to display."
        )

    # ==========================================
    # SALARY PROGRESSION
    # ==========================================

    st.divider()

    st.subheader("📈 Salary Progression")

    available_metrics = [
        column for column in [
            "Basic_Salary_INR",
            gross_column,
            net_column
        ]
        if column is not None
        and column in history.columns
    ]

    available_metrics = list(dict.fromkeys(available_metrics))

    if available_metrics:

        chart_metric = st.selectbox(
            "Select Salary Component",
            available_metrics,
            format_func=lambda x: (
                x.replace("_INR", "")
                .replace("_", " ")
            )
        )

        if "Effective_From" in history.columns:

            chart_data = history.dropna(
                subset=[
                    "Effective_From",
                    chart_metric
                ]
            )

            if not chart_data.empty:

                fig = px.line(
                    chart_data,
                    x="Effective_From",
                    y=chart_metric,
                    markers=True,
                    title=chart_metric.replace(
                        "_INR", ""
                    ).replace("_", " "),
                    labels={
                        "Effective_From": "Effective Date",
                        chart_metric: "Amount (INR)"
                    }
                )

                fig.update_traces(
                    line=dict(
                        width=3,
                        color="#F5B942"
                    ),

                    marker=dict(
                        size=10,
                        color="#E8D5A3",
                        line=dict(
                            width=2,
                            color="#C6A15B"
                        )
                    ),

                    hovertemplate=(
                        "Date: %{x|%d %b %Y}"
                        "<br>Amount: ₹%{y:,.0f}"
                        "<extra></extra>"
                    )
                )

                fig.update_layout(
                    height=420,
                    hovermode="x unified"
                )

                fig = apply_chart_theme(fig)

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "Not enough valid data to display this chart."
                )

        else:

            st.info(
                "Effective_From date is unavailable."
            )

    else:

        st.info(
            "No salary components are available for the chart."
        )

    # ==========================================
    # SALARY CHANGE ANALYSIS
    # ==========================================

    st.divider()

    st.subheader("📊 Salary Change Analysis")

    if (
        len(history) >= 2
        and gross_column is not None
    ):

        valid_history = history.dropna(
            subset=[gross_column]
        )

        if len(valid_history) >= 2:

            first_salary = valid_history.iloc[0][
                gross_column
            ]

            latest_salary = valid_history.iloc[-1][
                gross_column
            ]

            change = latest_salary - first_salary

            percentage = (
                (change / first_salary) * 100
                if first_salary != 0
                else 0
            )

            col1, col2, col3 = st.columns(
                3,
                gap="large"
            )

            col1.metric(
                "Starting Gross Salary",
                format_salary(first_salary)
            )

            col2.metric(
                "Latest Gross Salary",
                format_salary(latest_salary)
            )

            col3.metric(
                "Salary Change",
                format_salary(change),
                f"{percentage:.2f}%"
            )

        else:

            st.info(
                "Not enough valid gross salary values "
                "to calculate salary changes."
            )

    else:

        st.info(
            "Only one salary record is available, or "
            "the gross salary column is missing."
        )

    # ==========================================
    # DOWNLOAD SALARY HISTORY
    # ==========================================

    st.divider()

    st.subheader("📥 Export Salary History")

    csv = history.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "📥 Download Salary History",
        data=csv,
        file_name=f"{selected_id}_Salary_History.csv",
        mime="text/csv",
        use_container_width=True
    )
