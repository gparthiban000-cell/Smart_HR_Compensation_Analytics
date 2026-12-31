
import streamlit as st
from pathlib import Path

from pages import (
    add_employee,
    edit_employee,
    employee_details,
    deleted_employee,
)


def show(data):

    # =========================================
    # EMPLOYEE MANAGEMENT HEADER
    # =========================================

    header_left, header_right = st.columns(
        [4.5, 1.2],
        gap="small",
        vertical_alignment="center"
    )

    # =========================================
    # LEFT SIDE - PAGE TITLE
    # =========================================

    with header_left:

        st.markdown("""
            <h1 style="
                color: #F5F0E6;
                font-size: 40px;
                font-weight: 900;
                margin-bottom: 10px;
                text-shadow: 0 0 12px rgba(245,185,66,0.25);
            ">
                Employee Management
            </h1>

            <p style="
                color: #C8BFB0;
                font-size: 16px;
                margin-top: 0;
            ">
                M&P Solutions | Employee Directory,
                Registration & Updates
            </p>
        """, unsafe_allow_html=True)

    # =========================================
    # RIGHT SIDE - HR IMAGE
    # =========================================

    with header_right:

        # Move image slightly downward
        st.markdown(
            "<div style='height: 35px;'></div>",
            unsafe_allow_html=True
        )

        image_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "hr_team.png"
        )

        if image_path.exists():

            st.image(
                str(image_path),
                width=350
            )

        else:
            st.warning("HR image not found in assets folder.")

    st.divider()

    # =========================================
    # EMPLOYEE OPERATIONS
    # =========================================

    selected_action = st.radio(
        "Select Employee Operation",
        [
            "📋 Employee Directory",
            "➕ Add Employee",
            "✏️ Edit Employee",
            "🗑️ Deleted Employees",
        ],
        horizontal=True,
        key="employee_management_action",
    )

    st.divider()

    # =========================================
    # PAGE ROUTING
    # =========================================

    if selected_action == "📋 Employee Directory":

        employee_details.show(data)

    elif selected_action == "➕ Add Employee":

        add_employee.show_add_employee()

    elif selected_action == "✏️ Edit Employee":

        edit_employee.show_edit_employee(data)

    elif selected_action == "🗑️ Deleted Employees":

        deleted_employee.show_deleted_employees()
