import numpy as np
import pandas as pd
import pytest

from isox_iot.data.preprocessor import DataPreprocessor


class TestDataPreprocessor:
    def test_fit_transform_returns_scaled_data(self):
        X = pd.DataFrame({"a": [1, 2, 3, 4, 5], "b": [10, 20, 30, 40, 50]})
        y = pd.Series(["Normal", "Normal", "Attack", "Attack", "Normal"])

        pp = DataPreprocessor()
        X_scaled, y_encoded = pp.fit_transform(X, y)

        assert X_scaled.shape == X.shape
        assert y_encoded.dtype in (np.int64, np.int32)
        assert set(y_encoded) == {0, 1}

    def test_transform_uses_fitted_scaler(self):
        X_train = pd.DataFrame({"a": [1, 2, 3], "b": [10, 20, 30]})
        y_train = pd.Series(["A", "B", "A"])
        X_test = pd.DataFrame({"a": [2], "b": [20]})

        pp = DataPreprocessor()
        pp.fit_transform(X_train, y_train)
        X_test_scaled = pp.transform(X_test)

        assert X_test_scaled.shape == (1, 2)

    def test_transform_before_fit_raises(self):
        pp = DataPreprocessor()
        with pytest.raises(Exception):
            pp.transform(pd.DataFrame({"a": [1]}))

    def test_label_classes_stored(self):
        X = pd.DataFrame({"a": [1, 2, 3]})
        y = pd.Series(["Normal", "Blackhole", "Flooding"])
        pp = DataPreprocessor()
        pp.fit_transform(X, y)
        assert list(pp.label_encoder.classes_) == ["Blackhole", "Flooding", "Normal"]

    def test_fit_transform_handles_missing_values(self):
        X = pd.DataFrame({"a": [1, np.nan, 3, 4, 5], "b": [10, 20, np.nan, 40, 50]})
        y = pd.Series(["Normal", "Normal", "Attack", "Attack", "Normal"])

        pp = DataPreprocessor()
        X_scaled, y_encoded = pp.fit_transform(X, y)

        assert X_scaled.shape == (5, 2)
        assert not np.any(np.isnan(X_scaled))

    def test_transform_handles_missing_values(self):
        X_train = pd.DataFrame({"a": [1, 2, 3], "b": [10, 20, 30]})
        y_train = pd.Series(["A", "B", "A"])
        X_test = pd.DataFrame({"a": [np.nan], "b": [20]})

        pp = DataPreprocessor()
        pp.fit_transform(X_train, y_train)
        X_test_scaled = pp.transform(X_test)

        assert X_test_scaled.shape == (1, 2)
        assert not np.any(np.isnan(X_test_scaled))

    def test_transform_y_encodes_labels(self):
        X_train = pd.DataFrame({"a": [1, 2, 3], "b": [10, 20, 30]})
        y_train = pd.Series(["Normal", "Attack", "Normal"])
        y_test = pd.Series(["Attack", "Normal"])

        pp = DataPreprocessor()
        pp.fit_transform(X_train, y_train)
        y_test_encoded = pp.transform_y(y_test)

        assert y_test_encoded.shape == (2,)
        assert y_test_encoded.dtype in (np.int64, np.int32)
        # "Attack" was seen second in sorted order during fit -> index 0, "Normal" -> index 1
        assert set(y_test_encoded) <= {0, 1}

    def test_transform_y_before_fit_raises(self):
        pp = DataPreprocessor()
        with pytest.raises(Exception):
            pp.transform_y(pd.Series(["A"]))
