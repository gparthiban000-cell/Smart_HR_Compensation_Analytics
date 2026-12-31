
import streamlit as st
import plotly.express as px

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
            font=dict(
                color="#FFFFFF",
                size=19
            )
        ),

        legend=dict(
            bgcolor="#29251F",
            font=dict(
                color="#FFFFFF",
                size=13
            )
        ),

        hoverlabel=dict(
            bgcolor="#211E19",
            bordercolor="#C6A15B",
            font=dict(
                color="#FFFFFF",
                size=13
            )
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

    return fig



def show(data):

    # ==========================================
    # PAGE HEADER
    # ==========================================

    st.title("Salary Equity Analysis")

    st.write(
        "Compare salary patterns across gender, job level and experience. "
        "Differences alone do not prove discrimination."
    )

    # ==========================================
    # LOAD FILTERED SALARY DATA
    # ==========================================

    s = prepare_salary(data)

    if s.empty:
        st.info("No salary records match the selected filters.")
        return

    years = sorted(
        s["Salary_Year"].dropna().unique().tolist()
    )

    if not years:
        st.info("No salary year is available.")
        return

    # ==========================================
    # YEAR FILTER
    # ==========================================

    filter_col, empty_col = st.columns([1, 3])

    with filter_col:

        year = st.selectbox(
            "Salary year for comparison",
            years,
            index=len(years) - 1
        )

    s = s[s["Salary_Year"] == year]

    if s.empty:
        st.info("No records for this year.")
        return

    # ==========================================
    # GENDER PAY COMPARISON
    # ==========================================

    gender = (
        s.groupby("Gender", as_index=False)
        .agg(
            Employees=("Employee_ID", "nunique"),
            Average_Gross_Salary=("Gross_Salary_INR", "mean"),
            Median_Gross_Salary=("Gross_Salary_INR", "median")
        )
    )

    st.subheader("Gender Pay Comparison")

    if len(gender) >= 2:

        high = gender["Average_Gross_Salary"].max()
        low = gender["Average_Gross_Salary"].min()

        gap = ((high - low) / high * 100) if high else 0

        k1, k2, k3 = st.columns(3)

        k1.metric(
            "Employees Compared",
            f"{gender['Employees'].sum():,}"
        )

        k2.metric(
            "Highest Group Average",
            inr(high)
        )

        k3.metric(
            "Average Salary Difference",
            f"{gap:.1f}%"
        )

    else:

        st.metric(
            "Employees Compared",
            f"{gender['Employees'].sum():,}"
        )

    with st.container(border=True):

        st.caption("Gender-wise salary summary")

        st.dataframe(
            gender.style.format({
                "Average_Gross_Salary": "₹{:,.0f}",
                "Median_Gross_Salary": "₹{:,.0f}"
            }),
            use_container_width=True,
            hide_index=True
        )

    # ==========================================
    # SALARY DISTRIBUTION & JOB LEVEL
    # ==========================================

    st.subheader("Salary Comparison Analysis")

    left, right = st.columns(2)

    # ------------------------------------------
    # GROSS SALARY DISTRIBUTION
    # ------------------------------------------

    with left:

        st.caption("Gross salary distribution by gender")

        fig = px.box(
            s,
            x="Gender",
            y="Gross_Salary_INR",
            color="Gender",
            points="outliers",
            labels={
                "Gross_Salary_INR": "Gross salary (INR)"
            }
        )

        fig.update_layout(
            height=420,
            margin=dict(l=15, r=15, t=25, b=20)
        )

        fig = apply_chart_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # ------------------------------------------
    # AVERAGE SALARY BY JOB LEVEL
    # ------------------------------------------

    with right:

        st.caption("Average salary within each job level")

        level = (
            s.groupby(
                ["Job_Level", "Gender"],
                as_index=False
            )["Gross_Salary_INR"]
            .mean()
        )

        fig = px.bar(
            level,
            x="Job_Level",
            y="Gross_Salary_INR",
            color="Gender",
            barmode="group",
            labels={
                "Gross_Salary_INR": "Average gross salary (INR)"
            }
        )

        fig.update_layout(
            height=420,
            margin=dict(l=15, r=15, t=25, b=20)
        )

        fig = apply_chart_theme(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # ==========================================
    # SALARY VS EXPERIENCE
    # ==========================================

    st.subheader("Salary vs Experience Analysis")

    st.caption(
        "Explore how gross salary varies with employee experience, "
        "gender and job level."
    )

    fig = px.scatter(
        s,
        x="Experience_Years",
        y="Gross_Salary_INR",
        color="Gender",
        symbol="Job_Level",
        hover_data=[
            "Employee_Name",
            "Job_Role",
            "Department_Name"
        ],
        labels={
            "Experience_Years": "Experience (Years)",
            "Gross_Salary_INR": "Gross salary (INR)"
        }
    )

    fig.update_layout(
        height=480,
        margin=dict(l=15, r=15, t=25, b=20)
    )

    fig = apply_chart_theme(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ==========================================
    # INTERPRETATION NOTE
    # ==========================================

    st.warning(
        "Interpretation note: This is a descriptive comparison. "
        "A fair pay-equity study should control for job role, job level, "
        "experience, location, tenure and performance before drawing conclusions."
    )
