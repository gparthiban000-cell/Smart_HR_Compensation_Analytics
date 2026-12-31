import streamlit as st

from utils.api_client import get_deleted_employees


def show_deleted_employees():
    st.title("🗑️ Deleted Employees")
    st.caption("M&P Solutions | Archived Employee Records")
    st.divider()

    try:
        df = get_deleted_employees()
    except Exception as error:
        st.error(f"Unable to load deleted employees from FastAPI: {error}")
        return

    if df.empty:
        st.info("No deleted employee records available.")
        return

    col1, col2 = st.columns(2)
    col1.metric("Total Deleted Employees", len(df))
    departments = df["Department_ID"].nunique() if "Department_ID" in df.columns else 0
    col2.metric("Departments", departments)
    st.divider()

    st.subheader("Deleted Employee Records")
    search = st.text_input(
        "Search Employee ID or Name",
        placeholder="Enter employee ID or name...",
    )
    if search:
        id_mask = (
            df["Employee_ID"].astype(str).str.contains(search, case=False, na=False)
            if "Employee_ID" in df.columns else False
        )
        name_mask = (
            df["Employee_Name"].astype(str).str.contains(search, case=False, na=False)
            if "Employee_Name" in df.columns else False
        )
        df = df[id_mask | name_mask]

    st.dataframe(df, use_container_width=True, hide_index=True)
    st.caption(f"Showing {len(df)} deleted employee records")
