from datetime import datetime
from pathlib import Path

import numpy as np

from app.ml_models.anomaly_detector import AnomalyDetector
from app.ml_models.behavior_scorer import BehaviorScorer
from app.ml_models.eta_predictor import EtaPredictor


class ModelRegistry:
    def __init__(self, artifacts_dir: Path) -> None:
        self.eta = EtaPredictor(artifacts_dir / "eta_model.joblib")
        self.anomaly = AnomalyDetector(artifacts_dir / "anomaly_model.joblib")
        self.behavior = BehaviorScorer(artifacts_dir / "behavior_model.joblib")

    def ensure_models(self) -> None:
        loaded = self.eta.load() and self.anomaly.load() and self.behavior.load()
        if not loaded:
            self.train_all()

    def train_all(self) -> None:
        rng = np.random.default_rng(42)

        # ETA regression data: distance, speed, hour -> eta minutes.
        distance = rng.uniform(2, 120, 500)
        speed = rng.uniform(15, 95, 500)
        hour = rng.integers(0, 24, 500)
        traffic_penalty = np.where((hour >= 7) & (hour <= 9), 1.3, 1.0) + np.where(
            (hour >= 17) & (hour <= 19), 0.4, 0.0
        )
        eta_minutes = (distance / np.maximum(speed, 1)) * 60 * traffic_penalty + rng.normal(0, 4, 500)
        eta_features = np.column_stack((distance, speed, hour))
        self.eta.train(eta_features, eta_minutes)
        self.eta.save()

        # Anomaly dataset: mostly normal speeds/acceleration with outlier samples.
        normal_speed = rng.normal(52, 12, 550)
        normal_accel = rng.normal(0.8, 0.9, 550)
        normal_heading = rng.normal(12, 9, 550)
        outlier_speed = rng.normal(115, 8, 60)
        outlier_accel = rng.normal(4.8, 1.2, 60)
        outlier_heading = rng.normal(55, 10, 60)
        anomaly_features = np.concatenate(
            [
                np.column_stack((normal_speed, normal_accel, normal_heading)),
                np.column_stack((outlier_speed, outlier_accel, outlier_heading)),
            ],
            axis=0,
        )
        self.anomaly.train(anomaly_features)
        self.anomaly.save()

        # Driver behavior clusters: [mean speed, accel std, braking events].
        eco = np.column_stack((rng.normal(35, 6, 180), rng.normal(0.4, 0.2, 180), rng.normal(1, 0.8, 180)))
        normal = np.column_stack(
            (rng.normal(55, 7, 220), rng.normal(0.9, 0.3, 220), rng.normal(3, 1.0, 220))
        )
        aggressive = np.column_stack(
            (rng.normal(78, 10, 180), rng.normal(1.8, 0.6, 180), rng.normal(6, 1.5, 180))
        )
        behavior_features = np.vstack((eco, normal, aggressive))
        self.behavior.train(behavior_features)
        self.behavior.save()

    def predict_eta(self, distance_km: float, speed_kmh: float) -> float:
        return self.eta.predict_minutes(distance_km, speed_kmh, datetime.utcnow().hour)
