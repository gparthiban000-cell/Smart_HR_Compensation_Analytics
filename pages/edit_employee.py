
import pandas as pd
import streamlit as st

from datetime import date

from utils.api_client import (
    update_employee,
    delete_employee,
    get_employee_salaries,
    insert_salary,
    edit_salary
)


def show_edit_employee(data):

    st.title("✏️ Edit Employee Details")
    st.caption("M&P Solutions | Update Existing Employee Records")

    # =====================================
    # CHECK EMPLOYEE DATA
    # =====================================

    if not data or "employee" not in data:

        st.error("Employee data is not available.")
        return

    employees = data["employee"].copy()

    if employees.empty:

        st.warning("No employees available.")
        return

    # =====================================
    # SELECT EMPLOYEE
    # =====================================

    st.subheader("Select Employee")

    employee_ids = employees["Employee_ID"].dropna().tolist()

    selected_id = st.selectbox(
        "Choose Employee ID",
        employee_ids,
        key="edit_employee_select"
    )

    selected = employees[
        employees["Employee_ID"] == selected_id
    ].iloc[0]

    st.divider()

    # =====================================
    # UPDATE EMPLOYEE INFORMATION
    # =====================================

    st.subheader("Update Employee Information")

    departments = data.get("department", pd.DataFrame())

    if not departments.empty and "Department_ID" in departments.columns:

        department_options = departments[
            "Department_ID"
        ].dropna().tolist()

    else:

        department_options = employees[
            "Department_ID"
        ].dropna().unique().tolist()

    current_department = selected["Department_ID"]

    if current_department not in department_options:

        department_options.append(current_department)

    department_options = list(dict.fromkeys(department_options))

    joining_value = pd.to_datetime(
        selected.get("Joining_Date"),
        errors="coerce"
    )

    current_joining_date = (
        joining_value.date()
        if not pd.isna(joining_value)
        else date.today()
    )

    gender_options = ["Male", "Female", "Other"]

    current_gender = str(selected.get("Gender", "Other"))

    if current_gender not in gender_options:

        gender_options.append(current_gender)

    status_options = [
        "Active",
        "Inactive",
        "Resigned",
        "On Leave"
    ]

    current_status = str(
        selected.get("Employment_Status", "Active")
    )

    if current_status not in status_options:

        status_options.append(current_status)

    with st.container(border=True):

        with st.form("edit_employee_form"):

            st.markdown("#### Personal & Professional Details")

            col1, col2 = st.columns(2, gap="large")

            with col1:

                employee_name = st.text_input(
                    "Employee Name",
                    value=str(selected.get("Employee_Name", ""))
                )

                gender = st.selectbox(
                    "Gender",
                    gender_options,
                    index=gender_options.index(current_gender)
                )

                age = st.number_input(
                    "Age",
                    min_value=18,
                    max_value=100,
                    value=max(
                        18,
                        min(100, int(selected.get("Age", 18)))
                    )
                )

                department_id = st.selectbox(
                    "Department ID",
                    department_options,
                    index=department_options.index(current_department)
                )

            with col2:

                job_role = st.text_input(
                    "Job Role",
                    value=str(selected.get("Job_Role", ""))
                )

                experience = st.number_input(
                    "Experience (Years)",
                    min_value=0,
                    max_value=60,
                    value=max(
                        0,
                        min(60, int(selected.get("Experience_Years", 0)))
                    )
                )

                job_level = st.text_input(
                    "Job Level",
                    value=str(selected.get("Job_Level", ""))
                )

                joining_date = st.date_input(
                    "Joining Date",
                    value=current_joining_date
                )

            employment_status = st.selectbox(
                "Employment Status",
                status_options,
                index=status_options.index(current_status)
            )

            submit = st.form_submit_button(
                "💾 Update Employee",
                use_container_width=True
            )

    if submit:

        if not employee_name.strip() or not job_role.strip():

            st.error("Employee name and job role cannot be empty.")

        else:

            payload = {
                "Employee_ID": str(selected_id),
                "Employee_Name": employee_name.strip(),
                "Gender": gender,
                "Age": int(age),
                "Department_ID": department_id,
                "Job_Role": job_role.strip(),
                "Experience_Years": int(experience),
                "Job_Level": job_level.strip(),
                "Joining_Date": joining_date.isoformat(),
                "Employment_Status": employment_status,
            }

            try:

                result = update_employee(
                    str(selected_id),
                    payload
                )

                st.cache_data.clear()

                st.success(
                    result.get(
                        "message",
                        "Employee updated successfully!"
                    )
                )

                st.rerun()

            except Exception as error:

                st.error(f"Update Error: {error}")

    # =====================================
    # SALARY MANAGEMENT
    # =====================================

    st.divider()

    st.title("💰 Salary Management")

    st.caption(
        f"Manage salary records for Employee ID: {selected_id}"
    )

    # Fetch salary records through FastAPI
    try:

        salary_records = pd.DataFrame(
            get_employee_salaries(str(selected_id))
        )

    except Exception as error:

        st.error(f"Unable to fetch salary records: {error}")
        salary_records = pd.DataFrame()

    # =====================================
    # ADD OR EDIT SALARY
    # =====================================

    salary_action = st.radio(
        "Choose Salary Operation",
        ["Add Salary", "Edit Salary"],
        horizontal=True,
        key="salary_action"
    )

    selected_salary = None

    if salary_action == "Edit Salary":

        if salary_records.empty:

            st.warning(
                "No salary records available for this employee."
            )

        else:

            salary_ids = (
                salary_records["Salary_ID"]
                .astype(str)
                .tolist()
            )

            selected_salary_id = st.selectbox(
                "Select Salary ID",
                salary_ids,
                key=f"edit_salary_id_{selected_id}"
            )

            selected_salary = salary_records[
                salary_records["Salary_ID"].astype(str)
                == selected_salary_id
            ].iloc[0]

    # =====================================
    # SALARY FORM
    # =====================================

    if salary_action == "Add Salary" or selected_salary is not None:

        if salary_action == "Add Salary":

            st.subheader("➕ Add New Salary Details")

        else:

            st.subheader("✏️ Edit Existing Salary Details")

        def salary_value(column, default=0):

            if selected_salary is not None:

                value = selected_salary.get(column)

                if pd.notna(value):

                    return int(value)

            return default

        def salary_date(column, default):

            if selected_salary is not None:

                value = selected_salary.get(column)

                if pd.notna(value) and str(value).strip():

                    converted = pd.to_datetime(
                        value,
                        errors="coerce"
                    )

                    if not pd.isna(converted):

                        return converted.date()

            return default

        with st.container(border=True):

            with st.form(
                f"salary_details_form_{selected_id}_{salary_action}"
            ):

                col1, col2 = st.columns(2, gap="large")

                with col1:

                    salary_id = st.text_input(
                        "Salary ID",
                        value=(
                            str(selected_salary["Salary_ID"])
                            if selected_salary is not None
                            else ""
                        ),
                        disabled=selected_salary is not None
                    )

                    salary_year = st.number_input(
                        "Salary Year",
                        min_value=2000,
                        max_value=2100,
                        value=salary_value(
                            "Salary_Year",
                            date.today().year
                        ),
                        step=1
                    )

                    basic_salary = st.number_input(
                        "Basic Salary (₹)",
                        min_value=0,
                        value=salary_value("Basic_Salary_INR"),
                        step=1000
                    )

                    hra = st.number_input(
                        "HRA (₹)",
                        min_value=0,
                        value=salary_value("HRA_INR"),
                        step=500
                    )

                    da = st.number_input(
                        "DA (₹)",
                        min_value=0,
                        value=salary_value("DA_INR"),
                        step=500
                    )

                with col2:

                    other_allowances = st.number_input(
                        "Other Allowances (₹)",
                        min_value=0,
                        value=salary_value("Other_Allowances_INR"),
                        step=500
                    )

                    deductions = st.number_input(
                        "Deductions (₹)",
                        min_value=0,
                        value=salary_value("Deductions_INR"),
                        step=500
                    )

                    effective_from = st.date_input(
                        "Effective From",
                        value=salary_date(
                            "Effective_From",
                            current_joining_date
                        )
                    )

                    effective_to = st.date_input(
                        "Effective To",
                        value=salary_date(
                            "Effective_To",
                            date.today()
                        )
                    )

                # =====================================
                # AUTOMATIC SALARY CALCULATION
                # =====================================

                gross_salary = (
                    basic_salary
                    + hra
                    + da
                    + other_allowances
                )

                net_salary = gross_salary - deductions

                st.divider()

                st.markdown("#### Salary Summary")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Gross Monthly Salary",
                    f"₹{gross_salary:,.0f}"
                )

                col2.metric(
                    "Net Monthly Salary",
                    f"₹{net_salary:,.0f}"
                )

                # Full calendar months, inclusive
                salary_duration = (
                    (effective_to.year - effective_from.year) * 12
                    + effective_to.month - effective_from.month
                    + 1
                )

                total_gross_salary = (
                    gross_salary * salary_duration
                )

                total_net_salary = (
                    net_salary * salary_duration
                )

                st.caption(
                    f"Salary duration: {salary_duration} calendar months"
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Total Gross Salary",
                    f"₹{total_gross_salary:,.0f}"
                )

                col2.metric(
                    "Total Net Salary",
                    f"₹{total_net_salary:,.0f}"
                )

                salary_submit = st.form_submit_button(
                    "💾 Save Salary Details",
                    use_container_width=True
                )

        # =====================================
        # SAVE SALARY
        # =====================================

        if salary_submit:

            if not salary_id.strip():

                st.error("Please enter Salary ID.")

            elif effective_to < effective_from:

                st.error(
                    "Effective To cannot be earlier than Effective From."
                )

            elif deductions > gross_salary:

                st.error(
                    "Deductions cannot exceed Gross Salary."
                )

            else:

                salary_payload = {
                    "Salary_ID": salary_id.strip(),
                    "Employee_ID": str(selected_id),
                    "Salary_Year": int(salary_year),
                    "Basic_Salary_INR": int(basic_salary),
                    "HRA_INR": int(hra),
                    "DA_INR": int(da),
                    "Other_Allowances_INR": int(other_allowances),
                    "Gross_Salary_INR": int(gross_salary),
                    "Deductions_INR": int(deductions),
                    "Net_Salary_INR": int(net_salary),
                    "Effective_From": effective_from.isoformat(),
                    "Effective_To": effective_to.isoformat()
                }

                try:

                    if salary_action == "Add Salary":

                        insert_salary(salary_payload)

                        st.success(
                            "Salary details added successfully!"
                        )

                    else:

                        edit_salary(
                            str(selected_salary["Salary_ID"]),
                            salary_payload
                        )

                        st.success(
                            "Salary details updated successfully!"
                        )

                    st.cache_data.clear()
                    st.rerun()

                except Exception as error:

                    st.error(f"Salary Error: {error}")

    # =====================================
    # EXISTING SALARY RECORDS
    # =====================================

    st.divider()

    st.subheader("📋 Existing Salary Records")

    if not salary_records.empty:

        st.dataframe(
            salary_records,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No salary records found for this employee."
        )

    # =====================================
    # DELETE EMPLOYEE
    # =====================================

    st.divider()

    st.subheader("🗑️ Delete Employee")

    st.warning(
        f"You are selecting Employee ID: {selected_id}. "
        "Employee details will be archived before deletion. "
        "Related salary, bonus, performance and payroll records "
        "will also be permanently deleted."
    )

    confirm_delete = st.checkbox(
        f"I confirm that I want to delete "
        f"{selected.get('Employee_Name', '')}",
        key=f"confirm_delete_{selected_id}"
    )

    if st.button(
        "🗑️ Delete Employee",
        use_container_width=True,
        type="primary",
        key="delete_employee_button"
    ):

        if not confirm_delete:

            st.error(
                "Please confirm before deleting the employee."
            )

        else:

            try:

                result = delete_employee(str(selected_id))

                st.cache_data.clear()

                st.success(
                    result.get(
                        "message",
                        "Employee archived and deleted."
                    )
                )

                st.write("Related records deleted:")

                for table, count in result.get(
                    "related_records_deleted", {}
                ).items():

                    st.write(f"**{table.title()}:** {count}")

                st.info(
                    "You can view this employee in "
                    "Employee Management → Deleted Employees."
                )

                st.rerun()

            except Exception as error:

                st.error(f"Delete Error: {error}")
