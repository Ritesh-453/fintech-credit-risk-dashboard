"""Credit Risk Portfolio Analysis

A Streamlit dashboard for exploring loan-level LendingClub data.

Expected input:
    loans_export.csv in the same directory as this file.

The dashboard is descriptive: it highlights patterns in the supplied loan
records and does not establish that any observed factor caused a default.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# -----------------------------------------------------------------------------
# Page and visual style
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Credit Risk Portfolio Analysis",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Neutral, finance-oriented palette. Accent colours are used sparingly and are
# not the only way information is communicated.
INK = "#1F2937"
MUTED = "#64748B"
NAVY = "#24496B"
BLUE = "#3F7198"
PALE_BLUE = "#E8F0F6"
BORDER = "#DCE3E9"
GRID = "#E9EEF2"
SURFACE = "#FFFFFF"
PAGE = "#F5F7F9"
AMBER = "#B7791F"

st.markdown(
    f"""
    <style>
    :root {{ color-scheme: light; }}
    html, body, [data-testid="stAppViewContainer"] {{
        background: {PAGE} !important;
        color: {INK};
    }}
    /* Hide Streamlit Cloud's own header controls (Share, GitHub, star, edit).
       These are platform controls, not dashboard content. */
    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    .stAppToolbar,
    [data-testid="stDecoration"] {{
        display: none !important;
        height: 0 !important;
    }}
    [data-testid="stSidebar"] {{ display: none !important; }}
    [data-testid="stSidebarCollapsedControl"] {{ display: none !important; }}
    #MainMenu, footer {{ visibility: hidden; }}

    .block-container {{
        width: 100% !important;
        max-width: 100% !important;
        padding: 0.42rem 1.35rem 0.18rem 1.35rem;
        margin: 0 auto;
    }}
    h1, h2, h3 {{ color: {INK}; letter-spacing: -0.02em; }}
    .block-container h1 {{
        font-size: clamp(2.05rem, 2.45vw, 2.65rem) !important;
        line-height: 1.06 !important;
        font-weight: 750 !important;
        margin: 0.02rem 0 0.08rem 0 !important;
    }}
    h2 {{ font-size: 1.2rem; font-weight: 650; }}
    p, li, label {{ line-height: 1.35; }}
    [data-testid="stVerticalBlock"] {{ gap: 0.30rem; }}

    [data-testid="stMetric"] {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 9px;
        padding: 0.68rem 0.9rem;
        min-height: 88px;
    }}
    [data-testid="stMetricLabel"] {{ color: {MUTED}; font-size: 0.82rem; }}
    [data-testid="stMetricValue"] {{ color: {INK}; font-size: 1.55rem; font-weight: 700; }}

    div.stButton > button,
    [data-testid="stPopover"] button {{
        border-radius: 7px;
        min-height: 2.45rem;
        font-weight: 600;
        border: 1px solid {BORDER};
    }}
    [data-testid="stPopover"] button,
    [data-testid="stPopoverButton"] {{
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        width: 100% !important;
        min-width: 128px !important;
        min-height: 2.8rem !important;
        height: 2.8rem !important;
        padding: 0.55rem 1rem !important;
        background: {SURFACE} !important;
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        border: 1px solid {BLUE} !important;
        border-radius: 7px !important;
        font-size: 0.95rem !important;
        line-height: 1.2 !important;
        font-weight: 650 !important;
        opacity: 1 !important;
        visibility: visible !important;
        box-shadow: none !important;
    }}
    [data-testid="stPopover"] button:hover,
    [data-testid="stPopoverButton"]:hover {{
        background: {PALE_BLUE} !important;
        border-color: {NAVY} !important;
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}
    [data-testid="stPopover"] button *,
    [data-testid="stPopoverButton"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        opacity: 1 !important;
        visibility: visible !important;
        font-size: 0.95rem !important;
        line-height: 1.2 !important;
    }}
    [data-testid="stPopover"] button p {{ margin: 0 !important; }}
    [data-testid="stPopoverBody"] {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 9px;
    }}
    /* Filter controls: keep every field and selected tag in the white/blue palette. */
    [data-testid="stPopoverBody"] label {{ color: {INK} !important; font-weight: 600 !important; }}
    [data-testid="stPopoverBody"] [data-baseweb="select"] > div,
    [data-testid="stPopoverBody"] [data-baseweb="select"] > div > div {{
        background: {SURFACE} !important;
        border-color: {BORDER} !important;
        color: {INK} !important;
        min-height: 2.35rem;
        box-shadow: none !important;
    }}
    [data-testid="stPopoverBody"] [data-baseweb="select"] input,
    [data-testid="stPopoverBody"] [data-baseweb="select"] [role="combobox"] {{
        color: {INK} !important;
        -webkit-text-fill-color: {INK} !important;
    }}
    [data-testid="stPopoverBody"] [data-baseweb="tag"] {{
        background: {PALE_BLUE} !important;
        border: 1px solid #C8D9E7 !important;
        color: {NAVY} !important;
        border-radius: 5px !important;
    }}
    [data-testid="stPopoverBody"] [data-baseweb="tag"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}
    [data-testid="stPopoverBody"] [data-baseweb="tag"] svg {{ fill: {NAVY} !important; }}

    /* Reset button: explicit high-contrast treatment inside the filter popup. */
    [data-testid="stPopoverBody"] .stButton button,
    [data-testid="stPopoverBody"] button[kind="secondary"],
    [data-testid="stPopoverBody"] button[data-testid*="BaseButton"] {{
        width: 100% !important;
        min-height: 2.5rem !important;
        background: {PALE_BLUE} !important;
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        border: 1px solid #B8CCDC !important;
        border-radius: 7px !important;
        opacity: 1 !important;
        box-shadow: none !important;
    }}
    [data-testid="stPopoverBody"] .stButton button *,
    [data-testid="stPopoverBody"] button[kind="secondary"] *,
    [data-testid="stPopoverBody"] button[data-testid*="BaseButton"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        opacity: 1 !important;
    }}
    [data-testid="stPopoverBody"] .stButton button:hover {{
        background: #DCEAF4 !important;
        border-color: {BLUE} !important;
    }}

    /* Make all tab labels readable; inactive labels must never inherit white text. */
    [data-testid="stTabs"] [role="tablist"] {{
        gap: 0.35rem;
        border-bottom: 1px solid {BORDER};
    }}
    [data-testid="stTabs"] [role="tab"],
    [data-testid="stTabs"] [data-baseweb="tab"] {{
        color: {INK} !important;
        -webkit-text-fill-color: {INK} !important;
        font-size: 0.9rem !important;
        font-weight: 600 !important;
        padding: 0.55rem 0.9rem !important;
        opacity: 1 !important;
        visibility: visible !important;
        filter: none !important;
    }}
    [data-testid="stTabs"] [role="tab"] *,
    [data-testid="stTabs"] [data-baseweb="tab"] * {{
        color: {INK} !important;
        -webkit-text-fill-color: {INK} !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    [data-testid="stTabs"] [role="tab"][aria-selected="true"],
    [data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        border-bottom-color: {BLUE} !important;
    }}
    [data-testid="stTabs"] [role="tab"][aria-selected="true"] *,
    [data-testid="stTabs"] [data-baseweb="tab"][aria-selected="true"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}
    /* Fallback selectors for Streamlit versions whose tab/popover wrappers differ. */
    button[role="tab"], button[data-baseweb="tab"],
    button[role="tab"] *, button[data-baseweb="tab"] * {{
        color: {INK} !important;
        -webkit-text-fill-color: {INK} !important;
        opacity: 1 !important;
        visibility: visible !important;
    }}
    button[role="tab"][aria-selected="true"],
    button[data-baseweb="tab"][aria-selected="true"],
    button[role="tab"][aria-selected="true"] *,
    button[data-baseweb="tab"][aria-selected="true"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
    }}
    /* Explicitly style the secondary Reset filters button even if the popover
       content is rendered in a portal outside the popover wrapper. */
    button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {{
        background: {PALE_BLUE} !important;
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        border: 1px solid #B8CCDC !important;
        opacity: 1 !important;
    }}
    button[kind="secondary"] *, button[data-testid="stBaseButton-secondary"] * {{
        color: {NAVY} !important;
        -webkit-text-fill-color: {NAVY} !important;
        opacity: 1 !important;
    }}
    [data-testid="stPlotlyChart"] {{ margin-bottom: -0.9rem; }}

    .page-kicker {{
        color: {NAVY}; font-size: 0.72rem; font-weight: 750;
        letter-spacing: 0.085em; text-transform: uppercase; margin-bottom: 0.16rem;
        line-height: 1.25;
    }}
    .page-description {{
        display: block !important;
        position: relative;
        z-index: 1;
        color: {MUTED}; font-size: 0.94rem; line-height: 1.4;
        max-width: 900px;
        min-height: 1.35rem;
        margin: 0.08rem 0 0.95rem 0 !important;
        padding-bottom: 0.1rem;
        overflow: visible !important;
    }}
    .section-intro {{
        color: {MUTED}; margin-top: -0.22rem; margin-bottom: 0.3rem;
        font-size: 0.86rem; line-height: 1.35;
    }}
    .small-note {{ color: {MUTED}; font-size: 0.76rem; }}

    @media (max-width: 900px) {{
        .block-container {{ padding: 0.75rem 1rem 0.4rem 1rem; }}
        h1 {{ font-size: 1.55rem; }}
        [data-testid="stMetricValue"] {{ font-size: 1.25rem; }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Data loading and preparation
# -----------------------------------------------------------------------------

DATA_FILE = Path(__file__).resolve().parent / "loans_export.csv"
REQUIRED_COLUMNS = {"is_default", "loan_amnt", "int_rate"}
NUMERIC_COLUMNS = ["is_default", "loan_amnt", "int_rate", "dti", "annual_inc"]
GRADE_ORDER = ["A", "B", "C", "D", "E", "F", "G"]


@st.cache_data(show_spinner="Loading loan records...")
def load_data(file_path: str, modified_time: float) -> pd.DataFrame:
    """Load and prepare the CSV. modified_time keeps the cache current."""
    del modified_time  # Included in the cache key so edits to the CSV refresh it.
    data = pd.read_csv(file_path, low_memory=False)

    for column in NUMERIC_COLUMNS:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    if "issue_d" in data.columns:
        data["issue_d"] = pd.to_datetime(data["issue_d"], errors="coerce")

    for column in ["grade", "term", "purpose", "addr_state"]:
        if column in data.columns:
            data[column] = data[column].astype("string").str.strip()
            data[column] = data[column].replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

    # A default indicator should be binary. Drop unrecognised values rather
    # than silently treating them as paid or defaulted.
    if "is_default" in data.columns:
        data.loc[~data["is_default"].isin([0, 1]), "is_default"] = np.nan

    # Derived categories are created only when the source fields are present.
    if "dti" in data.columns:
        data["dti_bucket"] = pd.cut(
            data["dti"],
            bins=[-np.inf, 10, 20, 30, np.inf],
            labels=["10 or less", "10–20", "20–30", "Above 30"],
            right=True,
        )

    if "annual_inc" in data.columns:
        data["income_bucket"] = pd.cut(
            data["annual_inc"],
            bins=[-np.inf, 30000, 60000, 100000, np.inf],
            labels=["$30k or less", "$30k–$60k", "$60k–$100k", "Above $100k"],
            right=True,
        )

    return data


def show_data_error(message: str) -> None:
    st.error(message)
    st.stop()


if not DATA_FILE.exists():
    show_data_error(
        "The file `loans_export.csv` was not found. Place it in the same folder "
        "as `dashboard.py`, then refresh the page."
    )

try:
    df = load_data(str(DATA_FILE), DATA_FILE.stat().st_mtime)
except Exception as exc:  # Give a useful message instead of a blank dashboard.
    show_data_error(f"Could not read `loans_export.csv`: {exc}")

missing_required = sorted(REQUIRED_COLUMNS.difference(df.columns))
if missing_required:
    show_data_error(
        "The dataset is missing required column(s): "
        + ", ".join(f"`{column}`" for column in missing_required)
        + ". Check the CSV export before running the dashboard."
    )

if df.empty:
    show_data_error("The CSV file is present, but it contains no loan records.")


# -----------------------------------------------------------------------------
# Formatting and chart helpers
# -----------------------------------------------------------------------------


def money_compact(value: float) -> str:
    if pd.isna(value):
        return "—"
    absolute = abs(value)
    if absolute >= 1_000_000_000:
        return f"${value / 1_000_000_000:,.2f}B"
    if absolute >= 1_000_000:
        return f"${value / 1_000_000:,.1f}M"
    if absolute >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.0f}"


def percentage(value: float) -> str:
    return "—" if pd.isna(value) else f"{value * 100:.2f}%"


def ordered_values(series: pd.Series) -> list[str]:
    values = [str(value) for value in series.dropna().unique()]
    if values and all(value in GRADE_ORDER for value in values):
        return [value for value in GRADE_ORDER if value in values]
    return sorted(values)


def style_chart(fig, height: int = 380):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(255,255,255,0)",
        plot_bgcolor=SURFACE,
        font={"family": "Arial, sans-serif", "size": 12, "color": INK},
        title={"font": {"size": 15, "color": INK}, "x": 0.02, "xanchor": "left"},
        margin={"l": 34, "r": 22, "t": 52, "b": 38},
        hoverlabel={"bgcolor": SURFACE, "font": {"color": INK}},
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER,
        tickfont={"color": MUTED, "size": 11},
        title_font={"color": MUTED, "size": 11},
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=GRID,
        zeroline=False,
        tickfont={"color": MUTED, "size": 11},
        title_font={"color": MUTED, "size": 11},
    )
    return fig


def set_bar_baseline(fig, axis: str = "y"):
    """Make bar charts start visibly at zero rather than floating above it."""
    axis_method = getattr(fig, f"update_{axis}axes")
    axis_method(
        rangemode="tozero",
        zeroline=True,
        zerolinecolor=BLUE,
        zerolinewidth=1.5,
    )
    return fig


def display_chart(fig, key: str) -> None:
    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False, "responsive": True},
        key=key,
    )


def grouped_default_rate(data: pd.DataFrame, group_column: str) -> pd.DataFrame:
    valid = data.dropna(subset=[group_column, "is_default"])
    if valid.empty:
        return pd.DataFrame(columns=[group_column, "default_rate", "loans"])
    result = (
        valid.groupby(group_column, observed=True)
        .agg(default_rate=("is_default", "mean"), loans=("is_default", "size"))
        .reset_index()
    )
    result["default_rate"] = result["default_rate"] * 100
    return result


def chart_or_message(data: pd.DataFrame, message: str) -> bool:
    if data.empty:
        st.info(message)
        return False
    return True



# -----------------------------------------------------------------------------
# Header, one-button filters and compact portfolio summary
# -----------------------------------------------------------------------------

grade_options = ordered_values(df["grade"]) if "grade" in df.columns else []
term_options = sorted(df["term"].dropna().astype(str).unique().tolist()) if "term" in df.columns else []
purpose_options = sorted(df["purpose"].dropna().astype(str).unique().tolist()) if "purpose" in df.columns else []

# Initialise filter state once. The reset button restores these defaults.
if "filter_grades" not in st.session_state:
    st.session_state["filter_grades"] = grade_options
if "filter_terms" not in st.session_state:
    st.session_state["filter_terms"] = term_options
if "filter_purposes" not in st.session_state:
    st.session_state["filter_purposes"] = purpose_options


def reset_filters() -> None:
    st.session_state["filter_grades"] = grade_options
    st.session_state["filter_terms"] = term_options
    st.session_state["filter_purposes"] = purpose_options


header_text, header_filter = st.columns(
    [7.2, 1.25], gap="medium", vertical_alignment="top"
)
with header_text:
    st.markdown('<div class="page-kicker">Capital One vs. Wonga · Credit risk case study</div>', unsafe_allow_html=True)
    st.title("Credit Risk Portfolio Analysis")
    st.markdown(
        "<div class='page-description'>How data analysis can shape lending decisions.</div>",
        unsafe_allow_html=True,
    )
with header_filter:
    with st.popover("Filters", use_container_width=True):
        st.caption("Select the loan records to include in the analysis.")
        if grade_options:
            st.multiselect(
                "Credit grade",
                options=grade_options,
                key="filter_grades",
                help="Choose one or more LendingClub credit grades.",
            )
        if term_options:
            st.multiselect("Loan term", options=term_options, key="filter_terms")
        if purpose_options:
            st.multiselect("Loan purpose", options=purpose_options, key="filter_purposes")
        st.button("Reset filters", on_click=reset_filters, use_container_width=True, type="secondary", key="reset_filters_button")

selected_grades = st.session_state["filter_grades"]
selected_terms = st.session_state["filter_terms"]
selected_purposes = st.session_state["filter_purposes"]

filtered = df.copy()
if "grade" in filtered.columns:
    filtered = filtered[filtered["grade"].isin(selected_grades)]
if "term" in filtered.columns:
    filtered = filtered[filtered["term"].isin(selected_terms)]
if "purpose" in filtered.columns:
    filtered = filtered[filtered["purpose"].isin(selected_purposes)]

if filtered.empty:
    st.warning("No records match the selected filters. Open Filters and broaden your selection.")
    st.stop()

valid_defaults = filtered["is_default"].dropna()
default_rate = valid_defaults.mean() if not valid_defaults.empty else np.nan
loan_amount_total = filtered["loan_amnt"].sum(min_count=1)
average_interest = filtered["int_rate"].mean()

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Loans in view", f"{len(filtered):,}")
with m2:
    st.metric("Observed default rate", percentage(default_rate))
with m3:
    st.metric("Total loan amount", money_compact(loan_amount_total))
with m4:
    st.metric("Average interest rate", "—" if pd.isna(average_interest) else f"{average_interest:.2f}%")

# -----------------------------------------------------------------------------
# Analysis sections
# -----------------------------------------------------------------------------

tab_overview, tab_risk, tab_affordability, tab_geography = st.tabs(
    ["Overview", "Risk segmentation", "Affordability", "Geography & purpose"]
)

with tab_overview:
    st.markdown("### Portfolio overview")
    st.markdown(
        '<div class="section-intro">A high-level view of default patterns and loan activity over time.</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)

    with c1:
        if "grade" not in filtered.columns:
            st.info("The `grade` column is not available in this CSV.")
        else:
            grade_data = grouped_default_rate(filtered, "grade")
            if chart_or_message(grade_data, "There are no graded loans in the current selection."):
                grade_data["grade"] = pd.Categorical(
                    grade_data["grade"], categories=GRADE_ORDER, ordered=True
                ) if set(grade_data["grade"].astype(str)).issubset(set(GRADE_ORDER)) else grade_data["grade"]
                grade_data = grade_data.sort_values("grade")
                fig = px.bar(
                    grade_data,
                    x="grade",
                    y="default_rate",
                    title="Observed default rate by credit grade",
                    labels={"grade": "Credit grade", "default_rate": "Default rate (%)"},
                    hover_data={"loans": True, "default_rate": ":.2f"},
                    color_discrete_sequence=[NAVY],
                )
                fig.update_traces(marker_line_width=0)
                fig.update_yaxes(title="Default rate (%)", ticksuffix="%")
                set_bar_baseline(fig, "y")
                display_chart(style_chart(fig, 390), "overview_grade_default")

    with c2:
        if "issue_d" not in filtered.columns:
            st.info("The `issue_d` column is not available, so a monthly trend cannot be shown.")
        else:
            trend_source = filtered.dropna(subset=["issue_d"])
            if trend_source.empty:
                st.info("No valid issue dates are available in the current selection.")
            else:
                trend = (
                    trend_source.assign(month=trend_source["issue_d"].dt.to_period("M").dt.to_timestamp())
                    .groupby("month")
                    .size()
                    .reset_index(name="loan_count")
                )
                fig = px.line(
                    trend,
                    x="month",
                    y="loan_count",
                    title="Loan originations over time",
                    labels={"month": "Issue month", "loan_count": "Number of loans"},
                    color_discrete_sequence=[BLUE],
                )
                fig.update_traces(line={"width": 2.5}, mode="lines+markers", marker={"size": 5})
                display_chart(style_chart(fig, 390), "overview_origination_trend")


with tab_risk:
    st.markdown("### Risk segmentation")
    st.markdown(
        '<div class="section-intro">Compare observed default rates across credit grades and debt-to-income bands.</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)

    with c1:
        if not {"grade", "dti_bucket"}.issubset(filtered.columns):
            st.info("Both `grade` and `dti` are needed for the grade-by-DTI comparison.")
        else:
            raw = filtered.dropna(subset=["grade", "dti_bucket", "is_default"])
            if raw.empty:
                st.info("There are no complete grade, DTI and default records in this selection.")
            else:
                matrix = (
                    raw.groupby(["grade", "dti_bucket"], observed=True)["is_default"]
                    .mean()
                    .mul(100)
                    .reset_index(name="default_rate")
                )
                pivot = matrix.pivot(index="grade", columns="dti_bucket", values="default_rate")
                pivot = pivot.reindex(index=[g for g in GRADE_ORDER if g in pivot.index])
                pivot = pivot.reindex(columns=["10 or less", "10–20", "20–30", "Above 30"])
                fig = px.imshow(
                    pivot,
                    text_auto=".1f",
                    aspect="auto",
                    title="Default rate by grade and DTI band",
                    labels={"x": "Debt-to-income band", "y": "Credit grade", "color": "Default rate (%)"},
                    color_continuous_scale=["#F2F6F9", "#A9C2D5", NAVY],
                )
                fig.update_layout(coloraxis_colorbar={"ticksuffix": "%"})
                display_chart(style_chart(fig, 355), "risk_grade_dti_heatmap")

    with c2:
        if "grade" not in filtered.columns:
            st.info("The `grade` column is not available in this CSV.")
        else:
            rate_data = filtered.dropna(subset=["grade", "int_rate"])
            if rate_data.empty:
                st.info("No grade and interest-rate records are available in this selection.")
            else:
                rate_by_grade = (
                    rate_data.groupby("grade", observed=True)["int_rate"]
                    .mean()
                    .reset_index(name="average_interest_rate")
                )
                if set(rate_by_grade["grade"].astype(str)).issubset(set(GRADE_ORDER)):
                    rate_by_grade["grade"] = pd.Categorical(
                        rate_by_grade["grade"], categories=GRADE_ORDER, ordered=True
                    )
                    rate_by_grade = rate_by_grade.sort_values("grade")
                fig = px.bar(
                    rate_by_grade,
                    x="grade",
                    y="average_interest_rate",
                    title="Average interest rate by credit grade",
                    labels={"grade": "Credit grade", "average_interest_rate": "Average interest rate (%)"},
                    color_discrete_sequence=[BLUE],
                )
                fig.update_traces(marker_line_width=0)
                fig.update_yaxes(title="Average interest rate (%)", ticksuffix="%")
                set_bar_baseline(fig, "y")
                display_chart(style_chart(fig, 355), "risk_interest_by_grade")

    st.caption(
        "The heatmap shows group averages. Small groups can be less stable, so read the figures together with their loan counts."
    )

with tab_affordability:
    st.markdown("### Affordability indicators")
    st.markdown(
        '<div class="section-intro">Review how observed defaults vary across debt-to-income and annual-income groups.</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2)

    with c1:
        if "dti_bucket" not in filtered.columns:
            st.info("The `dti` column is not available in this CSV.")
        else:
            dti_data = grouped_default_rate(filtered.dropna(subset=["dti_bucket"]), "dti_bucket")
            if chart_or_message(dti_data, "No DTI values are available in the current selection."):
                dti_order = ["10 or less", "10–20", "20–30", "Above 30"]
                dti_data["dti_bucket"] = pd.Categorical(
                    dti_data["dti_bucket"], categories=dti_order, ordered=True
                )
                dti_data = dti_data.sort_values("dti_bucket")
                fig = px.bar(
                    dti_data,
                    x="dti_bucket",
                    y="default_rate",
                    title="Observed default rate by DTI band",
                    labels={"dti_bucket": "Debt-to-income ratio", "default_rate": "Default rate (%)"},
                    hover_data={"loans": True, "default_rate": ":.2f"},
                    color_discrete_sequence=[BLUE],
                )
                fig.update_yaxes(title="Default rate (%)", ticksuffix="%")
                set_bar_baseline(fig, "y")
                display_chart(style_chart(fig, 335), "affordability_dti")

    with c2:
        if "income_bucket" not in filtered.columns:
            st.info("The `annual_inc` column is not available in this CSV.")
        else:
            income_data = grouped_default_rate(
                filtered.dropna(subset=["income_bucket"]), "income_bucket"
            )
            if chart_or_message(income_data, "No annual-income values are available in the current selection."):
                income_order = ["$30k or less", "$30k–$60k", "$60k–$100k", "Above $100k"]
                income_data["income_bucket"] = pd.Categorical(
                    income_data["income_bucket"], categories=income_order, ordered=True
                )
                income_data = income_data.sort_values("income_bucket")
                fig = px.bar(
                    income_data,
                    x="income_bucket",
                    y="default_rate",
                    title="Observed default rate by annual income",
                    labels={"income_bucket": "Annual income", "default_rate": "Default rate (%)"},
                    hover_data={"loans": True, "default_rate": ":.2f"},
                    color_discrete_sequence=[NAVY],
                )
                fig.update_yaxes(title="Default rate (%)", ticksuffix="%")
                set_bar_baseline(fig, "y")
                display_chart(style_chart(fig, 335), "affordability_income")

    if "dti" in filtered.columns:
        high_dti = filtered.loc[filtered["dti"] > 30, "is_default"].dropna()
        high_dti_rate = high_dti.mean() if not high_dti.empty else np.nan
        metric_col, text_col = st.columns([1, 3])
        with metric_col:
            st.metric("Default rate · DTI above 30", percentage(high_dti_rate))
        with text_col:
            st.markdown(
                "<div class='small-note' style='padding-top:0.65rem;'>"
                "This is a descriptive rate for the selected records with DTI above 30. "
                "It should not be interpreted as proof that DTI alone caused the defaults.</div>",
                unsafe_allow_html=True,
            )

with tab_geography:
    st.markdown("### Geography and loan purpose")
    st.markdown(
        '<div style="color:#64748B; font-size:0.86rem; line-height:1.4; '
        'margin:0.10rem 0 1.05rem 0; padding:0;">'
        'Observed default rates by borrower state and loan purpose.'
        '</div>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns(2, gap="large")
    min_group_size = 50

    # Keep titles on one clear line, with deliberate space before each chart.
    chart_heading_style = (
        "font-size:0.94rem; font-weight:700; color:#1F2937; "
        "line-height:1.35; margin:0 0 0.55rem 0; padding-top:0.08rem;"
    )

    with c1:
        st.markdown(
            f'<div style="{chart_heading_style}">Default rate by state · Top 10</div>',
            unsafe_allow_html=True,
        )
        if "addr_state" not in filtered.columns:
            st.info("The `addr_state` column is not available in this CSV.")
        else:
            try:
                state_source = filtered[["addr_state", "is_default"]].copy()
                state_source["addr_state"] = state_source["addr_state"].astype("string").str.strip()
                state_data = grouped_default_rate(state_source, "addr_state")
                state_data = state_data[state_data["loans"] >= min_group_size]
                if state_data.empty:
                    st.info(
                        f"No states have at least {min_group_size} valid loan records in the current selection."
                    )
                else:
                    state_data = state_data.nlargest(10, "default_rate").sort_values("default_rate")
                    fig = px.bar(
                        state_data,
                        x="default_rate",
                        y="addr_state",
                        orientation="h",
                        labels={"addr_state": "State", "default_rate": "Default rate (%)"},
                        hover_data={"loans": True, "default_rate": ":.2f"},
                        color_discrete_sequence=[BLUE],
                    )
                    fig.update_xaxes(
                        title="Default rate (%)",
                        ticksuffix="%",
                        automargin=True,
                        tickfont={"size": 10},
                    )
                    fig.update_yaxes(
                        title="",
                        automargin=True,
                        tickfont={"size": 10},
                        categoryorder="total ascending",
                    )
                    set_bar_baseline(fig, "x")
                    fig = style_chart(fig, 280)
                    fig.update_layout(
                        margin={"l": 42, "r": 14, "t": 10, "b": 42},
                        bargap=0.30,
                    )
                    display_chart(fig, "geography_state_default")
            except Exception as exc:
                st.error(f"The state chart could not be rendered: {exc}")

    with c2:
        st.markdown(
            f'<div style="{chart_heading_style}">Default rate by loan purpose</div>',
            unsafe_allow_html=True,
        )
        if "purpose" not in filtered.columns:
            st.info("The `purpose` column is not available in this CSV.")
        else:
            try:
                purpose_source = filtered[["purpose", "is_default"]].copy()
                purpose_source["purpose"] = purpose_source["purpose"].astype("string").str.strip()
                purpose_data = grouped_default_rate(purpose_source, "purpose")
                purpose_data = purpose_data[purpose_data["loans"] >= min_group_size]
                if purpose_data.empty:
                    st.info(
                        f"No loan purposes have at least {min_group_size} valid loan records in the current selection."
                    )
                else:
                    purpose_data = purpose_data.nlargest(10, "default_rate").sort_values("default_rate")
                    purpose_data["purpose_label"] = (
                        purpose_data["purpose"].astype(str).str.replace("_", " ", regex=False).str.title()
                    )
                    fig = px.bar(
                        purpose_data,
                        x="default_rate",
                        y="purpose_label",
                        orientation="h",
                        labels={"purpose_label": "Loan purpose", "default_rate": "Default rate (%)"},
                        hover_data={"purpose": True, "loans": True, "default_rate": ":.2f"},
                        color_discrete_sequence=[NAVY],
                    )
                    fig.update_xaxes(
                        title="Default rate (%)",
                        ticksuffix="%",
                        automargin=True,
                        tickfont={"size": 10},
                    )
                    fig.update_yaxes(
                        title="",
                        automargin=True,
                        tickfont={"size": 10},
                        categoryorder="total ascending",
                    )
                    set_bar_baseline(fig, "x")
                    fig = style_chart(fig, 280)
                    fig.update_layout(
                        margin={"l": 138, "r": 14, "t": 10, "b": 42},
                        bargap=0.30,
                    )
                    display_chart(fig, "geography_purpose_default")
            except Exception as exc:
                st.error(f"The loan-purpose chart could not be rendered: {exc}")

    st.caption(
        f"Only groups with at least {min_group_size} loans are shown, to reduce the influence of very small samples."
    )
