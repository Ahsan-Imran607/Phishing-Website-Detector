import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from pathlib import Path
from datetime import datetime
from backend import backend


st.set_page_config(
    page_title="PhishGuard",
    page_icon="🛡️",
    layout="wide"
)


# Load existing CSS
css_path = Path(__file__).parent / "style.css"

st.markdown(
    f"<style>{css_path.read_text(encoding='utf-8')}</style>",
    unsafe_allow_html=True
)


# Load actual model
try:
    metadata = backend.metadata

except Exception as error:
    st.error(f"Unable to load trained model: {error}")
    st.stop()


# Session state
if "history" not in st.session_state:
    st.session_state.history = []

if "last_result" not in st.session_state:
    st.session_state.last_result = None


BLUE = "#60a5fa"
GREEN = "#34d399"
RED = "#fb7185"
PANEL = "#111c2d"


def metric_card(key, label, value, note):

    with st.container(key=key):
        st.metric(label, value)
        st.caption(note)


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
        margin=dict(l=35, r=25, t=35, b=35),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            title_text=""
        )
    )

    fig.update_xaxes(gridcolor="#263449")
    fig.update_yaxes(gridcolor="#263449")

    return fig


def get_history():

    return pd.DataFrame(
        st.session_state.history,
        columns=[
            "URL",
            "Prediction",
            "Confidence",
            "Phishing Score",
            "Mode",
            "Time"
        ]
    )


def get_summary(df):

    total = len(df)

    legitimate = int(
        (df["Prediction"] == "Legitimate").sum()
    )

    phishing = int(
        (df["Prediction"] == "Phishing").sum()
    )

    rate = phishing / total * 100 if total else 0

    return total, legitimate, phishing, rate


# Sidebar
with st.sidebar:

    st.title("🛡️ PhishGuard")

    st.caption("WEBSITE SECURITY CONSOLE")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "URL Scanner",
            "Scan History",
            "About"
        ],
        index=1,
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

    st.success("Trained model connected")

    st.caption(metadata["model_name"])

    st.caption(
        f"Session scans: {len(st.session_state.history)}"
    )

    st.divider()

    st.caption("PhishGuard v2.0")


# =====================================
# DASHBOARD
# =====================================

if page == "Dashboard":

    st.title("Security Dashboard")

    st.caption(
        "Analytics generated from actual model predictions."
    )

    df = get_history()

    period = st.selectbox(
        "Analysis Period",
        ["Last 7 Days", "Last 5 Days", "Last 3 Days"]
    )

    days = {
        "Last 7 Days": 7,
        "Last 5 Days": 5,
        "Last 3 Days": 3
    }

    dates = pd.date_range(
        end=pd.Timestamp.today().normalize(),
        periods=days[period]
    )

    if not df.empty:

        df["Time"] = pd.to_datetime(df["Time"])

        df = df[
            df["Time"] >= dates[0]
        ].copy()

    total, legitimate, phishing, rate = get_summary(df)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "dashboard_total",
            "Total Scans",
            total,
            "Actual model predictions"
        )

    with c2:
        metric_card(
            "dashboard_safe",
            "Legitimate",
            legitimate,
            "Model classifications"
        )

    with c3:
        metric_card(
            "dashboard_threat",
            "Phishing",
            phishing,
            "Model classifications"
        )

    with c4:
        metric_card(
            "dashboard_rate",
            "Threat Rate",
            f"{rate:.1f}%",
            "Predicted phishing ratio"
        )

    st.divider()

    if not df.empty:

        daily = []

        for date in dates:

            records = df[
                df["Time"].dt.normalize() == date
            ]

            count, safe, threats, threat_rate = (
                get_summary(records)
            )

            daily.append({
                "Date": date.strftime("%d %b"),
                "Legitimate": safe,
                "Phishing": threats,
                "Total": count,
                "Threat Rate": round(threat_rate, 2)
            })

        data = pd.DataFrame(daily)

        left, right = st.columns([2, 1])

        with left:

            st.subheader("Classification Activity")

            fig = px.line(
                data,
                x="Date",
                y=["Legitimate", "Phishing"],
                markers=True,
                color_discrete_sequence=[GREEN, RED]
            )

            fig.update_traces(
                line=dict(width=3)
            )

            fig.update_layout(
                xaxis_title=None,
                yaxis_title="Website Scans"
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        with right:

            st.subheader("Threat Distribution")

            fig = px.pie(
                names=["Legitimate", "Phishing"],
                values=[legitimate, phishing],
                hole=0.73,
                color_discrete_map={
                    "Legitimate": GREEN,
                    "Phishing": RED
                }
            )

            fig.add_annotation(
                text=f"{total} Scans",
                x=0.5,
                y=0.5,
                showarrow=False
            )

            st.plotly_chart(
                style_chart(fig),
                width="stretch"
            )

        st.subheader("Daily Threat Rate")

        fig = px.bar(
            data,
            x="Date",
            y="Threat Rate",
            color_discrete_sequence=[RED],
            text_auto=".1f"
        )

        fig.update_layout(
            yaxis_title="Phishing Rate (%)"
        )

        fig.update_yaxes(range=[0, 100])

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

        with st.expander("View Analytics Data"):
            st.dataframe(
                data,
                hide_index=True,
                width="stretch"
            )

    else:

        st.info(
            "No scans recorded yet. "
            "Analyze websites using the URL Scanner "
            "to populate the dashboard."
        )

    st.caption(
        "Analytics reflect scans performed during the "
        "current session, not global phishing activity."
    )


# =====================================
# URL SCANNER
# =====================================

elif page == "URL Scanner":

    st.title("Website URL Scanner")

    st.caption(
        "Analyze website addresses using the trained "
        "machine learning model."
    )

    with st.container(border=True):

        st.subheader("New Website Analysis")

        with st.form("url_scanner_form", border=False):

            url = st.text_input(
                "Website Address",
                placeholder="https://example.com"
            )

            submitted = st.form_submit_button(
                "Analyze Website",
                type="primary",
                width="stretch"
            )

        st.caption(
            "The application extracts domain features "
            "without visiting the website."
        )

        if submitted:

            st.session_state.last_result = None

            try:

                with st.spinner("Running ML prediction..."):

                    result = backend.predict(url)

                st.session_state.last_result = result

                st.session_state.history.append({
                    "URL": result["url"],
                    "Prediction": result["prediction"],
                    "Confidence": result["confidence"],
                    "Phishing Score": (
                        result["phishing_probability"]
                    ),
                    "Mode": result["mode"],
                    "Time": datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )
                })

            except Exception as error:

                st.error(str(error))

    result = st.session_state.last_result

    if result is not None:

        st.divider()

        st.subheader("Website Analysis Report")

        st.text(result["url"])

        phishing = result["prediction"] == "Phishing"

        if phishing:

            st.error(
                "Model classification: Potential Phishing"
            )

        else:

            st.success(
                "Model classification: Legitimate"
            )

        c1, c2, c3 = st.columns(3)

        with c1:

            metric_card(
                "scanner_threat" if phishing else "scanner_safe",
                "Classification",
                result["prediction"],
                metadata["model_name"]
            )

        with c2:

            metric_card(
                "scanner_confidence",
                "Model Confidence",
                f"{result['confidence']:.1f}%",
                "Predicted class score"
            )

        with c3:

            metric_card(
                "scanner_risk",
                "Phishing Score",
                f"{result['phishing_probability']:.1f}%",
                "Model score for phishing class"
            )

        left, right = st.columns(2)

        with left:

            st.subheader("Phishing Score")

            gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=result["phishing_probability"],
                    number={"suffix": "%"},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {
                            "color": RED if phishing else GREEN
                        },
                        "borderwidth": 0,
                        "steps": [
                            {
                                "range": [0, 50],
                                "color": "#164e3b"
                            },
                            {
                                "range": [50, 100],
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
                "Model-generated score, not a guaranteed "
                "probability of website safety."
            )

        with right:

            st.subheader("Extracted Model Features")

            indicators = pd.DataFrame([
                {
                    "Feature": name,
                    "Value": value
                }
                for name, value
                in result["indicators"].items()
            ])

            st.dataframe(
                indicators,
                hide_index=True,
                width="stretch"
            )

        st.warning(
            "This classification is based on URL domain "
            "features. The model may produce incorrect "
            "predictions. Do not rely on it alone."
        )

    st.divider()

    st.subheader("Session Activity")

    total, legitimate, phishing, rate = get_summary(
        get_history()
    )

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
            legitimate,
            "Model classifications"
        )

    with c3:
        metric_card(
            "session_threat",
            "Phishing",
            phishing,
            "Model classifications"
        )


# =====================================
# SCAN HISTORY
# =====================================

elif page == "Scan History":

    st.title("Scan History")

    st.caption(
        "Review and export actual model predictions."
    )

    df = get_history()

    if not df.empty:

        total, legitimate, phishing, rate = (
            get_summary(df)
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
                legitimate,
                "Model predictions"
            )

        with c3:
            metric_card(
                "history_threat",
                "Phishing",
                phishing,
                "Model predictions"
            )

        st.divider()

        left, right = st.columns(2)

        with left:

            search = st.text_input(
                "Search Website",
                placeholder="Enter domain"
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
                "Confidence":
                    st.column_config.ProgressColumn(
                        "Confidence",
                        min_value=0,
                        max_value=100,
                        format="%.1f%%"
                    )
            }
        )

        st.divider()

        st.download_button(
            "Download CSV Report",
            filtered.to_csv(index=False),
            "phishguard_scan_report.csv",
            "text/csv",
            disabled=filtered.empty,
            width="stretch"
        )

        confirm = st.checkbox(
            "Confirm clearing all scan history"
        )

        if st.button(
            "Clear All History",
            disabled=not confirm
        ):

            st.session_state.history = []
            st.session_state.last_result = None

            st.rerun()

    else:

        st.info("No websites scanned yet.")

    st.caption(
        "Scan history is stored for the current session only."
    )


# =====================================
# SYSTEM INFORMATION
# =====================================

elif page == "About":

    st.title("System Information")

    st.caption("Model architecture and evaluation results")

    st.success(
        f"Active model: {metadata['model_name']}"
    )

    evaluation = metadata["evaluation"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Test Accuracy",
        f"{evaluation['accuracy'] * 100:.2f}%"
    )

    c2.metric(
        "Precision",
        f"{evaluation['precision'] * 100:.2f}%"
    )

    c3.metric(
        "Recall",
        f"{evaluation['recall'] * 100:.2f}%"
    )

    c4.metric(
        "F1 Score",
        f"{evaluation['f1'] * 100:.2f}%"
    )

    st.caption(
        "Held-out test set metrics from model metadata."
    )

    st.divider()

    st.subheader("Model Features")

    for feature in metadata["features"]:

        st.write(feature)

    st.subheader("Confusion Matrix")

    fig = px.imshow(
        evaluation["confusion_matrix"],
        x=["Legitimate", "Phishing"],
        y=["Legitimate", "Phishing"],
        labels={
            "x": "Predicted",
            "y": "Actual",
            "color": "Count"
        },
        text_auto=True,
        color_continuous_scale="Blues"
    )

    st.plotly_chart(
        style_chart(fig, 380),
        width="stretch"
    )

    st.subheader("Dataset Information")

    st.write(metadata["dataset"]["source"])

    st.caption(
        f"Test samples: {evaluation['test_rows']:,}"
    )

    st.warning(
        "The model is not a replacement for a complete "
        "website security assessment."
    )


# Footer
st.divider()

st.caption(
    "PhishGuard v2.0 | ML-Powered Website Classification"
)