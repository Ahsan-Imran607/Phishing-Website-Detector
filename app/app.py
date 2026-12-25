import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from pathlib import Path
from datetime import datetime
from simulated_data import generate_demo_data
from predictor import predict_url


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

# Initialize scan history
if "history" not in st.session_state:
    st.session_state.history = []

# Sidebar
with st.sidebar:
    st.title("🛡️ PhishGuard")
    st.caption("Website Threat Detection")

    page = st.radio(
        "Navigation",
        ["Dashboard", "URL Scanner", "Scan History", "About"]
    )

    st.divider()
    st.info("System Mode: Simulation")


# Dashboard
if page == "Dashboard":

    st.title("Security Dashboard")
    st.caption("Website threat monitoring and analytics")

    st.warning(
        "Demo mode — all dashboard statistics are simulated."
    )

    data = generate_demo_data()

    period = st.selectbox(
        "Select Analysis Period",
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

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Scans", legitimate + phishing)
    col2.metric("Legitimate Websites", legitimate)
    col3.metric("Phishing Websites", phishing)

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        st.subheader("Threat Analysis")

        fig = px.line(
            data,
            x="Date",
            y=["Legitimate", "Phishing"],
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#22c55e", "#ef4444"]
        )

        st.plotly_chart(fig, width="stretch")

    with right:

        st.subheader("Threat Distribution")

        fig = px.pie(
            names=["Legitimate", "Phishing"],
            values=[legitimate, phishing],
            hole=0.65,
            template="plotly_dark",
            color_discrete_sequence=["#22c55e", "#ef4444"]
        )

        st.plotly_chart(fig, width="stretch")

    st.divider()

    st.subheader("Daily Threat Rate")

    threat_chart = px.bar(
        data,
        x="Date",
        y="Threat Rate",
        color="Threat Rate",
        color_continuous_scale="RdYlGn_r",
        template="plotly_dark",
        text_auto=".1f"
    )

    threat_chart.update_layout(
        yaxis_title="Threat Rate (%)",
        xaxis_title="Date"
    )

    st.plotly_chart(
        threat_chart,
        width="stretch"
    )


# URL Scanner
elif page == "URL Scanner":

    st.title("🔍 Website URL Scanner")
    st.caption("Analyze a website URL for potential threats")

    st.warning(
        "Simulated predictions only. "
        "Do not use these results to determine website safety."
    )

    url = st.text_input(
        "Enter Website URL",
        placeholder="https://example.com"
    )

    if st.button("Analyze Website"):

        if not url.strip():

            st.warning("Please enter a URL.")

        else:

            try:

                result = predict_url(url.strip())

                if result["prediction"] == "Phishing":
                    st.error("Simulated Result: Phishing")
                else:
                    st.success("Simulated Result: Legitimate")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Demo Confidence",
                    f"{result['confidence']}%"
                )

                col2.metric(
                    "Demo Risk Level",
                    result["risk_level"]
                )

                st.progress(result["confidence"] / 100)

                # Interactive risk gauge
                demo_risk = (
                    result["confidence"]
                    if result["prediction"] == "Phishing"
                    else 100 - result["confidence"]
                )

                gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=demo_risk,
                    number={"suffix": "%"},
                    title={"text": "Simulated Risk Score"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#38bdf8"},
                        "steps": [
                            {
                                "range": [0, 40],
                                "color": "#166534"
                            },
                            {
                                "range": [40, 70],
                                "color": "#a16207"
                            },
                            {
                                "range": [70, 100],
                                "color": "#991b1b"
                            }
                        ]
                    }
                ))

                gauge.update_layout(
                    template="plotly_dark",
                    height=300
                )

                st.plotly_chart(
                    gauge,
                    width="stretch"
                )

                st.caption(
                    "Simulated score, not an actual "
                    "security risk assessment."
                )

                # URL security indicators
                st.divider()

                st.subheader("URL Security Indicators")

                indicators = result["indicators"]

                for name, value in indicators.items():

                    if isinstance(value, bool):
                        value = "Yes" if value else "No"

                    left, right = st.columns([2, 1])

                    left.write(name)
                    right.write(str(value))

                st.caption(
                    "Indicators describe URL structure only. "
                    "They do not establish website safety."
                )

                # Save scan history
                st.session_state.history.append({
                    "URL": result["url"],
                    "Prediction": result["prediction"],
                    "Demo Confidence": result["confidence"],
                    "Mode": "Simulation",
                    "Time": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                })

            except ValueError as error:

                st.error(str(error))


# Scan History
elif page == "Scan History":

    st.title("📋 Scan History")
    st.caption("Manage and analyze previous website scans")

    st.info(
        "All scan results are simulated. "
        "History is stored for the current session only."
    )

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        total = len(df)

        phishing_count = int(
            (df["Prediction"] == "Phishing").sum()
        )

        legitimate_count = int(
            (df["Prediction"] == "Legitimate").sum()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Scans", total)
        col2.metric("Phishing", phishing_count)
        col3.metric("Legitimate", legitimate_count)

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
                "Filter by Prediction",
                ["All", "Phishing", "Legitimate"]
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
                filtered_df["Prediction"] == prediction_filter
            ]

        filtered_df = filtered_df.sort_values(
            by="Time",
            ascending=False
        )

        st.caption(
            f"Showing {len(filtered_df)} of {total} scans"
        )

        st.dataframe(
            filtered_df,
            width="stretch",
            hide_index=True
        )

        st.divider()

        st.subheader("Export and Manage History")

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                label="Download Filtered Report",
                data=filtered_df.to_csv(index=False),
                file_name="phishguard_scan_report.csv",
                mime="text/csv",
                disabled=filtered_df.empty
            )

        with col2:
            confirm_clear = st.checkbox(
                "Confirm clearing all scan history"
            )

            if st.button(
                "Clear All History",
                disabled=not confirm_clear
            ):
                st.session_state.history = []
                st.rerun()

    else:
        st.info(
            "No websites scanned yet. "
            "Visit the URL Scanner to perform a scan."
        )


# About
elif page == "About":

    st.title("About PhishGuard")

    st.write("""
    PhishGuard is a website phishing detection application
    designed to identify potentially malicious URLs.

    The application is currently running in simulation mode.
    A trained machine learning model will be integrated
    in the final development phase.
    """)

    st.subheader("Application Features")

    st.markdown("""
    - Interactive security dashboard
    - Website URL scanner
    - Advanced URL validation
    - URL security indicators
    - Interactive risk gauge
    - Date-based analytics filters
    - Daily threat rate visualization
    - Scan history
    - Downloadable CSV reports
    - Modular backend integration
    """)