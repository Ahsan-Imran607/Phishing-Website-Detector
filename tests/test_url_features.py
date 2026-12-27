from src.features.url_features import extract_url_features
from src.modeling.pipeline import FEATURE_COLUMNS


def test_feature_names_and_order():
    assert list(extract_url_features("https://example.com")) == FEATURE_COLUMNS


def test_scheme_www_and_path_are_ignored():
    expected = extract_url_features("https://www.example.com")
    for url in ("http://example.com/login?id=1", "example.com/a/b"):
        assert extract_url_features(url) == expected


def test_ip_domain():
    features = extract_url_features("http://192.168.1.1/login")
    assert features["IsDomainIP"] == 1
    assert features["NoOfSubDomain"] == 0
