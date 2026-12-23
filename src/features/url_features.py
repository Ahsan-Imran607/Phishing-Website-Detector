from urllib.parse import urlparse


def extract_url_features(url):
    """
    Extract reproducible numerical features from a URL.
    Does not visit or download the website.
    """

    parsed_url = urlparse(url)
    domain = (parsed_url.hostname or "").lower()

    tld = domain.split(".")[-1] if "." in domain else ""

    features = {
        "URLLength": len(url),
        "DomainLength": len(domain),
        "TLDLength": len(tld),
        "NoOfSubDomain": max(0, len(domain.split(".")) - 2),
        "NoOfDegitsInURL": sum(char.isdigit() for char in url),
        "NoOfEqualsInURL": url.count("="),
        "NoOfQMarkInURL": url.count("?"),
        "IsHTTPS": int(parsed_url.scheme.lower() == "https"),
    }

    return features
