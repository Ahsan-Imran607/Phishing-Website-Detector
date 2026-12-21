
from src.features.url_features import extract_url_features


def test_extract_url_features():
    url = "https://www.example.com/login?id=123"

    features = extract_url_features(url)

    assert features["URLLength"] == len(url)
    assert features["DomainLength"] == len("www.example.com")
    assert features["IsHTTPS"] == 1
    assert features["NoOfSubDomain"] == 1
    assert features["NoOfDegitsInURL"] == 3
    assert features["NoOfQMarkInURL"] == 1
    assert features["NoOfEqualsInURL"] == 1
    assert features["NoOfSubDomain"] == 1

    print("URL feature extraction test passed!")


def test_ip_domain():
    url = "http://192.168.1.1/login"

    features = extract_url_features(url)

    assert features["IsDomainIP"] == 1


def test_https_detection():
    url = "https://example.com"

    features = extract_url_features(url)

    assert features["IsHTTPS"] == 1


def test_url_obfuscation():
    url = "http://example.com/login%20page"

    features = extract_url_features(url)

    assert features["HasObfuscation"] == 1

