import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.categories import categorize_transaction

from src.analyser import (
    validate_columns,
    clean_transactions,
    get_total_spending,
    get_average_transaction,
    get_highest_transaction,
    get_transaction_count,
    get_category_spending,
    get_monthly_spending,
    generate_insights
)

from src.anamoly_detector import detect_anomalies


# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="FinSight | Night Ledger",
    page_icon="📒",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================================
# DESIGN TOKENS
# ==========================================================
# Palette   — Ink #0B1220 · Panel #121A2B · Panel-alt #17213A
#              Paper #F1E9D2 · Gold #C9A227 · Gold-soft #E8C766
#              Mint #3EC9A7 · Red-ink #E2544B · Muted #8B93A7
# Type      — Display: Fraunces · Body/UI: Inter · Data: IBM Plex Mono
# Signature — perforated "receipt stub" KPI cards + rotated ink-stamp badge

INK = "#0B1220"
PANEL = "#121A2B"
PAPER = "#F1E9D2"
GOLD = "#C9A227"
GOLD_SOFT = "#E8C766"
MINT = "#3EC9A7"
RED_INK = "#E2544B"


# ==========================================================
# CUSTOM CSS
# ==========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700;9..144,900&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600;700&display=swap');

:root {
    --ink: #0B1220;
    --panel: #121A2B;
    --panel-alt: #17213A;
    --paper: #F1E9D2;
    --gold: #C9A227;
    --gold-soft: #E8C766;
    --mint: #3EC9A7;
    --red-ink: #E2544B;
    --muted: #8B93A7;
    --hair: rgba(201, 162, 39, 0.16);
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
}

/* ---------- Global ---------- */

.stApp {
    background:
        radial-gradient(1200px 600px at 15% -10%, rgba(201,162,39,0.07), transparent 60%),
        radial-gradient(900px 500px at 100% 0%, rgba(62,201,167,0.05), transparent 55%),
        var(--ink);
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1360px;
}

::selection { background: rgba(201,162,39,0.35); }

/* Focus visibility for accessibility */
button:focus-visible, input:focus-visible, textarea:focus-visible, [role="radio"]:focus-visible {
    outline: 2px solid var(--gold) !important;
    outline-offset: 2px !important;
}

@media (prefers-reduced-motion: reduce) {
    * { animation: none !important; transition: none !important; }
}

/* ---------- Sidebar ---------- */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #080D18 0%, #0A1120 100%);
    border-right: 1px solid var(--hair);
}

section[data-testid="stSidebar"] * {
    color: var(--paper);
}

section[data-testid="stSidebar"] hr {
    border-color: var(--hair);
    margin: 1.1rem 0;
}

.ledger-mark {
    font-family: 'Fraunces', serif;
    font-weight: 700;
    font-size: 24px;
    letter-spacing: -0.01em;
    color: var(--paper);
    display: flex;
    align-items: baseline;
    gap: 8px;
}

.ledger-mark .swatch {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 2px;
    background: var(--gold);
    transform: rotate(45deg);
}

.ledger-tagline {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
    margin-top: 4px;
}

/* Sidebar nav rendered as index tabs */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 2px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: 8px 0 0 8px;
    padding: 9px 12px !important;
    margin-bottom: 2px;
    transition: background 0.15s ease, border-color 0.15s ease;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 0.04em;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(201,162,39,0.08);
}

section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: rgba(201,162,39,0.14);
    border-left: 2px solid var(--gold);
    color: var(--gold-soft) !important;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    text-transform: uppercase;
}

.sidebar-stamp {
    background: var(--panel-alt);
    border: 1px dashed var(--hair);
    border-radius: 10px;
    padding: 14px 15px;
    font-size: 12px;
    color: #C4CADA;
    line-height: 1.55;
}

.sidebar-stamp b {
    color: var(--mint);
    font-family: 'IBM Plex Mono', monospace;
    letter-spacing: 0.03em;
    font-size: 11px;
    text-transform: uppercase;
}

/* ---------- Header ---------- */

.brand-row {
    display: flex;
    align-items: baseline;
    gap: 14px;
    flex-wrap: wrap;
}

.brand-title {
    font-family: 'Fraunces', serif;
    font-size: 34px;
    font-weight: 700;
    color: var(--paper);
    margin-bottom: 0;
    letter-spacing: -0.015em;
}

.brand-subtitle {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    letter-spacing: 0.05em;
    color: var(--muted);
    text-transform: uppercase;
}

.gold-rule {
    height: 1px;
    background: linear-gradient(90deg, var(--gold) 0%, rgba(201,162,39,0.05) 55%, transparent 100%);
    margin: 14px 0 26px 0;
}

.page-heading {
    font-family: 'Fraunces', serif;
    font-size: 26px;
    font-weight: 600;
    color: var(--paper);
    margin-bottom: 2px;
}

.page-description {
    font-size: 13.5px;
    color: var(--muted);
    margin-bottom: 22px;
}

/* ---------- Section eyebrow ---------- */

.section-title {
    display: flex;
    align-items: center;
    gap: 10px;
    color: var(--gold-soft);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-top: 30px;
    margin-bottom: 14px;
}

.section-title::after {
    content: "";
    flex: 1;
    height: 1px;
    background: var(--hair);
}

/* ---------- KPI "receipt stub" cards ---------- */

.stub-card {
    position: relative;
    background: var(--panel);
    border: 1px solid var(--hair);
    border-radius: 4px;
    padding: 22px 20px 18px 20px;
    min-height: 128px;
    box-shadow: 0 10px 24px rgba(0,0,0,0.28);
    transition: transform 0.18s ease, border-color 0.18s ease;
}

.stub-card:hover {
    transform: translateY(-2px);
    border-color: rgba(201,162,39,0.4);
}

.stub-card::before {
    content: "";
    position: absolute;
    top: -1px;
    left: 0;
    right: 0;
    height: 8px;
    background-image: radial-gradient(circle, var(--ink) 3px, transparent 3.6px);
    background-size: 14px 8px;
    background-repeat: repeat-x;
    background-position: center top;
}

.stub-label {
    color: var(--muted);
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

.stub-value {
    font-family: 'IBM Plex Mono', monospace;
    font-variant-numeric: tabular-nums;
    color: var(--paper);
    font-size: 27px;
    font-weight: 600;
    letter-spacing: -0.01em;
    margin-top: 10px;
}

.stub-description {
    color: #6B7488;
    font-size: 11.5px;
    margin-top: 6px;
}

/* ---------- Ink stamp (import status) ---------- */

.stamp-wrap {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-bottom: 6px;
}

.stamp {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    border: 2px solid var(--mint);
    color: var(--mint);
    border-radius: 6px;
    padding: 6px 14px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    transform: rotate(-2deg);
    white-space: nowrap;
}

.stamp-detail {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    color: var(--muted);
}

.stamp-detail b { color: var(--paper); }

/* ---------- Insight / margin notes ---------- */

.insight-card {
    background: var(--panel);
    border: 1px solid var(--hair);
    border-left: 3px solid var(--gold);
    border-radius: 6px;
    padding: 14px 18px;
    margin-bottom: 9px;
    color: #D7DBE8;
    font-size: 14px;
    line-height: 1.55;
}

.warning-card {
    border-left-color: var(--red-ink);
}

/* ---------- Upload zone ---------- */

.upload-header {
    text-align: center;
    padding: 34px 0 8px 0;
}

.upload-icon {
    font-size: 38px;
    filter: grayscale(0.1);
}

.upload-title {
    font-family: 'Fraunces', serif;
    font-size: 26px;
    font-weight: 600;
    color: var(--paper);
    margin-top: 8px;
}

.upload-description {
    color: var(--muted);
    font-size: 14px;
    margin-top: 4px;
}

section[data-testid="stFileUploaderDropzone"] {
    background: var(--panel) !important;
    border: 1.5px dashed rgba(201,162,39,0.4) !important;
    border-radius: 10px !important;
}

section[data-testid="stFileUploaderDropzone"] * {
    color: var(--paper) !important;
}

/* ---------- Inputs / buttons ---------- */

.stTextInput input, .stSelectbox div[data-baseweb="select"] > div {
    background: var(--panel) !important;
    border: 1px solid var(--hair) !important;
    color: var(--paper) !important;
    border-radius: 8px !important;
}

.stButton > button {
    background: transparent;
    border: 1px solid var(--gold);
    color: var(--gold-soft);
    border-radius: 7px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12.5px;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 0.5rem 1rem;
    transition: background 0.15s ease, color 0.15s ease;
}

.stButton > button:hover {
    background: var(--gold);
    color: var(--ink);
    border-color: var(--gold);
}

/* ---------- Dataframes ---------- */

[data-testid="stDataFrame"] {
    border: 1px solid var(--hair);
    border-radius: 8px;
    overflow: hidden;
}

/* ---------- Footer ---------- */

.footer {
    text-align: center;
    color: #4C5468;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    padding-top: 40px;
}

/* ---------- Hide Streamlit decoration ---------- */

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

</style>
""", unsafe_allow_html=True)


# ==========================================================
# CHART THEME
# ==========================================================

def style_chart(fig, height=380):
    fig.update_layout(
        height=height,
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        font=dict(family="Inter, sans-serif", color="#C4CADA", size=12),
        title_font=dict(family="Fraunces, serif", color=PAPER, size=15),
        margin=dict(l=20, r=20, t=52, b=20),
        showlegend=False,
        xaxis=dict(gridcolor="rgba(201,162,39,0.08)", zerolinecolor="rgba(201,162,39,0.12)"),
        yaxis=dict(gridcolor="rgba(201,162,39,0.08)", zerolinecolor="rgba(201,162,39,0.12)"),
    )
    return fig


# ==========================================================
# SIDEBAR
# ==========================================================

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 6px 0 22px 0;">
            <div class="ledger-mark"><span class="swatch"></span>FinSight</div>
            <div class="ledger-tagline">Night Ledger Edition</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Analytics",
            "Transactions",
            "Insights"
        ],
        label_visibility="collapsed"
    )

    st.markdown("<hr/>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="sidebar-stamp">
            <b>🔒 Held on this page</b><br><br>
            Nothing leaves this session — every figure is
            computed locally, in your browser tab.
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================================
# HEADER
# ==========================================================

st.markdown(
    """
    <div class="brand-row">
        <div class="brand-title">FinSight</div>
        <div class="brand-subtitle">Ledger-grade spending intelligence</div>
    </div>
    <div class="gold-rule"></div>
    """,
    unsafe_allow_html=True
)


# ==========================================================
# UPLOAD SECTION
# ==========================================================

if "data" not in st.session_state:

    st.markdown(
        """
        <div class="upload-header">
            <div class="upload-icon">📒</div>
            <div class="upload-title">Open a new ledger</div>
            <div class="upload-description">
                Import a transaction statement to see exactly
                where your money went.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    _, mid, _ = st.columns([1, 2, 1])

    with mid:

        uploaded_file = st.file_uploader(
            "Drop your CSV here or browse files",
            type=["csv"],
            label_visibility="visible"
        )

        st.caption(
            "Supported format: CSV · Required columns: Date, Description, Amount"
        )

        if uploaded_file is not None:

            try:

                df = pd.read_csv(uploaded_file)

                is_valid, missing_columns = validate_columns(df)

                if not is_valid:

                    st.error(
                        "This file is missing required columns: "
                        + ", ".join(missing_columns)
                    )

                else:

                    df = clean_transactions(df)

                    if df.empty:

                        st.warning(
                            "No valid transactions were found in this file."
                        )

                    else:

                        df["Category"] = df["Description"].apply(
                            categorize_transaction
                        )

                        df = detect_anomalies(df)

                        st.session_state["data"] = df

                        st.session_state["filename"] = uploaded_file.name

                        st.rerun()

            except Exception as e:

                st.error(
                    f"Unable to process this file: {e}"
                )

else:

    df = st.session_state["data"]

    filename = st.session_state["filename"]


    # ======================================================
    # ANALYTICS
    # ======================================================

    total_spending = get_total_spending(df)

    average_transaction = get_average_transaction(df)

    highest_transaction = get_highest_transaction(df)

    transaction_count = get_transaction_count(df)

    category_spending = get_category_spending(df)

    monthly_spending = get_monthly_spending(df)

    insights = generate_insights(df)


    # ======================================================
    # TOP ACTIONS
    # ======================================================

    action_col1, action_col2 = st.columns([5, 1])

    with action_col1:

        st.markdown(
            '<div class="page-heading">Good to see you</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="page-description">'
            'Here is your financial overview, entered in the ledger.'
            '</div>',
            unsafe_allow_html=True
        )

    with action_col2:

        if st.button("↻ New Statement", use_container_width=True):

            st.session_state.clear()

            st.rerun()

    st.markdown(
        f"""
        <div class="stamp-wrap">
            <span class="stamp">✓ Imported</span>
            <span class="stamp-detail"><b>{filename}</b> · {transaction_count} transactions entered</span>
        </div>
        """,
        unsafe_allow_html=True
    )


    # ======================================================
    # KPI CARDS
    # ======================================================

    st.markdown(
        '<div class="section-title">Financial Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.markdown(
            f"""
            <div class="stub-card">
                <div class="stub-label">Total Spending</div>
                <div class="stub-value">₹{total_spending:,.0f}</div>
                <div class="stub-description">Across all transactions</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            f"""
            <div class="stub-card">
                <div class="stub-label">Average Transaction</div>
                <div class="stub-value">₹{average_transaction:,.0f}</div>
                <div class="stub-description">Typical transaction size</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            f"""
            <div class="stub-card">
                <div class="stub-label">Largest Expense</div>
                <div class="stub-value">₹{highest_transaction:,.0f}</div>
                <div class="stub-description">Highest single transaction</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col4:

        st.markdown(
            f"""
            <div class="stub-card">
                <div class="stub-label">Transactions</div>
                <div class="stub-value">{transaction_count}</div>
                <div class="stub-description">Transactions analyzed</div>
            </div>
            """,
            unsafe_allow_html=True
        )


    # ======================================================
    # CHARTS
    # ======================================================

    st.markdown(
        '<div class="section-title">Where Is Your Money Going</div>',
        unsafe_allow_html=True
    )

    chart_col1, chart_col2 = st.columns([1.15, 0.85])

    # Category bar
    with chart_col1:

        category_chart = category_spending.reset_index()
        category_chart.columns = ["Category", "Amount"]

        fig_category = px.bar(
            category_chart,
            x="Amount",
            y="Category",
            orientation="h",
            text="Amount",
            title="Spending by Category"
        )

        fig_category.update_traces(
            marker_color=MINT,
            marker_line_width=0,
            texttemplate="₹%{text:,.0f}",
            textposition="outside",
            textfont=dict(family="IBM Plex Mono, monospace", color="#C4CADA", size=11)
        )

        style_chart(fig_category)

        st.plotly_chart(fig_category, use_container_width=True)

    # Monthly trend
    with chart_col2:

        monthly_chart = monthly_spending.reset_index()
        monthly_chart.columns = ["Month", "Amount"]

        fig_monthly = px.line(
            monthly_chart,
            x="Month",
            y="Amount",
            markers=True,
            title="Spending Trend"
        )

        fig_monthly.update_traces(
            line_color=GOLD,
            marker=dict(color=GOLD_SOFT, size=7, line=dict(width=1, color=INK))
        )

        style_chart(fig_monthly)

        st.plotly_chart(fig_monthly, use_container_width=True)


    # ======================================================
    # PAGE: OVERVIEW
    # ======================================================

    if page == "Overview":

        st.markdown(
            '<div class="section-title">What Should You Know</div>',
            unsafe_allow_html=True
        )

        for insight in insights[:3]:

            insight_class = "insight-card"

            if "⚠️" in insight:
                insight_class = "insight-card warning-card"

            st.markdown(
                f'<div class="{insight_class}">{insight}</div>',
                unsafe_allow_html=True
            )


    # ======================================================
    # PAGE: ANALYTICS
    # ======================================================

    elif page == "Analytics":

        st.markdown(
            '<div class="section-title">Detailed Analytics</div>',
            unsafe_allow_html=True
        )

        st.dataframe(
            category_spending.rename("Amount").to_frame(),
            use_container_width=True
        )

        st.markdown(
            '<div class="section-title">Monthly Spending</div>',
            unsafe_allow_html=True
        )

        st.dataframe(
            monthly_spending.rename("Amount").to_frame(),
            use_container_width=True
        )


    # ======================================================
    # PAGE: TRANSACTIONS
    # ======================================================

    elif page == "Transactions":

        st.markdown(
            '<div class="section-title">Transactions</div>',
            unsafe_allow_html=True
        )

        search_col, filter_col = st.columns([2, 1])

        with search_col:
            search = st.text_input(
                "Search transactions",
                placeholder="Search by merchant or description..."
            )

        with filter_col:
            categories = ["All"] + sorted(df["Category"].unique().tolist())
            selected_category = st.selectbox("Filter by category", categories)

        filtered_df = df.copy()

        if search:
            filtered_df = filtered_df[
                filtered_df["Description"].str.contains(search, case=False, na=False)
            ]

        if selected_category != "All":
            filtered_df = filtered_df[filtered_df["Category"] == selected_category]

        display_df = filtered_df.copy()
        display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

        st.dataframe(display_df, use_container_width=True, hide_index=True)


    # ======================================================
    # PAGE: INSIGHTS
    # ======================================================

    elif page == "Insights":

        st.markdown(
            '<div class="page-heading">Financial Intelligence</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="page-description">'
            'Automated observations, entered as notes in the margin.'
            '</div>',
            unsafe_allow_html=True
        )

        for insight in insights:

            insight_class = "insight-card"

            if "⚠️" in insight:
                insight_class = "insight-card warning-card"

            st.markdown(
                f'<div class="{insight_class}">{insight}</div>',
                unsafe_allow_html=True
            )

        # Anomalies

        st.markdown(
            '<div class="section-title">Transactions to Review</div>',
            unsafe_allow_html=True
        )

        anomalies = df[df["Is_Anomaly"]]

        if anomalies.empty:

            st.success("No potentially unusual transactions detected.")

        else:

            anomaly_display = anomalies[
                ["Date", "Description", "Amount", "Category"]
            ].copy()

            anomaly_display["Date"] = anomaly_display["Date"].dt.strftime("%Y-%m-%d")

            st.dataframe(anomaly_display, use_container_width=True, hide_index=True)


    # ======================================================
    # FOOTER
    # ======================================================

    st.markdown(
        '<div class="footer">FinSight · Ledger-Grade Personal Finance Intelligence</div>',
        unsafe_allow_html=True
    )