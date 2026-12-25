from predictor import predict_url, validate_url


class PredictionBackend:

    def __init__(self, model_predictor=None):
        self.model_predictor = model_predictor

    @property
    def mode(self):
        if self.model_predictor is None:
            return "Simulation"

        return "Live Model"

    def predict(self, url):

        url = validate_url(url)

        if self.model_predictor is None:
            return predict_url(url)

        result = self.model_predictor(url)

        required_fields = {
            "prediction",
            "confidence",
            "risk_level",
            "indicators"
        }

        if not isinstance(result, dict):
            raise ValueError("Invalid backend response.")

        missing = required_fields - result.keys()

        if missing:
            raise ValueError(f"Missing fields: {missing}")

        if result["prediction"] not in (
            "Phishing", "Legitimate"
        ):
            raise ValueError("Invalid prediction label.")

        if not 0 <= result["confidence"] <= 100:
            raise ValueError("Invalid confidence score.")

        return {
            **result,
            "url": url,
            "mode": self.mode
        }


backend = PredictionBackend()