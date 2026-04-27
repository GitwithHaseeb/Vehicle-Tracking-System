from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import IsolationForest


class AnomalyDetector:
    def __init__(self, artifact_path: Path) -> None:
        self.artifact_path = artifact_path
        self.model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)

    def train(self, features: np.ndarray) -> None:
        self.model.fit(features)

    def detect(self, speed: float, acceleration: float, heading_delta: float) -> tuple[bool, float]:
        row = np.array([[speed, acceleration, heading_delta]])
        prediction = int(self.model.predict(row)[0])
        score = float(self.model.decision_function(row)[0])
        return prediction == -1, round(score, 4)

    def save(self) -> None:
        self.artifact_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self.model, self.artifact_path)

    def load(self) -> bool:
        if not self.artifact_path.exists():
            return False
        self.model = joblib.load(self.artifact_path)
        return True
