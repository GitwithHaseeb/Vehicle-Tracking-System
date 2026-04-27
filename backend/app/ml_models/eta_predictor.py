from pathlib import Path

import joblib
import numpy as np
from sklearn.linear_model import LinearRegression


class EtaPredictor:
    def __init__(self, artifact_path: Path) -> None:
        self.artifact_path = artifact_path
        self.model = LinearRegression()
        self._trained = False

    def train(self, features: np.ndarray, targets: np.ndarray) -> None:
        self.model.fit(features, targets)
        self._trained = True

    def predict_minutes(self, distance_km: float, speed_kmh: float, hour_of_day: float) -> float:
        speed_kmh = max(speed_kmh, 1.0)
        row = np.array([[distance_km, speed_kmh, hour_of_day]])
        value = float(self.model.predict(row)[0])
        return max(1.0, round(value, 2))

    def save(self) -> None:
        self.artifact_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, self.artifact_path)

    def load(self) -> bool:
        if not self.artifact_path.exists():
            return False
        self.model = joblib.load(self.artifact_path)
        self._trained = True
        return True
