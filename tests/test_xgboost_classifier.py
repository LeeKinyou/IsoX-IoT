import numpy as np
import pandas as pd
import pytest

from isox_iot.cloud.xgboost_classifier import XGBoostAttackClassifier
from isox_iot.exceptions import ModelNotTrainedError


class TestXGBoostAttackClassifier:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        y = rng.choice([0, 1, 2], size=n)
        return X, y

    def test_predict_before_train_raises(self):
        clf = XGBoostAttackClassifier()
        with pytest.raises(ModelNotTrainedError):
            clf.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        preds = clf.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {0, 1, 2}

    def test_predict_proba(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        proba = clf.predict_proba(X)
        assert proba.shape == (200, 3)
        assert np.allclose(proba.sum(axis=1), 1.0, atol=1e-5)

    def test_feature_importance(self):
        X, y = self._make_data()
        clf = XGBoostAttackClassifier(params={"n_estimators": 10, "max_depth": 3})
        clf.train(X, y)

        importance = clf.get_feature_importance(["f0", "f1", "f2", "f3"])
        assert isinstance(importance, pd.Series)
        assert len(importance) == 4
        assert importance.sum() > 0

    def test_train_with_early_stopping(self):
        X, y = self._make_data(n=400)
        X_train, X_val = X[:300], X[300:]
        y_train, y_val = y[:300], y[300:]

        clf = XGBoostAttackClassifier(
            params={"n_estimators": 100, "max_depth": 3, "learning_rate": 0.1}
        )
        clf.train(X_train, y_train, X_val=X_val, y_val=y_val)

        preds = clf.predict(X_val)
        assert preds.shape == (100,)
