import hashlib
from urllib.parse import urlparse


def predict_url(url):
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("Please enter a valid HTTP or HTTPS URL.")

    # Simulated prediction only
    value = int(hashlib.sha256(url.encode()).hexdigest(), 16)
    score = 60 + value % 40

    is_phishing = value % 2 == 0

    return {
        "url": url,
        "prediction": "Phishing" if is_phishing else "Legitimate",
        "confidence": score,
        "risk_level": "High" if is_phishing else "Low",
        "mode": "Simulation"
    }