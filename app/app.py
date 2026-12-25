import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from pathlib import Path
from datetime import datetime
from html import escape
from simulated_data import generate_demo_data
from backend import backend


st.set_page_config(
    page_title="PhishGuard | Security Console",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Load CSS
css = Path(__file__).parent / "style.css"

st.markdown(
    f"<style>{css.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)


# Session state
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# Colors
BLUE = "#60a5fa"
GREEN = "#34d399"
RED = "#fb7185"
YELLOW = "#fbbf24"
PANEL = "#131c2b"


# Reusable components
def stat_card(label, value, color, note):

    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">
                {escape(str(label))}
            </div>
            <div class="stat-value"
                 style="color:{color}">
                {escape(str(value))}
            </div>
            <div class="stat-note">
                {escape(str(note))}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_header(title, description):

    st.markdown(
        f"""
        <div class="section-heading">
            {escape(title)}
        </div>
        <div class="section-description">
            {escape(description)}
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=320):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        height=height,
        font=dict(
            family="Segoe UI, Arial",
            color="#94a3b8",
            size=12
        ),
        margin=dict(l=30, r=20, t=25, b=35),
        legend=dict(
            orientation="h",
            y=-0.18,
            title_text=""
        )
    )

    fig.update_xaxes(
        gridcolor="#263449"
    )

    fig.update_yaxes(
        gridcolor="#263449"
    )

    return fig


# Brand header
st.markdown(
    """
    <div class="brand">

        <div class="brand-icon">
            <svg width="28" height="28"
                 viewBox="0 0 24 24"
                 fill="none"
                 stroke="#60a5fa"
                 stroke-width="1.7">

                <path d="M12 2L21 6V12
                         C21 17 16 21 12 22
                         C8 21 3 17 3 12V6Z"/>

                <path d="M8 12L11 15L16 9"/>

            </svg>
        </div>

        <div>
            <div class="brand-name">
                PhishGuard
            </div>
            <div class="brand-subtitle">
                Website Security Console
            </div>
        </div>

        <div class="status-pill">
            ● Simulation Mode
        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# Navigation
scanner, analytics, records, system = st.tabs([
    "URL Scanner",
    "Threat Analytics",
    "Scan Records",
    "System Information"
])


# ==========================
# URL SCANNER
# ==========================

with scanner:

    st.markdown(
        """
        <div class="hero">
            <div class="hero-tag">
                WEBSITE THREAT DETECTION
            </div>

            <div class="hero-title">
                Know before you click.
            </div>

            <div class="hero-description">
                Analyze suspicious website addresses,
                inspect URL characteristics and review
                simulated phishing classifications.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("website_scanner"):

        url = st.text_input(
            "Website address",
            placeholder="https://example.com"
        )

        submitted = st.form_submit_button(
            "Analyze website",
            width="stretch"
        )

        st.caption(
            "Demo analysis only. "
            "The current scanner does not visit the website."
        )

    if submitted:

        st.session_state.last_result = None

        try:

            with st.spinner("Analyzing URL structure..."):

                result = backend.predict(url.strip())

            st.session_state.last_result = result

            st.session_state.history.append({
                "URL": result["url"],
                "Prediction": result["prediction"],
                "Demo Confidence": result["confidence"],
                "Mode": result["mode"],
                "Time": datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                )
            })

        except ValueError as error:

            st.error(str(error))

    result = st.session_state.last_result

    if result is not None:

        section_header(
            "Analysis report",
            "Simulated classification and URL inspection."
        )

        st.text(result["url"])

        phishing = (
            result["prediction"] == "Phishing"
        )

        color = RED if phishing else GREEN

        if phishing:

            st.error(
                "Simulated classification: Phishing"
            )

        else:

            st.success(
                "Simulated classification: Legitimate"
            )

        c1, c2, c3 = st.columns(3)

        with c1:

            stat_card(
                "Classification",
                result["prediction"],
                color,
                "Simulated prediction"
            )

        with c2:

            stat_card(
                "Demo confidence",
                f"{result['confidence']}%",
                BLUE,
                "Not model accuracy"
            )

        with c3:

            stat_card(
                "Demo risk level",
                result["risk_level"],
                color,
                "Simulated assessment"
            )

        demo_risk = (
            result["confidence"]
            if phishing
            else 100 - result["confidence"]
        )

        left, right = st.columns([1, 1])

        with left:

            st.subheader("Risk assessment")

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=demo_risk,
                    number={"suffix": "%"},
                    gauge={
                        "axis": {
                            "range": [0, 100]
                        },
                        "bar": {
                            "color": color
                        },
                        "borderwidth": 0,
                        "steps": [
                            {
                                "range": [0, 40],
                                "color": "#17443b"
                            },
                            {
                                "range": [40, 70],
                                "color": "#66501c"
                            },
                            {
                                "range": [70, 100],
                                "color": "#602d3a"
                            }
                        ]
                    }
                )
            )

            st.plotly_chart(
                style_chart(gauge, 300),
                width="stretch",
                key="scanner_gauge"
            )

            st.caption(
                "Simulated score, not a verified risk probability."
            )

        with right:

            st.subheader("URL characteristics")

            indicators = []

            for name, value in result["indicators"].items():

                if isinstance(value, bool):

                    value = "Yes" if value else "No"

                indicators.append({
                    "Indicator": name,
                    "Value": str(value)
                })

            st.dataframe(
                pd.DataFrame(indicators),
                hide_index=True,
                width="stretch"
            )

        st.warning(
            "These results are simulated and must not "
            "be used to determine actual website safety."
        )

    st.divider()

    section_header(
        "Security overview",
        "Current session activity."
    )

    history = st.session_state.history

    total = len(history)

    phishing_count = sum(
        item["Prediction"] == "Phishing"
        for item in history
    )

    legitimate_count = total - phishing_count

    c1, c2, c3 = st.columns(3)

    with c1:

        stat_card(
            "Total scans",
            total,
            BLUE,
            "Current session"
        )

    with c2:

        stat_card(
            "Legitimate",
            legitimate_count,
            GREEN,
            "Simulated classifications"
        )

    with c3:

        stat_card(
            "Phishing",
            phishing_count,
            RED,
            "Simulated classifications"
        )

    left, right = st.columns([3, 2])

    with left:

        st.subheader("Recent scan activity")

        if history:

            recent = pd.DataFrame(history)

            st.dataframe(
                recent.tail(5).iloc[::-1],
                hide_index=True,
                width="stretch"
            )

        else:

            st.info(
                "No scans yet. Analyze a URL to begin."
            )

    with right:

        st.subheader("System readiness")

        st.markdown(
            """
            <div class="system-panel">

                <div class="system-row">
                    <span>URL validation</span>
                    <span class="available">Available</span>
                </div>

                <div class="system-row">
                    <span>URL indicators</span>
                    <span class="available">Available</span>
                </div>

                <div class="system-row">
                    <span>Prediction engine</span>
                    <span class="pending">Simulation</span>
                </div>

                <div class="system-row">
                    <span>ML integration</span>
                    <span class="pending">Pending</span>
                </div>

            </div>
            """,
            unsafe_allow_html=True
        )


# ==========================
# THREAT ANALYTICS
# ==========================

with analytics:

    section_header(
        "Threat intelligence",
        "Explore simulated website classification trends."
    )

    st.info(
        "All historical analytics use demonstration data."
    )

    data = generate_demo_data()

    period = st.selectbox(
        "Analysis period",
        ["Last 7 Days", "Last 5 Days", "Last 3 Days"]
    )

    days = {
        "Last 7 Days": 7,
        "Last 5 Days": 5,
        "Last 3 Days": 3
    }

    data = data.tail(days[period]).copy()

    data["Total"] = (
        data["Legitimate"] + data["Phishing"]
    )

    data["Threat Rate"] = (
        data["Phishing"] / data["Total"] * 100
    ).round(2)

    legitimate = int(data["Legitimate"].sum())

    phishing = int(data["Phishing"].sum())

    total = legitimate + phishing

    rate = phishing / total * 100 if total else 0

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        stat_card(
            "Total analyzed",
            total,
            BLUE,
            "Demonstration data"
        )

    with c2:

        stat_card(
            "Legitimate",
            legitimate,
            GREEN,
            "Simulated results"
        )

    with c3:

        stat_card(
            "Phishing",
            phishing,
            RED,
            "Simulated results"
        )

    with c4:

        stat_card(
            "Threat rate",
            f"{rate:.1f}%",
            YELLOW,
            "Simulated phishing ratio"
        )

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Classification activity")

        fig = px.bar(
            data,
            x="Date",
            y=["Legitimate", "Phishing"],
            barmode="group",
            color_discrete_sequence=[GREEN, RED]
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Website scans"
        )

        st.plotly_chart(
            style_chart(fig, 350),
            width="stretch",
            key="activity_chart"
        )

    with right:

        st.subheader("Threat distribution")

        fig = px.pie(
            names=["Legitimate", "Phishing"],
            values=[legitimate, phishing],
            hole=0.75,
            color_discrete_sequence=[GREEN, RED]
        )

        fig.update_traces(
            textinfo="percent"
        )

        fig.add_annotation(
            text=f"<b>{total}</b><br>Scans",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(
                size=18,
                color="#e5edf7"
            )
        )

        st.plotly_chart(
            style_chart(fig, 350),
            width="stretch",
            key="distribution_chart"
        )

    st.subheader("Daily threat rate")

    fig = px.area(
        data,
        x="Date",
        y="Threat Rate",
        markers=True,
        color_discrete_sequence=[RED]
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title="Threat rate (%)"
    )

    st.plotly_chart(
        style_chart(fig, 300),
        width="stretch",
        key="rate_chart"
    )


# ==========================
# SCAN RECORDS
# ==========================

with records:

    section_header(
        "Scan records",
        "Search, filter and export session activity."
    )

    st.caption(
        "Records contain simulated predictions "
        "and are stored for the current session only."
    )

    if st.session_state.history:

        df = pd.DataFrame(
            st.session_state.history
        )

        total = len(df)

        phishing_count = int(
            (df["Prediction"] == "Phishing").sum()
        )

        legitimate_count = total - phishing_count

        c1, c2, c3 = st.columns(3)

        with c1:

            stat_card(
                "Total records",
                total,
                BLUE,
                "Current session"
            )

        with c2:

            stat_card(
                "Legitimate",
                legitimate_count,
                GREEN,
                "Simulated results"
            )

        with c3:

            stat_card(
                "Phishing",
                phishing_count,
                RED,
                "Simulated results"
            )

        st.divider()

        left, right = st.columns(2)

        with left:

            search = st.text_input(
                "Search website",
                placeholder="Search domain or URL"
            )

        with right:

            classification = st.selectbox(
                "Classification",
                ["All", "Phishing", "Legitimate"]
            )

        filtered = df.copy()

        if search:

            filtered = filtered[
                filtered["URL"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        if classification != "All":

            filtered = filtered[
                filtered["Prediction"] == classification
            ]

        filtered = filtered.sort_values(
            "Time",
            ascending=False
        )

        st.caption(
            f"Showing {len(filtered)} of {total} records"
        )

        st.dataframe(
            filtered,
            hide_index=True,
            width="stretch",
            column_config={
                "Demo Confidence":
                    st.column_config.ProgressColumn(
                        "Demo Confidence",
                        min_value=0,
                        max_value=100,
                        format="%d%%"
                    )
            }
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.download_button(
                "Export CSV report",
                filtered.to_csv(index=False),
                "phishguard_report.csv",
                "text/csv",
                disabled=filtered.empty
            )

        with right:

            confirm = st.checkbox(
                "Confirm deletion of all records"
            )

            if st.button(
                "Clear scan history",
                disabled=not confirm
            ):

                st.session_state.history = []

                st.session_state.last_result = None

                st.rerun()

    else:

        st.info(
            "No scan records available. "
            "Use the URL Scanner to begin."
        )


# ==========================
# SYSTEM INFORMATION
# ==========================

with system:

    section_header(
        "System information",
        "Application architecture and development status."
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        stat_card(
            "Application",
            "v1.0",
            BLUE,
            "Development build"
        )

    with c2:

        stat_card(
            "Project phase",
            "09",
            GREEN,
            "Streamlit application"
        )

    with c3:

        stat_card(
            "Backend",
            backend.mode,
            YELLOW,
            "Current prediction mode"
        )

    st.divider()

    st.subheader("Application architecture")

    st.code(
        """
Streamlit User Interface
          |
          v
Prediction Backend
          |
          v
URL Validation & Feature Indicators
          |
          v
Simulated Prediction Engine
          |
          v
Classification & Risk Visualization
        """,
        language="text"
    )

    st.subheader("Module status")

    modules = pd.DataFrame({
        "Module": [
            "Streamlit GUI",
            "URL validation",
            "URL indicators",
            "Threat analytics",
            "Scan history",
            "Backend interface",
            "Trained ML model integration"
        ],
        "Status": [
            "Implemented",
            "Implemented",
            "Implemented",
            "Simulation",
            "Session-based",
            "Implemented",
            "Pending"
        ]
    })

    st.dataframe(
        modules,
        hide_index=True,
        width="stretch"
    )

    st.subheader("About the project")

    st.write(
        "PhishGuard is a graphical interface for the "
        "Phishing Website Detector project. "
        "It provides URL inspection, classification "
        "visualization and security analytics through "
        "a modular backend architecture."
    )

    st.warning(
        "The current application uses simulated "
        "predictions. The trained machine learning "
        "model must be integrated and validated "
        "before real-world use."
    )


# Footer
st.markdown(
    """
    <div class="footer">
        PhishGuard Security Console
        &nbsp; | &nbsp;
        Phase 09
        &nbsp; | &nbsp;
        Academic Development Project
    </div>
    """,
    unsafe_allow_html=True
)