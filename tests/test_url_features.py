
from src.features.url_features import extract_url_features


def test_extract_url_features():
    url = "https://www.example.com/login?id=123"

    features = extract_url_features(url)

    assert features["URLLength"] == len(url)
    assert features["DomainLength"] == len("www.example.com")
    assert features["TLDLength"] == len("com")
    assert features["IsHTTPS"] == 1
    assert features["NoOfSubDomain"] == 1
    assert features["NoOfDegitsInURL"] == 3
    assert features["NoOfQMarkInURL"] == 1
    assert features["NoOfEqualsInURL"] == 1


def test_https_detection():
    url = "https://example.com"

    features = extract_url_features(url)

    assert features["IsHTTPS"] == 1


def test_http_detection():
    url = "http://example.com"

    features = extract_url_features(url)

    assert features["IsHTTPS"] == 0


def test_domain_length():
    url = "https://example.com"

    features = extract_url_features(url)

    assert features["DomainLength"] == len("example.com")
