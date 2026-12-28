
from pathlib import Path
from urllib.parse import urlparse
import json
import sys

import joblib
import pandas as pd
import streamlit as st

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

MODEL_PATH = PROJECT_ROOT / "models" / "best_pipeline.joblib"
METRICS_PATH = PROJECT_ROOT / "reports" / "metrics.json"
METADATA_PATH = PROJECT_ROOT / "models" / "metadata.json"

FEATURE_COLUMNS = [
    "DomainLength",
    "TLDLength",
    "NoOfSubDomain",
    "NoOfDigitsInDomain",
    "NoOfHyphensInDomain",
    "IsDomainIP"
]

PHISHING = 1
LEGITIMATE = 0

# Import your actual feature extraction function
from src.features.url_features import extract_url_features


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PhishGuard | URL Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

header[data-testid="stHeader"] {
    background-color: #0B1120;
}

section[data-testid="stSidebar"] {
    background-color: #111A2E;
    border-right: 1px solid #24324A;
}

section[data-testid="stSidebar"] * {
    color: #DCE5F5;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #F8FAFC;
    margin-bottom: 4px;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
    margin-bottom: 28px;
}

.section-title {
    font-size: 19px;
    font-weight: 700;
    color: #F1F5F9;
    margin-top: 15px;
    margin-bottom: 12px;
}

.info-card {
    background: #131F35;
    border: 1px solid #263750;
    border-radius: 12px;
    padding: 18px;
    min-height: 105px;
}

.info-label {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 10px;
}

.info-value {
    color: #F8FAFC;
    font-size: 23px;
    font-weight: 700;
}

.info-description {
    color: #64748B;
    font-size: 11px;
    margin-top: 5px;
}

.prediction-card {
    background: #131F35;
    border: 1px solid #263750;
    border-radius: 14px;
    padding: 25px;
    margin-top: 15px;
}

.safe-result {
    background: #102D2A;
    border: 1px solid #176B55;
    border-radius: 12px;
    padding: 20px;
}

.danger-result {
    background: #351A25;
    border: 1px solid #963B50;
    border-radius: 12px;
    padding: 20px;
}

.result-title {
    font-size: 25px;
    font-weight: 800;
    margin-bottom: 8px;
}

.result-description {
    color: #CBD5E1;
    font-size: 13px;
}

div.stButton > button {
    background: #2563EB;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
    padding: 10px 20px;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: #1D4ED8;
    color: white;
    border: none;
}

div[data-testid="stTextInput"] input {
    background: #111A2E;
    color: white;
    border: 1px solid #334155;
    border-radius: 9px;
}

div[data-testid="stMetric"] {
    background: #131F35;
    border: 1px solid #263750;
    border-radius: 10px;
    padding: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

div[data-testid="stMetricValue"] {
    color: #F8FAFC;
}

hr {
    border-color: #263750;
}

.footer {
    text-align: center;
    color: #64748B;
    font-size: 12px;
    padding: 25px 0;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD MODEL AND PROJECT INFORMATION
# --------------------------------------------------

@st.cache_resource
def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Trained model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


@st.cache_data
def load_metrics():
    if METRICS_PATH.exists():
        with open(METRICS_PATH, "r") as file:
            return json.load(file)

    return None


@st.cache_data
def load_metadata():
    if METADATA_PATH.exists():
        with open(METADATA_PATH, "r") as file:
            return json.load(file)

    return None


# --------------------------------------------------
# URL VALIDATION AND FEATURE EXTRACTION
# --------------------------------------------------

def prepare_url(url):

    url = url.strip()

    if not url:
        raise ValueError("Please enter a URL.")

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ["http", "https"]:
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Please enter a valid URL with a domain.")

    return url


def extract_features(url):

    features = extract_url_features(url)

    return pd.DataFrame(
        [[features[column] for column in FEATURE_COLUMNS]],
        columns=FEATURE_COLUMNS
    )


# --------------------------------------------------
# PREDICTION FUNCTION
# --------------------------------------------------

def predict_url(url, model):

    prepared_url = prepare_url(url)

    features = extract_features(prepared_url)

    prediction = int(model.predict(features)[0])

    classes = list(model.classes_)
    phishing_index = classes.index(PHISHING)
    legitimate_index = classes.index(LEGITIMATE)

    probabilities = model.predict_proba(features)[0]

    phishing_probability = float(probabilities[phishing_index])
    legitimate_probability = float(probabilities[legitimate_index])

    return {
        "url": url,
        "prediction": prediction,
        "phishing_probability": phishing_probability,
        "legitimate_probability": legitimate_probability,
        "features": features
    }


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "history" not in st.session_state:
    st.session_state.history = []


# --------------------------------------------------
# LOAD APPLICATION DATA
# --------------------------------------------------

try:
    model = load_model()
except Exception as error:
    st.error(f"Unable to load the trained model: {error}")
    st.info(
        "Make sure models/best_pipeline.joblib exists "
        "and run the application from your project root."
    )
    st.stop()

metrics = load_metrics()
metadata = load_metadata()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🛡️ PhishGuard")

    st.caption("AI-Powered Phishing Detection")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "URL Scanner",
            "Batch Scanner",
            "Scan History",
            "Model Information"
        ]
    )

    st.divider()

    st.markdown("### Model Status")

    st.success("Trained model loaded")

    classifier_name = (
        metadata.get("model_name", "Unknown")
        if metadata else "Unknown"
    )

    st.caption(f"Classifier: {classifier_name}")

    st.divider()

    st.caption("Machine Learning Project")

    st.caption("Built using Python and Scikit-learn")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">PhishGuard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Detect suspicious URLs using your trained machine learning model.'
    '</div>',
    unsafe_allow_html=True
)


# ==================================================
# PAGE 1: URL SCANNER
# ==================================================

if page == "URL Scanner":

    st.markdown(
        '<div class="section-title">🔍 URL Security Scanner</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Enter a website URL below to analyze its domain "
        "features and predict whether it is legitimate or phishing."
    )

    with st.container(border=True):

        url_input = st.text_input(
            "Website URL",
            placeholder="https://example.com",
            help="Enter a domain or complete website URL."
        )

        scan_button = st.button(
            "🔎 Analyze URL",
            use_container_width=True
        )

    if scan_button:

        try:

            with st.spinner("Analyzing URL using the trained model..."):

                result = predict_url(url_input, model)

            st.session_state.last_result = result

            st.session_state.history.insert(
                0,
                {
                    "URL": result["url"],
                    "Prediction": (
                        "Phishing"
                        if result["prediction"] == PHISHING
                        else "Legitimate"
                    ),
                    "Phishing Probability": (
                        result["phishing_probability"] * 100
                    )
                }
            )

            st.session_state.history = (
                st.session_state.history[:50]
            )

        except Exception as error:
            st.error(f"Unable to analyze URL: {error}")

    # Display latest prediction

    if "last_result" in st.session_state:

        result = st.session_state.last_result

        st.markdown("---")

        st.markdown(
            '<div class="section-title">Analysis Result</div>',
            unsafe_allow_html=True
        )

        if result["prediction"] == PHISHING:

            st.markdown("""
            <div class="danger-result">
                <div class="result-title" style="color:#F87171;">
                    ⚠️ Phishing Detected
                </div>
                <div class="result-description">
                    The trained model classified this URL as
                    potentially malicious. Avoid entering sensitive
                    information on this website.
                </div>
            </div>
            """, unsafe_allow_html=True)

        else:

            st.markdown("""
            <div class="safe-result">
                <div class="result-title" style="color:#4ADE80;">
                    ✓ Legitimate URL
                </div>
                <div class="result-description">
                    The trained model classified this URL as legitimate.
                    This does not guarantee that the website is completely
                    safe.
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.write("")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Phishing Probability",
                f"{result['phishing_probability'] * 100:.2f}%"
            )

        with col2:

            st.metric(
                "Legitimate Probability",
                f"{result['legitimate_probability'] * 100:.2f}%"
            )

        st.progress(result["phishing_probability"])

        st.caption(
            "Probability is the trained model's estimated class probability, "
            "not a guarantee of actual website safety."
        )

        st.markdown(
            '<div class="section-title">Extracted URL Features</div>',
            unsafe_allow_html=True
        )

        st.write(
            "These six numerical features are extracted from the "
            "URL domain and passed to the trained pipeline."
        )

        feature_data = result["features"].iloc[0]

        feature_columns = st.columns(3)

        for index, (feature, value) in enumerate(feature_data.items()):

            with feature_columns[index % 3]:

                st.metric(
                    label=feature,
                    value=str(value)
                )

        with st.expander("View analyzed URL"):
            st.code(result["url"])

        with st.expander("How this prediction works"):

            st.write("""
            1. The URL is validated.
            2. Six numerical domain features are extracted.
            3. The extracted features are passed to the saved
               Scikit-learn pipeline.
            4. The trained classifier predicts the URL category.
            5. The model's class probabilities are displayed.
            """)

    else:

        st.info("Enter a URL above and click Analyze URL to begin.")


# ==================================================
# PAGE 2: BATCH SCANNER
# ==================================================

elif page == "Batch Scanner":

    st.markdown(
        '<div class="section-title">📁 Batch URL Scanner</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Upload a CSV file containing a column named `URL` "
        "to analyze multiple URLs using the trained model."
    )

    uploaded_file = st.file_uploader(
        "Upload CSV file",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:

            uploaded_df = pd.read_csv(uploaded_file)

            if "URL" not in uploaded_df.columns:
                st.error("Your CSV must contain a column named URL.")

            else:

                st.write(f"Uploaded records: **{len(uploaded_df)}**")

                st.dataframe(
                    uploaded_df.head(10),
                    use_container_width=True
                )

                if st.button(
                    "Analyze All URLs",
                    use_container_width=True
                ):

                    results = []
                    progress = st.progress(0)

                    for index, url in enumerate(uploaded_df["URL"]):

                        try:

                            result = predict_url(str(url), model)

                            results.append({
                                "URL": url,
                                "Prediction": (
                                    "Phishing"
                                    if result["prediction"] == PHISHING
                                    else "Legitimate"
                                ),
                                "Phishing Probability": round(
                                    result["phishing_probability"] * 100,
                                    2
                                ),
                                "Legitimate Probability": round(
                                    result["legitimate_probability"] * 100,
                                    2
                                )
                            })

                        except Exception as error:

                            results.append({
                                "URL": url,
                                "Prediction": "Invalid URL",
                                "Phishing Probability": None,
                                "Legitimate Probability": None
                            })

                        progress.progress(
                            (index + 1) / len(uploaded_df)
                        )

                    result_df = pd.DataFrame(results)

                    st.session_state.batch_results = result_df

        except Exception as error:

            st.error(f"Unable to read CSV: {error}")

    if "batch_results" in st.session_state:

        result_df = st.session_state.batch_results

        st.markdown("---")

        st.markdown("### Batch Analysis Results")

        valid_results = result_df[
            result_df["Prediction"].isin(
                ["Phishing", "Legitimate"]
            )
        ]

        phishing_count = (
            valid_results["Prediction"] == "Phishing"
        ).sum()

        legitimate_count = (
            valid_results["Prediction"] == "Legitimate"
        ).sum()

        col1, col2, col3 = st.columns(3)

        col1.metric("Total URLs", len(result_df))
        col2.metric("Phishing URLs", int(phishing_count))
        col3.metric("Legitimate URLs", int(legitimate_count))

        st.dataframe(
            result_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = result_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Analysis Report",
            data=csv_data,
            file_name="phishing_scan_results.csv",
            mime="text/csv",
            use_container_width=True
        )


# ==================================================
# PAGE 3: SCAN HISTORY
# ==================================================

elif page == "Scan History":

    st.markdown(
        '<div class="section-title">🕒 Scan History</div>',
        unsafe_allow_html=True
    )

    st.write("Your recent scans during this application session.")

    history = st.session_state.history

    if history:

        history_df = pd.DataFrame(history)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        csv_data = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Scan History",
            data=csv_data,
            file_name="scan_history.csv",
            mime="text/csv"
        )

        if st.button("Clear History"):

            st.session_state.history = []

            if "last_result" in st.session_state:
                del st.session_state.last_result

            st.rerun()

    else:

        st.info("No URLs have been scanned in this session yet.")


# ==================================================
# PAGE 4: MODEL INFORMATION
# ==================================================

elif page == "Model Information":

    st.markdown(
        '<div class="section-title">🧠 Model Information</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Information below is loaded from your actual saved model "
        "metadata and evaluation report."
    )

    if metadata:

        training = metadata.get("training", {})
        dataset = metadata.get("dataset", {})

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("### Classifier")

            st.write(metadata.get("model_name", "Not available"))

            st.markdown("### Scikit-learn Version")

            st.write(metadata.get(
                "scikit_learn_version",
                "Not available"
            ))

        with col2:

            st.markdown("### Dataset")

            st.write(dataset.get("source", "Not available"))

            st.markdown("### Dataset Version")

            st.write(dataset.get("version", "Not available"))

        st.markdown("---")

        st.markdown("### Training Configuration")

        st.write(
            "**Data splitting:**",
            training.get("split", "Not available")
        )

        st.write(
            "**Cross-validation:**",
            training.get("cross_validation", "Not available")
        )

        st.write(
            "**Model selection metric:**",
            training.get("selection_metric", "Not available")
        )

        with st.expander("View model parameters"):

            st.json(training.get("parameters", {}))

        with st.expander("View model features"):

            st.json(metadata.get("features", []))

    else:

        st.warning(
            "Model metadata not found. Run "
            "`python -m src.modeling.save_metadata` "
            "to generate it."
        )

    st.markdown("---")

    st.markdown("### Model Evaluation")

    if metrics:

        metric_columns = st.columns(3)

        metric_items = [
            ("Accuracy", "accuracy"),
            ("Precision", "precision"),
            ("Recall", "recall"),
            ("F1 Score", "f1"),
            ("ROC-AUC", "roc_auc"),
            ("PR-AUC", "pr_auc")
        ]

        for index, (label, key) in enumerate(metric_items):

            with metric_columns[index % 3]:

                st.metric(
                    label,
                    f"{metrics[key] * 100:.2f}%"
                )

        st.markdown("---")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Test Records",
            f"{metrics.get('test_rows', 0):,}"
        )

        col2.metric(
            "Missed Phishing",
            f"{metrics.get('missed_phishing', 0):,}"
        )

        col3.metric(
            "False Alarms",
            f"{metrics.get('false_alarms', 0):,}"
        )

        st.markdown("### Confusion Matrix")

        matrix = metrics.get("confusion_matrix")

        if matrix:

            matrix_df = pd.DataFrame(
                matrix,
                index=["Actual Legitimate", "Actual Phishing"],
                columns=["Predicted Legitimate", "Predicted Phishing"]
            )

            st.dataframe(
                matrix_df,
                use_container_width=True
            )

        st.caption(
            "These are evaluation results from the saved test-set report, "
            "not results from the current URL scan."
        )

        st.markdown("### Evaluation Charts")

        chart_files = [
            ("Confusion Matrix", "confusion_matrix.png"),
            ("ROC Curve", "roc_curve.png"),
            ("Precision-Recall Curve", "pr_curve.png"),
            ("Feature Importance", "feature_importance.png")
        ]

        for title, filename in chart_files:

            chart_path = PROJECT_ROOT / "reports" / filename

            if chart_path.exists():

                with st.expander(title):

                    st.image(
                        str(chart_path),
                        use_container_width=True
                    )

    else:

        st.warning(
            "Evaluation metrics were not found. "
            "Run your evaluation script to generate reports/metrics.json."
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("---")

st.markdown("""
<div class="footer">
    PhishGuard · Machine Learning Based Phishing Detection
    <br>
    Built with Python · Streamlit · Scikit-learn
</div>
""", unsafe_allow_html=True)
