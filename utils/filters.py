
import streamlit as st
import pandas as pd


def sidebar_filters(data):

    st.sidebar.header("Dashboard Filters")

    employees = data["employee"].copy()

    # Department Filter
    departments = ["All"] + sorted(
        data["department"]["Department_Name"].dropna().unique().tolist()
    )

    selected_department = st.sidebar.selectbox(
        "Department", departments
    )

    # Gender Filter
    genders = ["All"] + sorted(
        employees["Gender"].dropna().unique().tolist()
    )

    selected_gender = st.sidebar.selectbox(
        "Gender", genders
    )

    # Employment Status Filter
    statuses = ["All"] + sorted(
        employees["Employment_Status"].dropna().unique().tolist()
    )

    selected_status = st.sidebar.selectbox(
        "Employment status", statuses
    )

    # =====================================
    # DATE FILTER
    # =====================================

    st.sidebar.markdown("### Date Filter")

    employees["Joining_Date"] = pd.to_datetime(
        employees["Joining_Date"], errors="coerce"
    )

    valid_dates = employees["Joining_Date"].dropna()

    selected_dates = ()

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        # Date Filter Styling
        st.sidebar.markdown("""
        <style>
        [data-testid="stSidebar"] [data-testid="stDateInput"] input {
            background-color: #000000 !important;
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            border: 1px solid #C49A45 !important;
            border-radius: 10px !important;
            min-height: 48px !important;
            font-size: 15px !important;
        }
        /* Date Label */
        [data-testid="stSidebar"] [data-testid="stDateInput"] label {
             color: #E8D5A8 !important;
        }

        [data-testid="stSidebar"] [data-testid="stDateInput"] label {
            color: #FFFFFF !important;
        }
        </style>
        """, unsafe_allow_html=True)

        selected_dates = st.sidebar.date_input(
            "Select Joining Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

    # Return Filters
    return (
        selected_department,
        selected_gender,
        selected_status,
        selected_dates
    )


# =====================================
# APPLY FILTERS
# =====================================

def filter_frames(data, selections):

    dept, gender, status, selected_dates = selections

    emp = data["employee"].copy()

    emp["Joining_Date"] = pd.to_datetime(
        emp["Joining_Date"], errors="coerce"
    )

    # Department Filter
    if dept != "All":

        dep_id = data["department"].loc[
            data["department"]["Department_Name"] == dept,
            "Department_ID"
        ]

        emp = emp[emp["Department_ID"].isin(dep_id)]

    # Gender Filter
    if gender != "All":
        emp = emp[emp["Gender"] == gender]

    # Employment Status Filter
    if status != "All":
        emp = emp[emp["Employment_Status"] == status]

    # Date Filter
    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

        emp = emp[
            (emp["Joining_Date"].dt.date >= start_date) &
            (emp["Joining_Date"].dt.date <= end_date)
        ]

    # Filter Related Datasets
    ids = set(emp["Employee_ID"])

    result = {k: v.copy() for k, v in data.items()}

    result["employee"] = emp

    for key in ["salary", "bonus", "performance", "payroll"]:

        result[key] = result[key][
            result[key]["Employee_ID"].isin(ids)
        ].copy()

    result["department"] = data["department"].copy()

    return result
