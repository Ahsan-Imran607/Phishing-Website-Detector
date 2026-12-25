from ipaddress import ip_address
from urllib.parse import urlparse


def extract_url_features(url):
    """
    Extract numerical features from a URL's domain only.
    Scheme, "www." and path are ignored because in PhiUSIIL every
    legitimate URL is https://www.<domain> with no path.
    Does not visit or download the website.
    """

    url = url.strip()
    if "://" not in url:
        url = "//" + url

    domain = (urlparse(url).hostname or "").lower().rstrip(".")
    domain = domain.removeprefix("www.")

    try:
        ip_address(domain)
        is_ip = 1
    except ValueError:
        is_ip = 0

    parts = domain.split(".")
    has_tld = len(parts) > 1 and not is_ip

    return {
        "DomainLength": len(domain),
        "TLDLength": len(parts[-1]) if has_tld else 0,
        "NoOfSubDomain": max(0, len(parts) - 2) if has_tld else 0,
        "NoOfDigitsInDomain": sum(c.isdigit() for c in domain),
        "NoOfHyphensInDomain": domain.count("-"),
        "IsDomainIP": is_ip,
    }
