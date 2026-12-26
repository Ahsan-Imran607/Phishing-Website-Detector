# PhishGuard - Phase 9

## Streamlit Application

A professional graphical interface for the
Phishing Website Detector project.

## Features

- Interactive security dashboard
- Modern dark theme and animations
- URL validation
- URL security indicators
- Simulated phishing predictions
- Interactive risk gauge
- Date-based analytics
- Searchable scan history
- CSV report export
- Modular prediction backend

## Installation

pip install streamlit pandas plotly

## Run Application

python -m streamlit run app/app.py

## Backend Integration

The PredictionBackend class supports a custom
model prediction function.

The function must accept a validated URL and
return prediction, confidence, risk_level,
and indicators.

## Current Status

The GUI currently operates in simulation mode.
All prediction scores are simulated.

Actual ML model integration, live dashboard
data, and corresponding GUI labels must be
updated and tested before enabling live mode.