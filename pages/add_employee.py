from datetime import date

import streamlit as st

from utils.api_client import add_employee, get_departments, insert_salary


def show_add_employee():

    st.title("👤 Add New Employee")
    st.caption("M&P Solutions | Employee & Salary Registration")
    st.divider()

    # =====================================
    # LOAD DEPARTMENTS
    # =====================================

    try:
        departments_df = get_departments()

    except Exception as error:
        st.error(f"Unable to load departments from FastAPI: {error}")
        return

    if departments_df.empty:
        st.error("No departments found in the database.")
        return

    department_options = {
        f"{row['Department_Name']} ({row['Department_ID']})":
        row["Department_ID"]
        for _, row in departments_df.iterrows()
    }

    # =====================================
    # EMPLOYEE REGISTRATION FORM
    # =====================================

    with st.form("employee_registration"):

        st.subheader("👤 Employee Personal Details")

        col1, col2 = st.columns(2, gap="large")

        with col1:

            employee_id = st.text_input(
                "Employee ID",
                placeholder="Example: EMP502"
            )

            employee_name = st.text_input(
                "Employee Name",
                placeholder="Enter employee name"
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other"]
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=22
            )

            department_label = st.selectbox(
                "Department",
                list(department_options.keys())
            )

        with col2:

            job_role = st.text_input(
                "Job Role",
                placeholder="Example: Data Analyst"
            )

            experience = st.number_input(
                "Experience Years",
                min_value=0,
                max_value=60,
                value=0
            )

            job_level = st.selectbox(
                "Job Level",
                ["Junior", "Senior", "Manager", "Director"]
            )

            employment_status = st.selectbox(
                "Employment Status",
                ["Active", "Inactive", "On Leave"]
            )

            joining_date = st.date_input(
                "Joining Date",
                value=date.today()
            )

        # =====================================
        # SALARY DETAILS
        # =====================================

        st.divider()

        st.subheader("💰 Employee Salary Details")

        salary_id = st.text_input(
            "Salary ID",
            placeholder="Example: S0001"
        )

        col3, col4 = st.columns(2, gap="large")

        with col3:

            basic_salary = st.number_input(
                "Basic Salary (₹)",
                min_value=0,
                value=25000,
                step=1000
            )

            hra = st.number_input(
                "HRA (₹)",
                min_value=0,
                value=10000,
                step=500
            )

            da = st.number_input(
                "DA (₹)",
                min_value=0,
                value=3500,
                step=500
            )

        with col4:

            other_allowances = st.number_input(
                "Other Allowances (₹)",
                min_value=0,
                value=500,
                step=500
            )

            deductions = st.number_input(
                "Total Deductions (₹)",
                min_value=0,
                value=2000,
                step=500
            )

        # =====================================
        # MONTHLY SALARY CALCULATION
        # =====================================

        gross_salary = (
            basic_salary
            + hra
            + da
            + other_allowances
        )

        net_salary = gross_salary - deductions

        st.caption(
            "Gross Salary = Basic Salary + HRA + DA + Other Allowances"
        )

        preview1, preview2 = st.columns(2)

        preview1.metric(
            "Monthly Gross Salary",
            f"₹{gross_salary:,.0f}"
        )

        preview2.metric(
            "Monthly Net Salary",
            f"₹{net_salary:,.0f}"
        )

        # =====================================
        # SALARY EFFECTIVE PERIOD
        # =====================================

        st.divider()

        st.subheader("📅 Salary Effective Period")

        date_col1, date_col2 = st.columns(2, gap="large")

        with date_col1:

            effective_from = st.date_input(
                "Effective From",
                value=joining_date,
                key="effective_from"
            )

        with date_col2:

            effective_to = st.date_input(
                "Effective To",
                value=effective_from,
                key="effective_to"
            )

        st.caption(
            "Salary duration is calculated using full calendar months, "
            "including the starting and ending months."
        )

        st.divider()

        submitted = st.form_submit_button(
            "➕ Add Employee & Salary",
            use_container_width=True
        )

    # =====================================
    # SUBMISSION VALIDATION
    # =====================================

    if not submitted:
        return

    if not salary_id.strip():
        st.error("Please enter Salary ID.")
        return

    if (
        not employee_id.strip()
        or not employee_name.strip()
        or not job_role.strip()
    ):

        st.error(
            "Please fill Employee ID, Employee Name and Job Role."
        )
        return

    if net_salary < 0:

        st.error(
            "Deductions cannot be greater than Gross Salary."
        )
        return

    if effective_from < joining_date:

        st.error(
            "Salary Effective From cannot be before Joining Date."
        )
        return

    if effective_to < effective_from:

        st.error(
            "Salary Effective To cannot be before Effective From."
        )
        return

    # =====================================
    # FULL-MONTH DURATION CALCULATION
    # =====================================

    salary_duration = (
        (effective_to.year - effective_from.year) * 12
        + (effective_to.month - effective_from.month)
        + 1
    )

    # =====================================
    # TOTAL SALARY CALCULATION
    # =====================================

    total_gross_salary = gross_salary * salary_duration

    total_net_salary = net_salary * salary_duration

    # =====================================
    # SALARY PERIOD SUMMARY
    # =====================================

    st.divider()

    st.subheader("📊 Salary Effective Period Summary")

    st.info(
        f"Salary Period: {effective_from.strftime('%d-%m-%Y')} "
        f"to {effective_to.strftime('%d-%m-%Y')}"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Salary Duration",
        f"{salary_duration} Months"
    )

    col2.metric(
        "Total Gross Salary",
        f"₹{total_gross_salary:,.0f}"
    )

    col3.metric(
        "Total Net Salary",
        f"₹{total_net_salary:,.0f}"
    )

    # =====================================
    # GENERATE SALARY ID
    # =====================================



    # =====================================
    # EMPLOYEE PAYLOAD
    # =====================================

    employee_payload = {

        "Employee_ID": employee_id.strip(),

        "Employee_Name": employee_name.strip(),

        "Gender": gender,

        "Age": int(age),

        "Department_ID": department_options[department_label],

        "Job_Role": job_role.strip(),

        "Experience_Years": int(experience),

        "Job_Level": job_level,

        "Joining_Date": joining_date.isoformat(),

        "Employment_Status": employment_status,
    }

    # =====================================
    # SALARY PAYLOAD
    # =====================================

    salary_payload = {

     "Salary_ID": salary_id.strip(),

     "Employee_ID": employee_id.strip(),

     "Salary_Year": effective_from.year,

     "Basic_Salary_INR": float(basic_salary),

     "HRA_INR": float(hra),

     "DA_INR": float(da),

     "Other_Allowances_INR": float(other_allowances),

     "Gross_Salary_INR": float(gross_salary),

     "Deductions_INR": float(deductions),

     "Net_Salary_INR": float(net_salary),

     "Effective_From": effective_from.isoformat(),

     "Effective_To": effective_to.isoformat(),

    }

    # =====================================
    # SAVE EMPLOYEE AND SALARY
    # =====================================

 # =====================================
# SAVE EMPLOYEE AND SALARY
# =====================================

    try:

        # STEP 1: Register employee through FastAPI
        add_employee(employee_payload)

        # STEP 2: Save salary through FastAPI
        insert_salary(salary_payload)

        st.cache_data.clear()

        st.success("Employee and salary added successfully!")

        st.subheader("✅ Registration Summary")

        result1, result2 = st.columns(2)

        with result1:
         st.write(f"**Employee ID:** {employee_id.strip()}")
         st.write(f"**Salary ID:** {salary_id}")
         st.write(f"**Duration:** {salary_duration} Months")

        with result2:
         st.write(f"**Total Gross Salary:** ₹{total_gross_salary:,.0f}")
         st.write(f"**Total Net Salary:** ₹{total_net_salary:,.0f}")

        st.rerun()

    except Exception as error:
     st.error(f"Unable to register employee and salary: {error}")