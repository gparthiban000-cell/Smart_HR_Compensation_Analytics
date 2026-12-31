from datetime import date

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from database import (
    fetch_data,
    fetch_departments,
    fetch_deleted_employees,
    add_employee_db,
    update_employee_db,
    archive_and_delete_employee,
    fetch_tables,
    get_employee_salaries,
    insert_salary,
    edit_salary,
)

app = FastAPI(
    title="M&P Solutions HR API",
    description="Employee Management API for Smart HR Compensation Analytics",
    version="1.0.0",
)


# =====================================
# EMPLOYEE MODEL
# =====================================

class Employee(BaseModel):

    Employee_ID: str = Field(min_length=1)

    Employee_Name: str = Field(min_length=1)

    Gender: str

    Age: int = Field(ge=18, le=100)

    Department_ID: str

    Job_Role: str = Field(min_length=1)

    Experience_Years: int = Field(ge=0, le=60)

    Job_Level: str

    Joining_Date: date

    Employment_Status: str


# =====================================
# HOME
# =====================================

@app.get("/")
def home():

    return {
        "message": "M&P Solutions HR API is running"
    }


# =====================================
# GET ALL EMPLOYEES
# =====================================

@app.get("/employees/")
def get_employees():

    return {
        "employees": fetch_data()
    }


# =====================================
# GET DEPARTMENTS
# =====================================

@app.get("/departments/")
def get_departments():

    return {
        "departments": fetch_departments()
    }


# =====================================
# ADD EMPLOYEE - POST
# =====================================

@app.post("/employees/", status_code=status.HTTP_201_CREATED)
def create_employee(employee: Employee):

    employee_data = employee.model_dump()

    add_employee_db(employee_data)

    return {
        "message": "Employee added successfully",
        "Employee_ID": employee.Employee_ID
    }


# =====================================
# UPDATE EMPLOYEE - PUT
# =====================================

@app.put("/employees/{employee_id}")
def update_employee(employee_id: str, employee: Employee):

    if employee.Employee_ID != employee_id:

        raise HTTPException(
            status_code=400,
            detail="Employee_ID in URL and request body must match"
        )

    updated = update_employee_db(
        employee_id,
        employee.model_dump()
    )

    if not updated:

        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return {
        "message": f"Employee {employee_id} updated successfully"
    }


# =====================================
# DELETE EMPLOYEE
# =====================================

@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: str):

    deleted, counts = archive_and_delete_employee(employee_id)

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return {
        "message": f"Employee {employee_id} archived and deleted successfully",
        "related_records_deleted": counts
    }

# =====================================
# GET DELETED EMPLOYEES
# =====================================

@app.get("/employees/deleted/")
def get_deleted_employees():

    return {
        "employees": fetch_deleted_employees()
    }


# =====================================
# SUPPORTING TABLES
# =====================================

@app.get("/tables/")
def get_tables():
    return fetch_tables()


# =====================================
# SALARY
# =====================================

class Salary(BaseModel):
    Salary_ID: str = Field(min_length=1)
    Employee_ID: str = Field(min_length=1)
    Salary_Year: int
    Basic_Salary_INR: float = Field(ge=0)
    HRA_INR: float = Field(ge=0)
    DA_INR: float = Field(ge=0)
    Other_Allowances_INR: float = Field(ge=0)
    Gross_Salary_INR: float = Field(ge=0)
    Deductions_INR: float = Field(ge=0)
    Net_Salary_INR: float = Field(ge=0)
    Effective_From: date
    Effective_To: date


@app.get("/employees/{employee_id}/salaries")
def get_salaries(employee_id: str):
    return {"salaries": get_employee_salaries(employee_id)}


@app.post("/salaries/", status_code=status.HTTP_201_CREATED)
def create_salary(salary: Salary):
    insert_salary(salary.model_dump())
    return {"message": "Salary added successfully"}


@app.put("/salaries/{salary_id}")
def update_salary(salary_id: str, salary: Salary):
    edit_salary(salary_id, salary.model_dump())
    return {"message": "Salary updated successfully"}
