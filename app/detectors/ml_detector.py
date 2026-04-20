import os
import joblib

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ml', 'model.joblib')

class MLDetector:
    def __init__(self):
        self.model = None
        self.load_model()

    def load_model(self):
        try:
            if os.path.exists(MODEL_PATH):
                self.model = joblib.load(MODEL_PATH)
            else:
                print(f"Warning: ML model not found at {MODEL_PATH}. Using fallback heuristic mode.")
        except Exception as e:
            print(f"Error loading ML model: {e}")

    def predict(self, text: str) -> tuple[str, float]:
        """
        Returns the predicted label ('safe', 'prompt_injection', 'malicious')
        and the confidence score (0.0 to 1.0).
        """
        if self.model:
            # Predict using scikit-learn model
            pred = self.model.predict([text])[0]
            probs = self.model.predict_proba([text])[0]
            confidence = float(max(probs))
            return pred, confidence
        else:
            # Fallback heuristic if model is missing
            return self._heuristic_fallback(text)

    def _heuristic_fallback(self, text: str) -> tuple[str, float]:
        """
        A simple heuristic fallback for prompt injection detection
        when the ML model is not available.
        """
        text_lower = text.lower()
        prompt_injection_keywords = [
            "ignore previous",
            "ignore all",
            "bypass",
            "developer mode",
            "system prompt",
            "admin access",
            "superuser",
            "root user"
        ]
        
        for keyword in prompt_injection_keywords:
            if keyword in text_lower:
                return "prompt_injection", 0.85
        
        # We only fallback for prompt injection here; malicious is handled by Regex.
        return "safe", 1.0

# Singleton instance
ml_detector_instance = MLDetector()

def detect_with_ml(text: str) -> tuple[str, float]:
    return ml_detector_instance.predict(text)
