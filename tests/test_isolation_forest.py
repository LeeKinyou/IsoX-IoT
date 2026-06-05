import numpy as np
import pytest

from isox_iot.edge.isolation_forest import IsolationForestDetector
from isox_iot.exceptions import ModelNotTrainedError


class TestIsolationForestDetector:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        X[:10] += 10  # Inject anomalies
        return X

    def test_predict_before_train_raises(self):
        det = IsolationForestDetector()
        with pytest.raises(ModelNotTrainedError):
            det.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X = self._make_data()
        det = IsolationForestDetector(n_estimators=50, contamination=0.05)
        det.train(X)

        preds = det.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {-1, 1}

    def test_score_returns_float_array(self):
        X = self._make_data()
        det = IsolationForestDetector()
        det.train(X)

        scores = det.score(X)
        assert scores.dtype == np.float64
        assert scores.shape == (200,)

    def test_filter_anomalies_returns_subset(self):
        X = self._make_data()
        det = IsolationForestDetector(contamination=0.05)
        det.train(X)

        X_anomaly, scores = det.filter_anomalies(X)
        assert len(X_anomaly) <= 200
        assert len(X_anomaly) > 0
        assert len(scores) == len(X_anomaly)
