
import os
import requests
import pandas as pd

# Live FastAPI backend URL
API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://smart-hr-api-cwkz.onrender.com"
).rstrip("/")

TIMEOUT = 150


def _request(method, endpoint, **kwargs):
    try:
        response = requests.request(
            method,
            f"{API_BASE_URL}{endpoint}",
            timeout=TIMEOUT,
            **kwargs,
        )

        response.raise_for_status()
        return response.json() if response.content else {}

    except requests.HTTPError as exc:
        try:
            detail = exc.response.json().get("detail", str(exc))
        except Exception:
            detail = str(exc)

        raise RuntimeError(detail) from exc

    except requests.RequestException as exc:
        raise RuntimeError(
            f"Cannot connect to FastAPI backend: {API_BASE_URL}. "
            "Check whether the Render service is running."
        ) from exc


def get_employees():
    result = _request("GET", "/employees/")
    df = pd.DataFrame(result.get("employees", []))

    if "Joining_Date" in df.columns:
        df["Joining_Date"] = pd.to_datetime(
            df["Joining_Date"], errors="coerce"
        )

    return df


def get_departments():
    result = _request("GET", "/departments/")
    return pd.DataFrame(result.get("departments", []))


def get_deleted_employees():
    result = _request("GET", "/employees/deleted/")
    df = pd.DataFrame(result.get("employees", []))

    if "Deleted_At" in df.columns:
        df["Deleted_At"] = pd.to_datetime(
            df["Deleted_At"], errors="coerce"
        )

    return df


def add_employee(employee_data):
    return _request("POST", "/employees/", json=employee_data)


def update_employee(employee_id, employee_data):
    return _request(
        "PUT", f"/employees/{employee_id}", json=employee_data
    )


def delete_employee(employee_id):
    return _request("DELETE", f"/employees/{employee_id}")


def get_tables():
    result = _request("GET", "/tables/")

    return {
        name: pd.DataFrame(table["rows"], columns=table["columns"])
        for name, table in result.items()
    }


def get_employee_salaries(employee_id):
    return _request(
        "GET", f"/employees/{employee_id}/salaries"
    )["salaries"]


def insert_salary(salary):
    return _request("POST", "/salaries/", json=salary)


def edit_salary(salary_id, salary):
    return _request(
        "PUT", f"/salaries/{salary_id}", json=salary
    )
