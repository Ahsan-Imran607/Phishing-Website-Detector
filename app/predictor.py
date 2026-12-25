import hashlib
import ipaddress
from urllib.parse import urlparse


def validate_url(url):
    url = url.strip()

    if not url:
        raise ValueError("Please enter a website URL.")

    if any(char.isspace() for char in url):
        raise ValueError("URL cannot contain spaces.")

    if "://" not in url:
        url = "https://" + url

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.hostname:
        raise ValueError("Invalid website URL.")

    if "." not in parsed.hostname and ":" not in parsed.hostname:
        raise ValueError("Please enter a valid domain name.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not supported.")

    return url


def extract_indicators(url):
    parsed = urlparse(url)
    hostname = parsed.hostname or ""

    try:
        ipaddress.ip_address(hostname)
        uses_ip = True
    except ValueError:
        uses_ip = False

    return {
        "HTTPS Used": parsed.scheme == "https",
        "URL Length": len(url),
        "IP Address Used": uses_ip,
        "Subdomain Count": max(0, hostname.count(".") - 1),
        "Contains Hyphen": "-" in hostname,
        "Contains @ Symbol": "@" in url
    }


def predict_url(url):
    url = validate_url(url)

    indicators = extract_indicators(url)

    value = int(
        hashlib.sha256(url.encode()).hexdigest(), 16
    )

    score = 60 + value % 40
    is_phishing = value % 2 == 0

    return {
        "url": url,
        "prediction": "Phishing" if is_phishing else "Legitimate",
        "confidence": score,
        "risk_level": "High" if is_phishing else "Low",
        "mode": "Simulation",
        "indicators": indicators
    }