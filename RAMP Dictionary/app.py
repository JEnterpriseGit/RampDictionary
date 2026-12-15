# Import Streamlit library for building the web application UI
import streamlit as st

# Import Pandas library for data manipulation and analysis
import pandas as pd

# Import Regex for search term highlighting
import re

# PAGE SETTINGS
st.set_page_config(
    page_title="RAMP Reports Dictionary",
    page_icon="📊",
    layout="wide"
)

# Highlight Styling
st.markdown("""
<style>
mark {
    background-color: #ffff00;
    color: black;
    padding: 2px;
    border-radius: 3px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# PASSWORD PROTECTION
# =====================================

PASSWORD = "1234"

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:

    st.title("🔒 RAMP Reports Dictionary")

    st.markdown(
        "Please enter the password to access the Reports Dictionary."
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        if password == PASSWORD:
            st.session_state.authenticated = True
            st.rerun()

        else:
            st.error("❌ Incorrect password.")

    st.stop()

# =====================================
# LOAD DATA
# =====================================

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

df = pd.read_excel(
    BASE_DIR / "Ramp Reports Dictionary.xlsx",
    sheet_name="Reports"
)

# Clean column names
df.columns = df.columns.str.strip()

# Format Last Updated column
if "Last Updated" in df.columns:
    df["Last Updated"] = pd.to_datetime(
        df["Last Updated"],
        errors="coerce"
    ).dt.strftime("%d/%m/%Y")

# Replace NaN values
df = df.fillna("")

# =====================================
# HIGHLIGHT SEARCH TERMS
# =====================================

def highlight_text(text, search_term):

    if not search_term:
        return str(text)

    text = str(text)

    words = search_term.split()

    for word in words:

        pattern = re.compile(
            re.escape(word),
            re.IGNORECASE
        )

        text = pattern.sub(
            lambda m: f"<mark>{m.group(0)}</mark>",
            text
        )

    return text

# =====================================
# STANDARDISE DEPARTMENT VALUES
# =====================================

if "Department" in df.columns:

    def normalise_departments(value):

        if not str(value).strip():
            return ""

        departments = []

        for dept in str(value).split(","):

            dept = " ".join(dept.split())
            dept = dept.upper()

            if dept:
                departments.append(dept)

        return ", ".join(departments)

    df["Department"] = df["Department"].apply(
        normalise_departments
    )

# Create Report ID based on Excel row number
df.insert(0, "Report ID", df.index + 2)

# =====================================
# HEADER
# =====================================

st.title("📊 RAMP Reports Dictionary")

st.markdown(
    "Search and explore available reports."
)

# =====================================
# SIDEBAR
# =====================================

st.sidebar.header("🔍 Search & Filters")

# Logout Button
if st.sidebar.button("🔓 Logout"):
    st.session_state.authenticated = False
    st.rerun()

# Search column selector
search_column = st.sidebar.selectbox(
    "Search By",
    ["Search All"] + list(df.columns)
)

# Search box
search_text = st.sidebar.text_input(
    "Search"
)

# =====================================
# DEPARTMENT FILTER
# =====================================

department_set = set()

for value in df["Department"]:

    if str(value).strip():

        for dept in str(value).split(","):

            dept = dept.strip()

            if dept:
                department_set.add(dept)

department_list = sorted(department_set)

selected_departments = st.sidebar.multiselect(
    "Departments",
    department_list
)

# =====================================
# FILTER RESULTS
# =====================================

results = df.copy()

# SEARCH FILTER

if search_text:

    if search_column == "Search All":

        mask = results.astype(str).apply(
            lambda row: row.str.contains(
                search_text,
                case=False,
                na=False
            ).any(),
            axis=1
        )

        results = results[mask]

    else:

        results = results[
            results[search_column]
            .astype(str)
            .str.contains(
                search_text,
                case=False,
                na=False
            )
        ]

# DEPARTMENT FILTER

if selected_departments:

    results = results[
        results["Department"]
        .astype(str)
        .apply(
            lambda x: any(
                dept in [
                    d.strip()
                    for d in x.split(",")
                ]
                for dept in selected_departments
            )
        )
    ]

# =====================================
# RESULTS COUNT
# =====================================

st.subheader(
    f"📄 Results Found: {len(results)}"
)

# =====================================
# REPORT CARDS
# =====================================

for _, row in results.iterrows():

    report_id = row["Report ID"]

    report_name = row["Report Name"]

    with st.expander(
        f"#{report_id} | 📘 {report_name}"
    ):

        left, right = st.columns([3, 1])

        with left:

            st.markdown("### Description")

            st.markdown(
                highlight_text(
                    row["Description"],
                    search_text
                ),
                unsafe_allow_html=True
            )

            st.markdown("### Parameters")

            st.markdown(
                highlight_text(
                    row["Parameters"],
                    search_text
                ),
                unsafe_allow_html=True
            )

            st.markdown("### Data Results")

            st.markdown(
                highlight_text(
                    row["Data Results"],
                    search_text
                ),
                unsafe_allow_html=True
            )

            if "Potential Problems" in df.columns:

                st.markdown("### Potential Problems")

                st.markdown(
                    highlight_text(
                        row["Potential Problems"],
                        search_text
                    ),
                    unsafe_allow_html=True
                )

        with right:

            st.markdown("### Report ID")
            st.info(report_id)

            st.markdown("### Department")

            department_text = (
                row["Department"]
                if str(row["Department"]).strip()
                else "N/A"
            )

            st.markdown(
                highlight_text(
                    department_text,
                    search_text
                ),
                unsafe_allow_html=True
            )

            st.markdown("### Last Updated")

            st.write(
                row["Last Updated"]
                if str(row["Last Updated"]).strip()
                else "N/A"
            )

# =====================================
# FULL TABLE
# =====================================

st.markdown("---")

with st.expander("📋 View Complete Dictionary Table"):

    st.dataframe(
        results,
        height=700,
        width="stretch"
    )
