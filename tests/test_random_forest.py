import numpy as np
import pandas as pd
import pytest

from isox_iot.cloud.random_forest import RandomForestAttackClassifier
from isox_iot.exceptions import ModelNotTrainedError


class TestRandomForestAttackClassifier:
    def _make_data(self, n=200):
        rng = np.random.RandomState(42)
        X = rng.randn(n, 4)
        y = rng.choice([0, 1, 2], size=n)
        return X, y

    def test_predict_before_train_raises(self):
        clf = RandomForestAttackClassifier()
        with pytest.raises(ModelNotTrainedError):
            clf.predict(np.array([[1, 2, 3, 4]]))

    def test_train_and_predict(self):
        X, y = self._make_data()
        clf = RandomForestAttackClassifier(n_estimators=50)
        clf.train(X, y)

        preds = clf.predict(X)
        assert preds.shape == (200,)
        assert set(np.unique(preds)) <= {0, 1, 2}

    def test_feature_importance(self):
        X, y = self._make_data()
        clf = RandomForestAttackClassifier(n_estimators=50)
        clf.train(X, y)

        importance = clf.get_feature_importance(["f0", "f1", "f2", "f3"])
        assert isinstance(importance, pd.Series)
        assert len(importance) == 4
