import streamlit as st
import plotly.express as px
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

    st.warning("Demo mode — all dashboard statistics are simulated.")

    data = generate_demo_data()

    legitimate = int(data["Legitimate"].sum())
    phishing = int(data["Phishing"].sum())

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Scans", legitimate + phishing)
    col2.metric("Legitimate Websites", legitimate)
    col3.metric("Phishing Websites", phishing)

    st.divider()

    left, right = st.columns([2, 1])

    with left:
        st.subheader("Weekly Threat Analysis")

        fig = px.line(
            data,
            x="Date",
            y=["Legitimate", "Phishing"],
            markers=True,
            template="plotly_dark",
            color_discrete_sequence=["#22c55e", "#ef4444"]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Threat Distribution")

        fig = px.pie(
            names=["Legitimate", "Phishing"],
            values=[legitimate, phishing],
            hole=0.65,
            template="plotly_dark",
            color_discrete_sequence=["#22c55e", "#ef4444"]
        )

        st.plotly_chart(fig, use_container_width=True)

# URL Scanner
elif page == "URL Scanner":

    st.title("🔍 Website URL Scanner")
    st.caption("Analyze a website URL for potential threats")

    st.warning("Simulated predictions only. Do not use these results to determine website safety.")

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

                st.session_state.history.append({
                    "URL": url,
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

    if st.session_state.history:

        df = pd.DataFrame(st.session_state.history)

        st.dataframe(df, use_container_width=True)

        st.download_button(
            "Download Scan Report",
            df.to_csv(index=False),
            "scan_history.csv",
            "text/csv"
        )

        if st.button("Clear History"):
            st.session_state.history = []
            st.rerun()

    else:
        st.info("No websites scanned yet.")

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
    - Prediction and risk visualization
    - Scan history
    - Downloadable CSV reports
    - Modular backend integration
    """)