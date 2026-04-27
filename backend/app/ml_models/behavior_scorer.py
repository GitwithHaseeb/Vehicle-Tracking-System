from pathlib import Path

import joblib
import numpy as np
from sklearn.cluster import KMeans


class BehaviorScorer:
    def __init__(self, artifact_path: Path) -> None:
        self.artifact_path = artifact_path
        self.model = KMeans(n_clusters=3, n_init=10, random_state=42)
        self.cluster_label_map: dict[int, str] = {}

    def train(self, features: np.ndarray) -> None:
        self.model.fit(features)
        centers = self.model.cluster_centers_
        aggression_index = centers[:, 0] + (centers[:, 1] * 8) + (centers[:, 2] * 3)
        ordered = np.argsort(aggression_index)
        labels = ["Eco", "Normal", "Aggressive"]
        self.cluster_label_map = {int(cluster_id): labels[idx] for idx, cluster_id in enumerate(ordered)}

    def score(self, speed_mean: float, accel_std: float, brake_events: float) -> str:
        row = np.array([[speed_mean, accel_std, brake_events]])
        cluster = int(self.model.predict(row)[0])
        return self.cluster_label_map.get(cluster, "Normal")

    def save(self) -> None:
        self.artifact_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump({"model": self.model, "cluster_label_map": self.cluster_label_map}, self.artifact_path)

    def load(self) -> bool:
        if not self.artifact_path.exists():
            return False
        payload = joblib.load(self.artifact_path)
        self.model = payload["model"]
        self.cluster_label_map = payload["cluster_label_map"]
        return True
