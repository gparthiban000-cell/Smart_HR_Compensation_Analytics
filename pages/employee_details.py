
import streamlit as st
import pandas as pd


def show(data):

    st.title("👥 Employee Details")
    st.caption("M&P Solutions | Employee Directory & Salary Information")

    if not data or "employee" not in data:
        st.error("Employee data is not available.")
        return

    # ---------------------------------
    # 1. LOAD EMPLOYEE DATA 
    # ---------------------------------

    employee = data["employee"].copy()

    if employee.empty:
        st.warning("No employees found in the database.")
        return

    # Add department name
    if "department" in data and "Department_ID" in employee.columns:

        department = data["department"].copy()

        if "Department_ID" in department.columns:

            employee = employee.merge(
                department,
                on="Department_ID",
                how="left",
                suffixes=("", "_Department")
            )

    # ---------------------------------
    # 2. EMPLOYEE METRICS
    # ---------------------------------

    total_employees = len(employee)

    if "Employment_Status" in employee.columns:

        active_employees = (
            employee["Employment_Status"]
            .astype(str)
            .str.lower()
            .eq("active")
            .sum()
        )

        inactive_employees = (
            employee["Employment_Status"]
            .astype(str)
            .str.lower()
            .eq("inactive")
            .sum()
        )

    else:
        active_employees = 0
        inactive_employees = 0

    department_col = next(
        (
            col for col in employee.columns
            if col.lower() in ["department_name", "department"]
        ),
        None
    )

    total_departments = (
        employee[department_col].nunique()
        if department_col
        else employee["Department_ID"].nunique()
        if "Department_ID" in employee.columns
        else 0
    )

    st.subheader("Employee Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Employees", f"{total_employees:,}")
    c2.metric("Active Employees", f"{active_employees:,}")
    c3.metric("Inactive Employees", f"{inactive_employees:,}")
    c4.metric("Departments", f"{total_departments:,}")

    st.divider()

    # ---------------------------------
    # 3. SEARCH AND FILTER
    # ---------------------------------

    st.subheader("🔍 Search & Filter Employees")

    search_col, dept_col, status_col = st.columns(3)

    with search_col:
        search = st.text_input(
            "Search Employee",
            placeholder="Enter name or Employee ID"
        )

    with dept_col:

        if department_col:
            departments = sorted(
                employee[department_col]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_department = st.selectbox(
                "Department",
                ["All Departments"] + departments
            )
        else:
            selected_department = "All Departments"

    with status_col:

        if "Employment_Status" in employee.columns:

            statuses = sorted(
                employee["Employment_Status"]
                .dropna()
                .astype(str)
                .unique()
            )

            selected_status = st.selectbox(
                "Employment Status",
                ["All Statuses"] + statuses
            )
        else:
            selected_status = "All Statuses"

    filtered = employee.copy()

    if search:

        mask = filtered.astype(str).apply(
            lambda col: col.str.contains(
                search,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        filtered = filtered[mask]

    if (
        selected_department != "All Departments"
        and department_col
    ):

        filtered = filtered[
            filtered[department_col].astype(str)
            == selected_department
        ]

    if (
        selected_status != "All Statuses"
        and "Employment_Status" in filtered.columns
    ):

        filtered = filtered[
            filtered["Employment_Status"].astype(str)
            == selected_status
        ]

    st.caption(f"Showing {len(filtered):,} matching employees")

    # ---------------------------------
    # 4. EMPLOYEE RECORDS
    # ---------------------------------

    st.divider()
    st.subheader("📋 Complete Employee Records")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Employee Details",
        data=csv,
        file_name="M_P_Solutions_Employee_Details.csv",
        mime="text/csv"
    )

    # ---------------------------------
    # 5. INDIVIDUAL EMPLOYEE PROFILE
    # ---------------------------------

    st.divider()
    st.subheader("👤 Individual Employee Profile")

    if "Employee_ID" not in employee.columns:
        st.warning("Employee_ID column is missing.")
        return

    available_employees = filtered["Employee_ID"].dropna().tolist()

    if not available_employees:
        st.info("No employees match your search.")
        return

    selected_id = st.selectbox(
        "Select Employee",
        available_employees,
        format_func=lambda x: (
            f"{x} - "
            f"{employee.loc[employee['Employee_ID'] == x, 'Employee_Name'].iloc[0]}"
            if "Employee_Name" in employee.columns
            and not employee.loc[
                employee["Employee_ID"] == x
            ].empty
            else str(x)
        ),
        key="employee_profile_select"
    )

    details = employee[
        employee["Employee_ID"] == selected_id
    ].iloc[0]

    with st.container(border=True):

        st.markdown(
            f"### {details.get('Employee_Name', 'Employee')}"
        )

        st.caption(f"Employee ID: {selected_id}")

        profile_cols = st.columns(3)

        important_fields = [
            "Gender",
            "Age",
            "Department_Name",
            "Job_Role",
            "Job_Level",
            "Experience_Years",
            "Joining_Date",
            "Employment_Status"
        ]

        for i, field in enumerate(important_fields):

            if field in employee.columns:

                value = details[field]

                if pd.isna(value):
                    value = "Not Available"

                profile_cols[i % 3].write(
                    f"**{field.replace('_', ' ')}**"
                )

                profile_cols[i % 3].write(str(value))

    # ---------------------------------
    # 6. EMPLOYEE SALARY DETAILS
    # ---------------------------------

    st.divider()
    st.subheader("💰 Employee Salary Information")

    if "salary" not in data:

        st.warning("Salary table is not available.")
        return

    salary = data["salary"].copy()

    if "Employee_ID" not in salary.columns:

        st.warning("Employee_ID column is missing from salary table.")
        return

    employee_salary = salary[
        salary["Employee_ID"] == selected_id
    ].copy()

    if employee_salary.empty:

        st.info("No salary records found for this employee.")

    else:

        if "Effective_From" in employee_salary.columns:

            employee_salary["Effective_From"] = pd.to_datetime(
                employee_salary["Effective_From"],
                errors="coerce"
            )

            employee_salary = employee_salary.sort_values(
                "Effective_From",
                ascending=False
            )

        current_salary = employee_salary.iloc[0]

        salary_col1, salary_col2, salary_col3 = st.columns(3)

        salary_col1.metric(
            "Basic Salary",
            f"₹{current_salary.get('Basic_Salary_INR', 0):,.0f}"
        )

        salary_col2.metric(
            "Gross Salary",
            f"₹{current_salary.get('Gross_Salary_Before_Bonus_INR', 0):,.0f}"
        )

        salary_col3.metric(
            "Net Payment",
            f"₹{current_salary.get('Net_Payment_INR', 0):,.0f}"
        )

        st.markdown("#### Salary Breakdown")

        breakdown_fields = [
            "Basic_Salary_INR",
            "HRA_INR",
            "DA_INR",
            "Other_Allowances_INR",
            "Gross_Salary_Before_Bonus_INR",
            "Total_Deductions_INR",
            "Net_Payment_INR"
        ]

        breakdown = []

        for field in breakdown_fields:

            if field in employee_salary.columns:

                value = current_salary[field]

                breakdown.append({
                    "Salary Component": field.replace("_INR", "").replace("_", " "),
                    "Amount (INR)": value
                })

        if breakdown:

            st.dataframe(
                pd.DataFrame(breakdown),
                use_container_width=True,
                hide_index=True
            )

        # Salary history
        st.markdown("#### Salary History")

        st.dataframe(
            employee_salary,
            use_container_width=True,
            hide_index=True
        )

        salary_csv = employee_salary.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "📥 Download Salary History",
            data=salary_csv,
            file_name=f"{selected_id}_Salary_History.csv",
            mime="text/csv"
        )
