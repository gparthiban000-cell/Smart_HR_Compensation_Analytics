import pandas as pd
import streamlit as st

from utils.api_client import get_employees, get_tables


@st.cache_data(ttl=60)
def _load_supporting_tables():
    """Load non-employee tables through FastAPI."""
    data = get_tables()

    date_columns = {
        "payroll": ["Payroll_Month"],
        "bonus": ["Bonus_Date"],
        "salary": ["Effective_From", "Effective_To"],
    }
    for table, columns in date_columns.items():
        for column in columns:
            if column in data[table].columns:
                data[table][column] = pd.to_datetime(
                    data[table][column], errors="coerce"
                )
    return data


def load_data():
    """Always fetch employees from FastAPI; supporting tables stay cached."""
    try:
        data = _load_supporting_tables().copy()
        data["employee"] = get_employees()
        if "Joining_Date" in data["employee"].columns:
            data["employee"]["Joining_Date"] = pd.to_datetime(
                data["employee"]["Joining_Date"], errors="coerce"
            )
        return data
    except Exception as error:
        st.error(f"Data Loading Error: {error}")
        return {}


def prepare_payroll(data):
    return (
        data["payroll"]
        .merge(data["employee"], on="Employee_ID", how="left")
        .merge(data["department"], on="Department_ID", how="left")
    )


def prepare_salary(data):
    return (
        data["salary"]
        .merge(data["employee"], on="Employee_ID", how="left")
        .merge(data["department"], on="Department_ID", how="left")
    )
