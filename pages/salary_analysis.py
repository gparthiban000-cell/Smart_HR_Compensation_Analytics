
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from utils.data_loader import prepare_salary
from utils.formatting import inr


# ==========================================
# COMMON CHART THEME
# ==========================================

def apply_chart_theme(fig):

    fig.update_layout(
        template="hr_dark",
        paper_bgcolor="#211E19",
        plot_bgcolor="#29251F",

        font=dict(
            family="Inter, Segoe UI, Arial, sans-serif",
            color="#FFFFFF",
            size=14
        ),

        title=dict(
            font=dict(color="#FFFFFF", size=19)
        ),

        legend=dict(
            bgcolor="#29251F",
            font=dict(color="#FFFFFF", size=13)
        ),

        hoverlabel=dict(
            bgcolor="#211E19",
            bordercolor="#C6A15B",
            font=dict(color="#FFFFFF", size=13)
        )
    )

    fig.update_xaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    fig.update_yaxes(
        color="#FFFFFF",
        tickfont=dict(color="#FFFFFF", size=12),
        title_font=dict(color="#FFFFFF", size=13),
        gridcolor="#40392F",
        linecolor="#C6A15B",
        zerolinecolor="#514638"
    )

    fig.update_traces(
        textfont=dict(color="#FFFFFF", size=13),
        selector=dict(type="pie")
    )

    return fig


# ==========================================
# LIGHTEN COLOUR FUNCTION
# ==========================================

def lighten_color(hex_color, amount):

    hex_color = hex_color.lstrip("#")

    rgb = [
        int(hex_color[i:i + 2], 16)
        for i in (0, 2, 4)
    ]

    lighter = [
        int(value + (255 - value) * amount)
        for value in rgb
    ]

    return "#{:02X}{:02X}{:02X}".format(*lighter)


# ==========================================
# SALARY ANALYSIS PAGE
# ==========================================

def show(data):

    # ==========================================
    # PAGE HEADER
    # ==========================================

    st.title("Salary Analysis")

    st.write(
        "Explore salary components, salary levels and "
        "department-wise compensation."
    )

    s = prepare_salary(data)

    if s.empty:
        st.info("No salary records match the selected filters.")
        return

    # ==========================================
    # SALARY YEAR SELECTION
    # ==========================================

    year_options = sorted(
        s["Salary_Year"].dropna().unique().tolist()
    )

    if not year_options:
        st.info("No salary year information available.")
        return

    year_col, empty_col = st.columns([1, 3])

    with year_col:

        year = st.selectbox(
            "Salary year",
            year_options,
            index=len(year_options) - 1
        )

    s = s[s["Salary_Year"] == year]

    if s.empty:
        st.info("No records for this year.")
        return

    # ==========================================
    # KPI CALCULATIONS
    # ==========================================

    avg_gross = s["Gross_Salary_INR"].mean()
    median_gross = s["Gross_Salary_INR"].median()
    avg_net = s["Net_Salary_INR"].mean()

    st.subheader("Compensation Snapshot")

    k1, k2, k3 = st.columns(3)

    k1.metric("Average gross salary", inr(avg_gross))
    k2.metric("Median gross salary", inr(median_gross))
    k3.metric("Average net salary", inr(avg_net))

    st.divider()

    # ==========================================
    # SALARY HIERARCHY - SUNBURST
    # DEPARTMENT → JOB ROLE → JOB LEVEL
    # ==========================================

    st.subheader("Salary Hierarchy - Sunburst Chart")

    st.write(
        "Explore salary expenses by Department, "
        "Job Role and Job Level."
    )

    sunburst_data = (
        s.groupby(
            ["Department_Name", "Job_Role", "Job_Level"],
            as_index=False
        )["Gross_Salary_INR"]
        .sum()
    )

    # ==========================================
    # DEPARTMENT COLOUR FAMILIES
    # ==========================================

    department_colors = {
        "HR": "#704B83",
        "IT": "#315B83",
        "Finance": "#356B50",
        "Operations": "#854B36",
        "Sales": "#8C641F",
        "Marketing": "#8A526D",
        "Administration": "#626B78"
    }

    fallback_colors = [
        "#A04F3C",
        "#526F91",
        "#75834B",
        "#987044",
        "#795A91",
        "#397C78"
    ]

    # ==========================================
    # BUILD SUNBURST HIERARCHY
    # ==========================================

    ids = []
    labels = []
    parents = []
    values = []
    colors = []

    departments = sunburst_data[
        "Department_Name"
    ].unique()

    for dept_index, department in enumerate(departments):

        dept_data = sunburst_data[
            sunburst_data["Department_Name"] == department
        ]

        base_color = department_colors.get(
            str(department),
            fallback_colors[dept_index % len(fallback_colors)]
        )

        dept_id = f"dept_{dept_index}"

        # Department - Dark colour

        ids.append(dept_id)
        labels.append(str(department))
        parents.append("")
        values.append(
            dept_data["Gross_Salary_INR"].sum()
        )
        colors.append(base_color)

        # Job Role - Medium shade

        for role_index, role in enumerate(
            dept_data["Job_Role"].unique()
        ):

            role_data = dept_data[
                dept_data["Job_Role"] == role
            ]

            role_id = f"{dept_id}_role_{role_index}"

            ids.append(role_id)
            labels.append(str(role))
            parents.append(dept_id)
            values.append(
                role_data["Gross_Salary_INR"].sum()
            )
            colors.append(
                lighten_color(base_color, 0.35)
            )

            # Job Level - Light shade

            for level_index, level in enumerate(
                role_data["Job_Level"].unique()
            ):

                level_data = role_data[
                    role_data["Job_Level"] == level
                ]

                level_id = (
                    f"{role_id}_level_{level_index}"
                )

                ids.append(level_id)
                labels.append(str(level))
                parents.append(role_id)
                values.append(
                    level_data["Gross_Salary_INR"].sum()
                )
                colors.append(
                    lighten_color(base_color, 0.70)
                )

    # ==========================================
    # CREATE SUNBURST CHART
    # ==========================================

    fig_sun = go.Figure(
        go.Sunburst(
            ids=ids,
            labels=labels,
            parents=parents,
            values=values,
            branchvalues="total",

            marker=dict(
                colors=colors,
                line=dict(
                    color="#211E19",
                    width=2
                )
            ),

            textinfo="label+percent entry",

            insidetextfont=dict(
                color="#FFFFFF",
                size=13
            ),

            hovertemplate=(
                "<b>%{label}</b><br>"
                "Gross Salary: ₹%{value:,.0f}<br>"
                "Share: %{percentEntry:.1%}"
                "<extra></extra>"
            )
        )
    )

    fig_sun.update_layout(
        title="Department → Job Role → Job Level",
        height=620,
        paper_bgcolor="#211E19",
        plot_bgcolor="#29251F",
        font=dict(color="#FFFFFF"),
        margin=dict(l=30, r=30, t=65, b=30)
    )

    fig_sun = apply_chart_theme(fig_sun)

    st.plotly_chart(
        fig_sun,
        use_container_width=True
    )

    st.divider()

    # ==========================================
    # SALARY STRUCTURE ANALYSIS
    # ==========================================

    st.subheader("Salary Structure Analysis")

    component_col, distribution_col = st.columns(
        [0.9, 1.1],
        gap="large"
    )

    # ==========================================
    # SALARY COMPONENTS
    # ==========================================

    with component_col:

        st.markdown("#### Salary components")

        components = (
            s[
                [
                    "Basic_Salary_INR",
                    "HRA_INR",
                    "DA_INR",
                    "Other_Allowances_INR"
                ]
            ]
            .sum()
            .rename_axis("Component")
            .reset_index(name="Amount_INR")
        )

        fig_comp = px.pie(
            components,
            names="Component",
            values="Amount_INR",
            hole=0.50
        )

        fig_comp.update_layout(
            height=400,
            margin=dict(l=10, r=10, t=25, b=20),
            legend=dict(
                orientation="h",
                y=-0.18
            )
        )

        fig_comp = apply_chart_theme(fig_comp)

        st.plotly_chart(
            fig_comp,
            use_container_width=True
        )

    # ==========================================
    # GROSS SALARY DISTRIBUTION
    # ==========================================

    with distribution_col:

        st.markdown("#### Gross salary distribution")

        fig_dist = px.histogram(
            s,
            x="Gross_Salary_INR",
            nbins=25,
            marginal="box",
            labels={
                "Gross_Salary_INR": "Gross salary (INR)"
            }
        )

        fig_dist.update_layout(
            height=400,
            margin=dict(l=15, r=15, t=25, b=20)
        )

        fig_dist = apply_chart_theme(fig_dist)

        st.plotly_chart(
            fig_dist,
            use_container_width=True
        )

    st.divider()

    # ==========================================
    # DEPARTMENT SALARY COMPARISON
    # ==========================================

    st.subheader("Average gross salary by department")

    dept = (
        s.groupby(
            "Department_Name",
            as_index=False
        )["Gross_Salary_INR"]
        .mean()
        .sort_values(
            "Gross_Salary_INR",
            ascending=True
        )
    )

    fig_dept = px.bar(
        dept,
        x="Gross_Salary_INR",
        y="Department_Name",
        color="Department_Name",
        orientation="h",
        labels={
            "Gross_Salary_INR":
                "Average gross salary (INR)"
        }
    )

    fig_dept.update_layout(
        height=420,
        showlegend=False,
        margin=dict(l=15, r=15, t=25, b=20)
    )

    fig_dept = apply_chart_theme(fig_dept)

    st.plotly_chart(
        fig_dept,
        use_container_width=True
    )

    st.divider()

    
    # ==========================================
    # SALARY RECORDS WITH FILTERS
    # ==========================================

    st.subheader("Salary records")

    st.caption(
        "Filter employee salary records by department, job role and job level."
    )

    # ------------------------------------------
    # THREE FILTER SELECTION BOXES
    # ------------------------------------------

    filter1, filter2, filter3 = st.columns(3)

    with filter1:

        department_options = sorted(
            s["Department_Name"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_department = st.selectbox(
            "Department",
            ["All Departments"] + department_options,
            key="salary_records_department"
        )

    with filter2:

        role_options = sorted(
            s["Job_Role"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_role = st.selectbox(
            "Job Role",
            ["All Job Roles"] + role_options,
            key="salary_records_role"
        )

    with filter3:

        level_options = sorted(
            s["Job_Level"]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        selected_level = st.selectbox(
            "Job Level",
            ["All Job Levels"] + level_options,
            key="salary_records_level"
        )

    # ------------------------------------------
    # APPLY FILTERS TO SALARY RECORDS
    # ------------------------------------------

    filtered_salary = s.copy()

    if selected_department != "All Departments":

        filtered_salary = filtered_salary[
            filtered_salary["Department_Name"].astype(str)
            == selected_department
        ]

    if selected_role != "All Job Roles":

        filtered_salary = filtered_salary[
            filtered_salary["Job_Role"].astype(str)
            == selected_role
        ]

    if selected_level != "All Job Levels":

        filtered_salary = filtered_salary[
            filtered_salary["Job_Level"].astype(str)
            == selected_level
        ]

    # ------------------------------------------
    # DISPLAY FILTERED RECORD COUNT
    # ------------------------------------------

    st.caption(
        f"Showing {len(filtered_salary):,} salary records"
    )

    # ------------------------------------------
    # DISPLAY SALARY TABLE
    # ------------------------------------------

    salary_columns = [
        "Employee_ID",
        "Employee_Name",
        "Department_Name",
        "Job_Role",
        "Job_Level",
        "Salary_Year",
        "Basic_Salary_INR",
        "HRA_INR",
        "DA_INR",
        "Other_Allowances_INR",
        "Gross_Salary_INR",
        "Deductions_INR",
        "Net_Salary_INR"
    ]

    available_columns = [
        col for col in salary_columns
        if col in filtered_salary.columns
    ]

    st.dataframe(
        filtered_salary[available_columns],
        use_container_width=True,
        hide_index=True
    )
