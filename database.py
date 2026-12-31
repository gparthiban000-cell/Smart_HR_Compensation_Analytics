
from db import get_db_connection


RELATED_TABLES = (
    "payroll",
    "bonus",
    "performance",
    "salary",
)


# =====================================
# FETCH ALL EMPLOYEES
# =====================================

def fetch_data():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM employee ORDER BY Employee_ID"
    )

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


# =====================================
# FETCH DEPARTMENTS
# =====================================

def fetch_departments():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT Department_ID, Department_Name
        FROM department
        ORDER BY Department_Name
        """
    )

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


# =====================================
# FETCH DELETED EMPLOYEES
# =====================================

def fetch_deleted_employees():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM deleted_employee
        ORDER BY Deleted_At DESC
        """
    )

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


# =====================================
# ADD EMPLOYEE
# =====================================

def add_employee_db(employee):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO employee (
            Employee_ID,
            Employee_Name,
            Gender,
            Age,
            Department_ID,
            Job_Role,
            Experience_Years,
            Job_Level,
            Joining_Date,
            Employment_Status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        employee["Employee_ID"],
        employee["Employee_Name"],
        employee["Gender"],
        employee["Age"],
        employee["Department_ID"],
        employee["Job_Role"],
        employee["Experience_Years"],
        employee["Job_Level"],
        employee["Joining_Date"],
        employee["Employment_Status"],
    )

    cursor.execute(query, values)

    connection.commit()

    cursor.close()
    connection.close()

    return True


# =====================================
# UPDATE EMPLOYEE
# =====================================

def update_employee_db(employee_id, employee):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE employee
        SET
            Employee_Name = %s,
            Gender = %s,
            Age = %s,
            Department_ID = %s,
            Job_Role = %s,
            Experience_Years = %s,
            Job_Level = %s,
            Joining_Date = %s,
            Employment_Status = %s
        WHERE Employee_ID = %s
    """

    values = (
        employee["Employee_Name"],
        employee["Gender"],
        employee["Age"],
        employee["Department_ID"],
        employee["Job_Role"],
        employee["Experience_Years"],
        employee["Job_Level"],
        employee["Joining_Date"],
        employee["Employment_Status"],
        employee_id,
    )

    cursor.execute(
        "SELECT 1 FROM employee WHERE Employee_ID = %s", (employee_id,)
    )
    found = cursor.fetchone() is not None

    if found:
        cursor.execute(query, values)
        connection.commit()

    cursor.close()
    connection.close()

    return found


# =====================================
# ARCHIVE AND DELETE EMPLOYEE
# =====================================

def archive_and_delete_employee(employee_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Archive employee
    cursor.execute(
        """
        INSERT INTO deleted_employee (
            Employee_ID,
            Employee_Name,
            Gender,
            Age,
            Department_ID,
            Job_Role,
            Experience_Years,
            Job_Level,
            Joining_Date,
            Employment_Status,
            Deleted_At
        )
        SELECT
            Employee_ID,
            Employee_Name,
            Gender,
            Age,
            Department_ID,
            Job_Role,
            Experience_Years,
            Job_Level,
            Joining_Date,
            Employment_Status,
            NOW()
        FROM employee
        WHERE Employee_ID = %s
        """,
        (employee_id,)
    )

    if cursor.rowcount == 0:
        cursor.close()
        connection.close()
        return False, {}

    deleted_counts = {}

    # Delete related records
    for table in RELATED_TABLES:

        cursor.execute(
            f"""
            DELETE FROM `{table}`
            WHERE Employee_ID = %s
            """,
            (employee_id,)
        )

        deleted_counts[table] = cursor.rowcount

    # Delete employee
    cursor.execute(
        """
        DELETE FROM employee
        WHERE Employee_ID = %s
        """,
        (employee_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return True, deleted_counts


# =====================================
# SUPPORTING TABLES
# =====================================

SUPPORTING_TABLES = ("department", "salary", "bonus", "performance", "payroll")


def fetch_tables():
    connection = get_db_connection()
    cursor = connection.cursor()
    result = {}
    for table in SUPPORTING_TABLES:
        cursor.execute(f"SELECT * FROM `{table}`")
        columns = [column[0] for column in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
        result[table] = {"columns": columns, "rows": rows}
    cursor.close()
    connection.close()
    return result


# =====================================
# SALARY
# =====================================

# GET EMPLOYEE SALARIES

def get_employee_salaries(employee_id):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM salary
        WHERE Employee_ID = %s
        ORDER BY Salary_Year DESC
        """,
        (employee_id,)
    )

    result = cursor.fetchall()

    cursor.close()
    connection.close()

    return result


# ADD SALARY

def insert_salary(salary):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO salary (
            Salary_ID,
            Employee_ID,
            Salary_Year,
            Basic_Salary_INR,
            HRA_INR,
            DA_INR,
            Other_Allowances_INR,
            Gross_Salary_INR,
            Deductions_INR,
            Net_Salary_INR,
            Effective_From,
            Effective_To
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """

    values = (
        salary["Salary_ID"],
        salary["Employee_ID"],
        salary["Salary_Year"],
        salary["Basic_Salary_INR"],
        salary["HRA_INR"],
        salary["DA_INR"],
        salary["Other_Allowances_INR"],
        salary["Gross_Salary_INR"],
        salary["Deductions_INR"],
        salary["Net_Salary_INR"],
        salary["Effective_From"],
        salary["Effective_To"],
    )

    cursor.execute(query, values)

    connection.commit()

    cursor.close()
    connection.close()


# UPDATE SALARY

def edit_salary(salary_id, salary):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE salary
        SET
            Salary_Year = %s,
            Basic_Salary_INR = %s,
            HRA_INR = %s,
            DA_INR = %s,
            Other_Allowances_INR = %s,
            Gross_Salary_INR = %s,
            Deductions_INR = %s,
            Net_Salary_INR = %s,
            Effective_From = %s,
            Effective_To = %s
        WHERE Salary_ID = %s
    """

    values = (
        salary["Salary_Year"],
        salary["Basic_Salary_INR"],
        salary["HRA_INR"],
        salary["DA_INR"],
        salary["Other_Allowances_INR"],
        salary["Gross_Salary_INR"],
        salary["Deductions_INR"],
        salary["Net_Salary_INR"],
        salary["Effective_From"],
        salary["Effective_To"],
        salary_id,
    )

    cursor.execute(query, values)

    connection.commit()

    cursor.close()
    connection.close()
