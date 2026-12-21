
from urllib.parse import urlparse
import ipaddress


def extract_url_features(url):
    """
    Extract numerical and categorical features from a URL.
    """

    parsed_url = urlparse(url)

    # Extract domain
    domain = (parsed_url.hostname or "").lower()

    # Check whether domain is an IP address
    try:
        ipaddress.ip_address(domain)
        is_domain_ip = 1
    except ValueError:
        is_domain_ip = 0

    # Extract Top Level Domain
    tld = domain.split(".")[-1] if "." in domain else ""

    # Check basic URL obfuscation indicators
    has_obfuscation = int(
        "%" in url or
        "@" in url or
        "\\" in url
    )

    features = {
        "URLLength": len(url),
        "DomainLength": len(domain),
        "IsDomainIP": is_domain_ip,
        "TLD": tld,
        "HasObfuscation": has_obfuscation,
        "IsHTTPS": int(parsed_url.scheme.lower() == "https"),
        "NoOfSubDomain": max(0, len(domain.split(".")) - 2),
        "NoOfLettersInURL": sum(char.isalpha() for char in url),
        "NoOfDegitsInURL": sum(char.isdigit() for char in url),
        "NoOfQMarkInURL": url.count("?"),
        "NoOfEqualsInURL": url.count("="),
        "NoOfAmpersandInURL": url.count("&"),
    }

    return features
