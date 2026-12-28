# PhishGuard - Streamlit Application

PhishGuard is a machine learning-based phishing
website classification interface.

## Features

- Trained Random Forest model integration
- URL validation and feature extraction
- Actual classification scores
- Interactive threat analytics
- Scan history and CSV reports
- Model evaluation metrics

## Installation

pip install -r requirements.txt

## Run

python -m streamlit run app/app.py

## Model

The application loads models/best_pipeline.joblib
and uses the existing URL feature extraction module.

Dashboard statistics are generated from actual
predictions during the current session.

Model predictions are not guaranteed assessments
of website safety.