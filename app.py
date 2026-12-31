import streamlit as st
import plotly.express as px
import plotly.io as pio
import pandas as pd
import copy
import base64
from pathlib import Path

from utils.data_loader import load_data
from utils.filters import sidebar_filters, filter_frames

from pages import (
    payroll_overview,
    salary_analysis,
    salary_equity,
    bonus_analysis,
    compensation_trends,
    salary_history,
    employee_management
)


# =========================================
# PROJECT PATHS
# =========================================

BASE_DIR = Path(__file__).parent
ASSETS_DIR = BASE_DIR / "assets"


# =========================================
# PAGE CONFIGURATION
# =========================================

st.set_page_config(
    page_title="Smart HR Compensation Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================
# GLOBAL COFFEE-BROWN DATAFRAME STYLING
# =========================================
# Wrap Streamlit's dataframe renderer so DataFrames displayed by any
# imported dashboard page receive the same Pandas Styler formatting.

_original_st_dataframe = st.dataframe

def _coffee_brown_dataframe(data, *args, **kwargs):
    if isinstance(data, pd.DataFrame):
        row_styles = pd.DataFrame(
            [
                [
                    "background-color: #F5EDE3; color: #3E2723;"
                    if row_number % 2 == 0
                    else "background-color: #E8D8C5; color: #3E2723;"
                    for _ in data.columns
                ]
                for row_number in range(len(data))
            ],
            index=data.index,
            columns=data.columns
        )

        styled_data = (
            data.style
            .apply(lambda _: row_styles, axis=None)
            .set_table_styles([
                {
                    "selector": "th",
                    "props": [
                        ("background-color", "#795548"),
                        ("color", "#FFFFFF"),
                        ("font-weight", "bold"),
                        ("border-color", "#BFA58A")
                    ]
                },
                {
                    "selector": "td",
                    "props": [
                        ("border-color", "#D6C2AC"),
                        ("color", "#3E2723")
                    ]
                }
            ])
        )

        return _original_st_dataframe(styled_data, *args, **kwargs)

    return _original_st_dataframe(data, *args, **kwargs)

st.dataframe = _coffee_brown_dataframe


# =========================================
# PROFESSIONAL DARK CHART THEME
# =========================================

HR_COLORS = [
    "#9B3F68",
    "#C6A15B",
    "#B39DDB",
    "#E69A58",
    "#E58A8A",
    "#79B89A",
    "#D6C36A",
    "#B5A99A"
]

hr_theme = copy.deepcopy(pio.templates["plotly_dark"])

hr_theme.layout.update(

    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",

    font=dict(
        family="Inter, Segoe UI, Arial, sans-serif",
        color="#F5F0E6",
        size=13
    ),

    colorway=HR_COLORS,

    title=dict(
        font=dict(
            color="#F5F0E6",
            size=19
        )
    ),

    xaxis=dict(
        color="#C5BDAF",
        gridcolor="rgba(198,161,91,0.16)",
        zerolinecolor="#514638",
        linecolor="#C6A15B"
    ),

    yaxis=dict(
        color="#C5BDAF",
        gridcolor="rgba(198,161,91,0.16)",
        zerolinecolor="#514638",
        linecolor="#C6A15B"
    ),

    legend=dict(
        font=dict(color="#F5F0E6"),
        bgcolor="rgba(0,0,0,0)"
    ),

    margin=dict(
        l=45,
        r=30,
        t=55,
        b=45
    )
)

pio.templates["hr_dark"] = hr_theme

px.defaults.template = "hr_dark"

px.defaults.color_discrete_sequence = HR_COLORS

px.defaults.color_continuous_scale = [
    "#29251F",
    "#704B36",
    "#A87945",
    "#C6A15B",
    "#F5B942"
]


# =========================================
# HOME PAGE VIDEO BACKGROUND
# =========================================

def show_home_video_background():

    video_path = ASSETS_DIR / "background.mp4"

    if not video_path.exists():

        st.warning("Background video not found.")

        return

    with open(video_path, "rb") as video_file:

        video_bytes = video_file.read()

    video_base64 = base64.b64encode(
        video_bytes
    ).decode("utf-8")

    st.markdown(
        f"""
        <style>

        .stApp {{
            background: transparent !important;
        }}

        [data-testid="stAppViewContainer"] {{
            background: transparent !important;
        }}

        .main {{
            background: transparent !important;
        }}

        .main .block-container {{
            background: transparent !important;
            position: relative;
            z-index: 1;
        }}

        .home-video {{
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            object-fit: cover;
            z-index: -1;
            pointer-events: none;
            filter: brightness(0.32) contrast(1.15);
        }}

        .main h1 {{
            color: #FFFFFF !important;
            font-family: Inter, Segoe UI, Arial, sans-serif !important;
            font-size: 40px !important;
            font-weight: 850 !important;
            text-shadow: 2px 3px 8px #000000 !important;
            letter-spacing: 0.3px !important;
        }}

        .main h2 {{
            color: #F5B942 !important;
            font-family: Inter, Segoe UI, Arial, sans-serif !important;
            font-size: 29px !important;
            font-weight: 800 !important;
            text-shadow: 2px 2px 7px #000000 !important;
        }}

        .main h3 {{
            color: #FFFFFF !important;
            font-family: Inter, Segoe UI, Arial, sans-serif !important;
            font-size: 24px !important;
            font-weight: 750 !important;
            text-shadow: 2px 2px 7px #000000 !important;
        }}

        .main p,
        .main li {{
            color: #FFFFFF !important;
            font-family: Inter, Segoe UI, Arial, sans-serif !important;
            font-size: 17px !important;
            font-weight: 500 !important;
            line-height: 1.9 !important;
            text-shadow: 1px 2px 5px #000000 !important;
        }}

        .main hr {{
            border-color: rgba(245,185,66,0.65) !important;
        }}

        </style>

        

        <video class="home-video" autoplay muted loop playsinline>
            <source
                src="data:video/mp4;base64,{video_base64}"
                type="video/mp4"
            >
        </video>
        """,
        unsafe_allow_html=True
    )


# =========================================
# GLOBAL APPLICATION CSS
# =========================================

st.markdown("""
<style>


/* =====================================
   MAIN APPLICATION BACKGROUND
===================================== */

.stApp {
    background: linear-gradient(
        135deg,
        #171512 0%,
        #211E19 55%,
        #29251F 100%
    );

    background-attachment: fixed;
    color: #F5F0E6;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2.5rem;
    max-width: 1500px;
}


/* =====================================
   TOP HEADER
===================================== */

.stAppHeader,
header[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"] {
    background-color: #211E19 !important;
    color: #FFFFFF !important;
}


/* =====================================
   SIDEBAR
===================================== */

[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #12110F 0%,
        #211E19 55%,
        #29251F 100%
    );

    border-right: 1px solid #A87945;
}

[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #D8D0C2 !important;
}


/* =====================================
   SIDEBAR NAVIGATION
===================================== */

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,0.025);
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 9px 11px;
    margin-bottom: 5px;
    transition: all 0.25s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(245,185,66,0.10);
    border-color: #A87945;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: rgba(245,185,66,0.14);
    border: 1px solid #F5B942;
    box-shadow: 0 0 10px rgba(245,185,66,0.12);
}


/* =====================================
   HEADINGS
===================================== */

h1 {
    color: #F5F0E6 !important;
    font-weight: 800 !important;
    letter-spacing: -0.6px;
}

h2 {
    color: #F5B942 !important;
    font-weight: 750 !important;
}

h3 {
    color: #C6A15B !important;
    font-weight: 700 !important;
}


/* =====================================
   GENERAL TEXT
===================================== */

.stApp p,
.stApp li {
    color: #C5BDAF;
    line-height: 1.65;
}


/* =====================================
   KPI CARD BASE STYLE
===================================== */

[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;

    background: linear-gradient(
        145deg,
        rgba(59,45,34,0.82),
        rgba(33,30,25,0.88)
    );

    border: 1px solid rgba(245,185,66,0.45);
    border-radius: 14px;
    padding: 20px;

    box-shadow:
        0 0 8px rgba(245,185,66,0.15),
        0 0 18px rgba(245,185,66,0.08);

    transition: all 0.3s ease;
}


/* KPI HOVER GLOW */

[data-testid="stMetric"]:hover {
    border-color: #F5B942;

    box-shadow:
        0 0 8px rgba(245,185,66,0.55),
        0 0 20px rgba(245,185,66,0.30),
        0 0 35px rgba(245,185,66,0.15);

    transform: translateY(-4px);
}

/* =====================================
   ANIMATED GOLDEN KPI TOP BORDER
===================================== */

[data-testid="stMetric"] {
    position: relative;
    overflow: hidden;
}


/* Animation movement */

@keyframes kpiTopSweep {
    0% {
        left: -45%;
    }

    100% {
        left: 110%;
    }
}

/* KPI LABEL */

[data-testid="stMetricLabel"] {
    color: #C5BDAF !important;
    font-weight: 650 !important;
}


/* KPI VALUE */

[data-testid="stMetricValue"] {
    color: #F5B942 !important;
    font-weight: 800 !important;
}


/* KPI DELTA */

[data-testid="stMetricDelta"] {
    color: #C6A15B !important;
}

/* =====================================
   CONTAINERS
===================================== */

[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid rgba(198,161,91,0.35) !important;
    border-radius: 14px !important;
}


/* =====================================
   BUTTONS
===================================== */

.stButton button,
.stDownloadButton button {
    background: linear-gradient(
        100deg,
        #704B36,
        #A87945
    );

    color: #FFFFFF !important;

    border: 1px solid #C6A15B;
    border-radius: 9px;

    font-weight: 700;

    box-shadow:
        0 0 6px rgba(245,185,66,0.15);

    transition: all 0.3s ease;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: linear-gradient(
        100deg,
        #C6A15B,
        #F5B942
    );

    border-color: #F5B942;
    color: #171512 !important;

    box-shadow:
        0 0 10px rgba(245,185,66,0.55),
        0 0 22px rgba(245,185,66,0.25);

    transform: translateY(-2px);
}


/* =====================================
   INPUT FIELDS
===================================== */

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    border: 1px solid #B87945 !important;
    border-radius: 9px !important;
    font-size: 15px !important;
}

/* Placeholder text */
.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #777777 !important;
    opacity: 1 !important;
}

/* =====================================
   DROPDOWNS
===================================== */

[data-baseweb="select"] > div {
    background-color: #29251F !important;
    color: #F5F0E6 !important;
    border: 1px solid #514638 !important;
    border-radius: 9px !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"] {
    background-color: #29251F !important;
}


/* =====================================
   DATA TABLES — COFFEE BROWN
===================================== */

/* Warm cream surface around every Streamlit dataframe */
[data-testid="stDataFrame"],
[data-testid="stTable"],
[data-testid="stDataEditor"] {
    background: #F5EDE3 !important;
    border: 1px solid #BFA58A !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    box-shadow: 0 3px 12px rgba(35, 24, 16, 0.16);
}

/* Table fallback styling (works for HTML tables) */
[data-testid="stTable"] table {
    background: #F5EDE3 !important;
    color: #3E2723 !important;
    border-collapse: collapse !important;
}

[data-testid="stTable"] thead th {
    background: #795548 !important;
    color: #FFFFFF !important;
    border-color: #BFA58A !important;
}

[data-testid="stTable"] tbody tr:nth-child(odd) {
    background: #F5EDE3 !important;
}

[data-testid="stTable"] tbody tr:nth-child(even) {
    background: #E8D8C5 !important;
}

[data-testid="stTable"] tbody td {
    color: #3E2723 !important;
    border-color: #D6C2AC !important;
}

/*
For st.dataframe's interactive grid, Streamlit renders cells in its
data-grid component. This CSS styles the visible frame; to guarantee
cell-by-cell colors inside that grid, apply a pandas Styler to each
st.dataframe(df) call in the individual page modules.
*/


/* =====================================
   ALERTS
===================================== */

[data-testid="stAlert"] {
    background: #29251F;
    border: 1px solid #A87945;
    border-radius: 11px;
    color: #F5F0E6;
}


/* =====================================
   CAPTIONS AND LINKS
===================================== */

.stCaption,
[data-testid="stCaptionContainer"] {
    color: #A99F90 !important;
}

a {
    color: #F5B942 !important;
    font-weight: 600;
}

a:hover {
    color: #C6A15B !important;
}


/* =====================================
   EXPANDERS
===================================== */

[data-testid="stExpander"] {
    background: #211E19;
    border: 1px solid #514638;
    border-radius: 12px;
}

[data-testid="stExpander"] summary {
    color: #F5F0E6 !important;
}


/* =====================================
   DIVIDERS
===================================== */

hr {
    border-color: rgba(198,161,91,0.45) !important;
}


/* =====================================
   PAGE TITLE GLOW
===================================== */

.stApp h1 {
    text-shadow:
        0 0 5px rgba(245,185,66,0.35),
        0 0 12px rgba(245,185,66,0.15);
}


/* =====================================
   SECTION HEADING GLOW
===================================== */

.stApp h2,
.stApp h3 {
    text-shadow:
        0 0 6px rgba(245,185,66,0.25);
}

/* ==========================================
   GOLDEN LEAF EMOJI SIDEBAR DECORATION
========================================== */

[data-testid="stSidebar"] {
    position: relative;
    overflow: hidden;
}

/* Upper golden leaves */

[data-testid="stSidebar"]::before {
    content: "🍂 🍁";

    position: absolute;
    top: 75px;
    right: 8px;

    font-size: 38px;
    opacity: 0.45;

    filter: sepia(1) saturate(2) brightness(1.1);

    transform: rotate(-18deg);

    pointer-events: none;
    z-index: 0;
}

/* Lower golden leaves */

[data-testid="stSidebar"]::after {
    content: "🍂 🍂";

    position: absolute;
    bottom: 45px;
    right: 12px;

    font-size: 48px;
    opacity: 0.40;

    filter: sepia(1) saturate(2) brightness(1.1);

    transform: rotate(22deg);

    pointer-events: none;
    z-index: 0;
}

/* Keep sidebar content above decoration */

[data-testid="stSidebar"] > div:first-child {
    position: relative;
    z-index: 1;
}

/* =====================================
   SIDEBAR CAPTION FONT COLOUR
===================================== */

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #FFFFFF  !important;
    font-size: 15px !important;
    font-weight: 500 !important;
}


/* =====================================
   PAGE CAPTION FONT COLOUR
===================================== */

[data-testid="stCaptionContainer"] p {
    color: #FFFFFF  !important;
    font-size: 15px !important;
    font-weight: 500 !important;
}

</style>
""", unsafe_allow_html=True)


# =========================================
# LOAD DATA FROM MYSQL
# =========================================

def get_data():

    return load_data()


try:

    raw = get_data()

    if not raw:

        st.error("Unable to load data from MySQL.")

        st.stop()

except Exception as error:

    st.error(f"Could not load MySQL data: {error}")

    st.stop()


# =========================================
# INDIVIDUAL EMPLOYEE FILTER HELPERS
# =========================================

def get_employee_options(frames):
    """Collect unique Employee_ID values from the loaded data frames."""
    employee_ids = set()

    if isinstance(frames, dict):
        iterable = frames.values()
    else:
        iterable = []

    for frame in iterable:
        if hasattr(frame, "columns") and "Employee_ID" in frame.columns:
            values = frame["Employee_ID"].dropna().astype(str).unique()
            employee_ids.update(values.tolist())

    return sorted(employee_ids)


def filter_employee_frames(frames, selected_employee):
    """Filter every employee-level DataFrame without changing aggregate tables."""
    if selected_employee == "All Employees":
        return frames

    if not isinstance(frames, dict):
        return frames

    filtered_frames = {}

    for key, frame in frames.items():
        if hasattr(frame, "columns") and "Employee_ID" in frame.columns:
            employee_mask = (
                frame["Employee_ID"].astype(str) == str(selected_employee)
            )
            filtered_frames[key] = frame.loc[employee_mask].copy()
        else:
            # Keep lookup/aggregate tables that do not contain Employee_ID.
            filtered_frames[key] = frame

    return filtered_frames


# =========================================
# SIDEBAR BRANDING
# =========================================

logo_path = ASSETS_DIR / "company_logo.webp"

if logo_path.exists():

    st.sidebar.image(
        str(logo_path),
        use_container_width=True
    )

else:

    st.sidebar.warning("Company logo not found.")


st.sidebar.caption(
    "Smart HR Compensation Analytics"
)

st.sidebar.divider()


# =========================================
# SIDEBAR NAVIGATION
# =========================================

page = st.sidebar.radio(
    "Select Dashboard",
    [
        "🏠 Home",
        "👥 Employee Management",
        "💳 Payroll Overview",
        "💰 Salary Analysis",
        "⚖️ Salary Equity",
        "🎁 Bonus & Incentives",
        "📈 Compensation Trends",
        "📅 Salary History"
    ],
    index=0
)





# =========================================
# HOME PAGE
# =========================================

if page == "🏠 Home":

    show_home_video_background()

    # =====================================
    # COMPANY LOGO + WELCOME HEADING
    # =====================================

    logo_path = ASSETS_DIR / "logo.png"
 
    col1, col2, col3 = st.columns(
        [1, 5, 1],
        vertical_alignment="center"
    )

    with col1:

        if logo_path.exists():

            st.image(
                str(logo_path),
                width=125
            )

        else:
            st.warning("Company logo not found. Check assets/logo.png")

    with col2:

        st.markdown("""
<div style="text-align:left; padding:15px 0 15px 10px;">

<h1 style="
    color:#F5B942;
    font-size:38px;
    font-weight:800;
    margin:0 0 12px 0;
    letter-spacing:0.5px;
">
Welcome to M&P Solutions
</h1>

<p style="
    color:#F5F0E6;
    font-size:18px;
    margin:0;
    letter-spacing:0.5px;
">
Technology • Innovation • Business Intelligence
</p>

</div>
""", unsafe_allow_html=True)

    st.markdown("""
<hr style="
    border:none;
    height:1px;
    background:rgba(245,185,66,0.4);
    margin:30px 0 40px 0;
">
""", unsafe_allow_html=True)


    # =====================================
    # COMPANY OVERVIEW
    # =====================================

    st.header("About M&P Solutions")

    st.write("""
    M&P Solutions is a technology-focused company identity
    committed to delivering innovative and data-driven solutions.

    We focus on helping organizations transform information
    into meaningful insights, improve business understanding
    and support smarter decision-making.

    Our approach combines technology, analytical thinking
    and innovation to address business challenges.
    """)

    st.divider()


    # =====================================
    # OUR MISSION AND VISION
    # =====================================

    st.header("Our Mission & Vision")

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("""
<div style="
    background:linear-gradient(135deg,#3B2D22,#29251F);
    border:1px solid #A87945;
    border-radius:14px;
    padding:22px;
    min-height:180px;
    box-shadow:0 4px 15px rgba(0,0,0,0.3);
">

<h3 style="color:#F5B942;">
🎯 Our Mission
</h3>

<p style="color:#F5F0E6; line-height:1.7;">
To provide meaningful technology-driven solutions
that help organizations make informed decisions
and improve business performance.
</p>

</div>
""", unsafe_allow_html=True)

    with col2:

        st.markdown("""
<div style="
    background:linear-gradient(135deg,#3B2D22,#29251F);
    border:1px solid #A87945;
    border-radius:14px;
    padding:22px;
    min-height:180px;
    box-shadow:0 4px 15px rgba(0,0,0,0.3);
">

<h3 style="color:#F5B942;">
🔭 Our Vision
</h3>

<p style="color:#F5F0E6; line-height:1.7;">
To represent innovation and excellence by
making technology and data analytics valuable
tools for better business decisions.
</p>

</div>
""", unsafe_allow_html=True)

    st.divider()


    # =====================================
    # OUR SERVICES
    # =====================================

    st.header("Our Areas of Focus")

    col1, col2, col3 = st.columns(3)

    service_card = """
<div style="
    background:linear-gradient(135deg,#3B2D22,#29251F);
    border:1px solid #A87945;
    border-radius:12px;
    padding:20px 12px;
    min-height:145px;
    text-align:center;
    box-shadow:0 4px 12px rgba(0,0,0,0.3);
    transition:all 0.3s ease;
">

<div style="font-size:30px;">
{icon}
</div>

<h4 style="color:#F5B942;">
{title}
</h4>

<p style="color:#F5F0E6;font-size:13px;">
{description}
</p>

</div>
"""

    with col1:

        st.markdown(
            service_card
            .replace("{icon}", "📊")
            .replace("{title}", "Data Analytics")
            .replace(
                "{description}",
                "Turning business data into meaningful insights."
            ),
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            service_card
            .replace("{icon}", "💻")
            .replace("{title}", "Technology Solutions")
            .replace(
                "{description}",
                "Using technology to address business needs."
            ),
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            service_card
            .replace("{icon}", "📈")
            .replace("{title}", "Business Intelligence")
            .replace(
                "{description}",
                "Supporting informed and smarter decisions."
            ),
            unsafe_allow_html=True
        )

    st.divider()


    # =====================================
    # COMPANY FOOTER
    # =====================================

    st.markdown("""
<div style="
    background:linear-gradient(135deg,#29251F,#3B2D22);
    color:#F5B942;
    border:1px solid #F5B942;
    border-radius:12px;
    padding:18px;
    text-align:center;
    box-shadow:0 0 14px rgba(245,185,66,0.2);
">

<h3 style="margin:0;color:#F5B942;">
M&P Solutions
</h3>

<p style="color:#F5F0E6;margin-top:8px;">
Technology-driven thinking for smarter business decisions.
</p>

</div>
""", unsafe_allow_html=True)




# =========================================
# EMPLOYEE MANAGEMENT
# =========================================

elif page == "👥 Employee Management":

    employee_management.show(raw)


# =========================================
# OTHER DASHBOARDS
# =========================================

else:

    selections = sidebar_filters(raw)

    data = filter_frames(raw, selections)

    # Global employee selector for all analytical dashboard pages.
    employee_options = get_employee_options(raw)

    if employee_options:
        selected_employee = st.sidebar.selectbox(
            "Individual Employee Analysis",
            ["All Employees"] + employee_options,
            index=0,
            help="Choose an employee to filter employee-level charts on this page."
        )
    else:
        selected_employee = "All Employees"
        st.sidebar.caption(
            "Employee-level filtering is unavailable: no Employee_ID column was found."
        )

    # Apply the same employee selection to the page data and raw data used
    # by Salary History. Existing page function signatures stay unchanged.
    data = filter_employee_frames(data, selected_employee)
    employee_raw = filter_employee_frames(raw, selected_employee)

    if page == "💳 Payroll Overview":

        payroll_overview.show(data)

    elif page == "💰 Salary Analysis":

        salary_analysis.show(data)

    elif page == "⚖️ Salary Equity":

        salary_equity.show(data)

    elif page == "🎁 Bonus & Incentives":

        bonus_analysis.show(data)

    elif page == "📈 Compensation Trends":

        compensation_trends.show(data)

    elif page == "📅 Salary History":

        salary_history.show_salary_history(employee_raw)