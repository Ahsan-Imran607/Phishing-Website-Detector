import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from pathlib import Path
from datetime import datetime
from simulated_data import generate_demo_data
from backend import backend


st.set_page_config(
    page_title="PhishGuard",
    page_icon="🛡️",
    layout="wide"
)


# Load custom CSS
css_path = Path(__file__).parent / "style.css"

st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)


# Session state
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# Application colors
BLUE = "#60a5fa"
GREEN = "#34d399"
RED = "#fb7185"
YELLOW = "#fbbf24"
PANEL = "#111c2d"


# Reusable metric card
def metric_card(key, label, value, note):

    with st.container(key=key):

        st.metric(label, value)

        st.caption(note)


# Reusable chart styling
def style_chart(fig, height=340):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=PANEL,
        plot_bgcolor=PANEL,
        height=height,
        font=dict(
            family="Arial",
            color="#94a3b8",
            size=12
        ),
        margin=dict(
            l=35,
            r=25,
            t=30,
            b=35
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            title_text=""
        ),
        hoverlabel=dict(
            bgcolor="#1e293b",
            font_color="white"
        )
    )

    fig.update_xaxes(
        gridcolor="#263449",
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#263449",
        zeroline=False
    )

    return fig


# Sidebar
with st.sidebar:

    st.title("🛡️ PhishGuard")

    st.caption("WEBSITE SECURITY CONSOLE")

    st.divider()

    st.caption("WORKSPACE")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "URL Scanner",
            "Scan History",
            "About"
        ],
        format_func=lambda name: {
            "Dashboard": "▦  Dashboard",
            "URL Scanner": "⌕  URL Scanner",
            "Scan History": "☷  Scan History",
            "About": "ⓘ  System Information"
        }[name],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("SYSTEM STATUS")

    st.markdown("🟢 Interface operational")

    st.markdown("🟡 Simulation mode")

    st.caption("ML model integration pending")

    st.divider()

    st.caption("PhishGuard v1.0")

    st.caption("Phase 09 · Development Build")


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":

    st.title("Security Dashboard")

    st.caption(
        "Monitor website classifications and threat activity."
    )

    st.info(
        "Simulation environment — all historical "
        "dashboard statistics are demonstration data."
    )

    data = generate_demo_data()

    left, right = st.columns([3, 1])

    with left:

        st.subheader("Overview")

    with right:

        period = st.selectbox(
            "Analysis Period",
            [
                "Last 7 Days",
                "Last 5 Days",
                "Last 3 Days"
            ],
            label_visibility="collapsed"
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

    threat_rate = (
        phishing / total * 100
        if total else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        metric_card(
            "dashboard_total",
            "Total Scans",
            total,
            "Selected analysis period"
        )

    with c2:

        metric_card(
            "dashboard_safe",
            "Legitimate",
            legitimate,
            "Simulated classifications"
        )

    with c3:

        metric_card(
            "dashboard_threat",
            "Phishing",
            phishing,
            "Simulated classifications"
        )

    with c4:

        metric_card(
            "dashboard_rate",
            "Threat Rate",
            f"{threat_rate:.1f}%",
            "Percentage of phishing results"
        )

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Classification Activity")

        st.caption(
            "Daily legitimate and phishing results"
        )

        fig = px.line(
            data,
            x="Date",
            y=["Legitimate", "Phishing"],
            markers=True,
            color_discrete_sequence=[
                GREEN,
                RED
            ]
        )

        fig.update_traces(
            line=dict(width=3),
            marker=dict(size=7)
        )

        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Website Scans"
        )

        st.plotly_chart(
            style_chart(fig, 350),
            width="stretch"
        )

    with right:

        st.subheader("Threat Distribution")

        st.caption(
            "Classification breakdown"
        )

        fig = px.pie(
            names=["Legitimate", "Phishing"],
            values=[legitimate, phishing],
            hole=0.73,
            color_discrete_sequence=[
                GREEN,
                RED
            ]
        )

        fig.update_traces(
            textinfo="percent",
            marker=dict(
                line=dict(
                    color=PANEL,
                    width=3
                )
            )
        )

        fig.add_annotation(
            text=f"<b>{total}</b><br>Total Scans",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(
                size=17,
                color="#e2e8f0"
            )
        )

        st.plotly_chart(
            style_chart(fig, 350),
            width="stretch"
        )

    st.divider()

    st.subheader("Daily Threat Rate")

    st.caption(
        "Percentage of simulated phishing results per day"
    )

    threat_chart = px.bar(
        data,
        x="Date",
        y="Threat Rate",
        text_auto=".1f",
        color_discrete_sequence=[RED]
    )

    threat_chart.update_traces(
        marker_line_width=0,
        textposition="outside"
    )

    threat_chart.update_layout(
        xaxis_title=None,
        yaxis_title="Threat Rate (%)",
        showlegend=False
    )

    threat_chart.update_yaxes(
        range=[0, 100]
    )

    st.plotly_chart(
        style_chart(threat_chart, 320),
        width="stretch"
    )

    with st.expander("View Analytics Data"):

        st.dataframe(
            data,
            hide_index=True,
            width="stretch"
        )


# ==========================================
# URL SCANNER
# ==========================================

elif page == "URL Scanner":

    st.title("Website URL Scanner")

    st.caption(
        "Inspect website addresses and URL characteristics."
    )

    st.warning(
        "Simulated predictions only. Results must not "
        "be used to determine actual website safety."
    )

    with st.container(border=True):

        st.subheader("New Website Analysis")

        with st.form(
            "url_scanner_form",
            border=False
        ):

            url = st.text_input(
                "Website Address",
                placeholder="https://example.com"
            )

            submitted = st.form_submit_button(
                "Analyze Website",
                width="stretch",
                type="primary"
            )

        st.caption(
            "The scanner inspects URL structure "
            "without visiting the website."
        )

        if submitted:

            st.session_state.last_result = None

            if not url.strip():

                st.warning(
                    "Please enter a website URL."
                )

            else:

                try:

                    with st.spinner(
                        "Analyzing URL characteristics..."
                    ):

                        result = backend.predict(
                            url.strip()
                        )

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

        st.divider()

        st.subheader("Analysis Report")

        st.text(result["url"])

        phishing = (
            result["prediction"] == "Phishing"
        )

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

            metric_card(
                "scanner_threat" if phishing else "scanner_safe",
                "Classification",
                result["prediction"],
                "Simulated prediction"
            )

        with c2:

            metric_card(
                "scanner_confidence",
                "Demo Confidence",
                f"{result['confidence']}%",
                "Not model accuracy"
            )

        with c3:

            metric_card(
                "scanner_risk",
                "Demo Risk Level",
                result["risk_level"],
                "Simulated assessment"
            )

        demo_risk = (
            result["confidence"]
            if phishing
            else 100 - result["confidence"]
        )

        left, right = st.columns(2)

        with left:

            st.subheader("Risk Assessment")

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=demo_risk,
                    number={
                        "suffix": "%",
                        "font": {
                            "color": "#e2e8f0"
                        }
                    },
                    gauge={
                        "axis": {
                            "range": [0, 100]
                        },
                        "bar": {
                            "color": RED if phishing else GREEN
                        },
                        "borderwidth": 0,
                        "steps": [
                            {
                                "range": [0, 40],
                                "color": "#164e3b"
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
                width="stretch"
            )

            st.caption(
                "Simulated score, not a verified "
                "security risk probability."
            )

        with right:

            st.subheader("URL Security Indicators")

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

            st.caption(
                "Indicators describe URL structure only."
            )

    st.divider()

    st.subheader("Session Activity")

    history = st.session_state.history

    total = len(history)

    phishing_count = sum(
        item["Prediction"] == "Phishing"
        for item in history
    )

    legitimate_count = total - phishing_count

    c1, c2, c3 = st.columns(3)

    with c1:

        metric_card(
            "session_total",
            "Total Scans",
            total,
            "Current session"
        )

    with c2:

        metric_card(
            "session_safe",
            "Legitimate",
            legitimate_count,
            "Simulated results"
        )

    with c3:

        metric_card(
            "session_threat",
            "Phishing",
            phishing_count,
            "Simulated results"
        )


# ==========================================
# SCAN HISTORY
# ==========================================

elif page == "Scan History":

    st.title("Scan History")

    st.caption(
        "Search, review and export previous scan records."
    )

    st.info(
        "All records contain simulated predictions "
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

        legitimate_count = int(
            (df["Prediction"] == "Legitimate").sum()
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            metric_card(
                "history_total",
                "Total Records",
                total,
                "Current session"
            )

        with c2:

            metric_card(
                "history_safe",
                "Legitimate",
                legitimate_count,
                "Simulated results"
            )

        with c3:

            metric_card(
                "history_threat",
                "Phishing",
                phishing_count,
                "Simulated results"
            )

        st.divider()

        st.subheader("Search and Filter")

        left, right = st.columns(2)

        with left:

            search = st.text_input(
                "Search Website",
                placeholder="Enter domain or URL"
            )

        with right:

            prediction_filter = st.selectbox(
                "Classification",
                [
                    "All",
                    "Phishing",
                    "Legitimate"
                ]
            )

        filtered_df = df.copy()

        if search:

            filtered_df = filtered_df[
                filtered_df["URL"].str.contains(
                    search,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        if prediction_filter != "All":

            filtered_df = filtered_df[
                filtered_df["Prediction"]
                == prediction_filter
            ]

        filtered_df = filtered_df.sort_values(
            by="Time",
            ascending=False
        )

        st.caption(
            f"Showing {len(filtered_df)} "
            f"of {total} records"
        )

        st.dataframe(
            filtered_df,
            width="stretch",
            hide_index=True,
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

        st.subheader("Report Management")

        left, right = st.columns(2)

        with left:

            st.download_button(
                label="Download CSV Report",
                data=filtered_df.to_csv(index=False),
                file_name="phishguard_scan_report.csv",
                mime="text/csv",
                disabled=filtered_df.empty,
                width="stretch"
            )

        with right:

            confirm_clear = st.checkbox(
                "Confirm clearing all scan history"
            )

            if st.button(
                "Clear All History",
                disabled=not confirm_clear,
                width="stretch"
            ):

                st.session_state.history = []

                st.session_state.last_result = None

                st.rerun()

    else:

        with st.container(border=True):

            st.subheader("No Scan Records")

            st.write(
                "Your scan records will appear here "
                "after analyzing a website."
            )

            st.caption(
                "Open the URL Scanner from the sidebar "
                "to perform your first scan."
            )


# ==========================================
# SYSTEM INFORMATION
# ==========================================

elif page == "About":

    st.title("System Information")

    st.caption(
        "Application architecture and development status."
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        metric_card(
            "about_version",
            "Version",
            "1.0",
            "Development build"
        )

    with c2:

        metric_card(
            "about_phase",
            "Project Phase",
            "09",
            "Streamlit interface"
        )

    with c3:

        metric_card(
            "about_mode",
            "Backend Mode",
            backend.mode,
            "Current prediction engine"
        )

    st.divider()

    st.subheader("About PhishGuard")

    st.write(
        "PhishGuard is a website phishing detection "
        "interface designed to provide URL inspection, "
        "classification visualization and security "
        "analytics through a modular backend."
    )

    st.subheader("Application Architecture")

    with st.container(border=True):

        st.markdown("**01 — User Interface**")

        st.caption(
            "Streamlit dashboard and website scanner"
        )

        st.markdown("**02 — URL Validation**")

        st.caption(
            "Website address validation and normalization"
        )

        st.markdown("**03 — Feature Indicators**")

        st.caption(
            "Inspection of URL structure"
        )

        st.markdown("**04 — Prediction Backend**")

        st.caption(
            "Simulated prediction engine with "
            "future model integration support"
        )

        st.markdown("**05 — Results and Reporting**")

        st.caption(
            "Classification, risk visualization "
            "and CSV reports"
        )

    st.subheader("Module Status")

    modules = pd.DataFrame({
        "Module": [
            "Streamlit GUI",
            "URL Validation",
            "URL Indicators",
            "Threat Analytics",
            "Scan History",
            "CSV Report Export",
            "Backend Interface",
            "Trained ML Model"
        ],
        "Status": [
            "Implemented",
            "Implemented",
            "Implemented",
            "Simulation",
            "Implemented",
            "Implemented",
            "Implemented",
            "Pending Integration"
        ]
    })

    st.dataframe(
        modules,
        hide_index=True,
        width="stretch"
    )

    st.warning(
        "The application currently uses simulated "
        "predictions. A trained machine learning model "
        "must be integrated and validated before "
        "real-world use."
    )


# Footer
st.divider()

st.caption(
    "PhishGuard Security Console  |  "
    "Phase 09  |  Academic Development Project"
)