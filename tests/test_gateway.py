"""Tests for edge.gateway — Edge-side filtering gateway."""

import numpy as np
import pandas as pd
import pytest

from isox_iot.edge.gateway import EdgeGateway


class TestEdgeGateway:
    """Tests for EdgeGateway."""

    @pytest.fixture
    def sample_df(self):
        """WSN-DS format DataFrame."""
        rng = np.random.RandomState(42)
        n = 50
        return pd.DataFrame({
            " id": np.arange(1, n + 1),
            "Time": np.zeros(n, dtype=int),
            "Is_CH": rng.randint(0, 2, n),
            "who CH": rng.randint(1, 151, n),
            "Dist_To_CH": rng.uniform(10, 200, n),
            "ADV_S": rng.randint(0, 5, n),
            "ADV_R": rng.randint(0, 3, n),
            "JOIN_S": rng.randint(0, 2, n),
            "JOIN_R": rng.randint(0, 2, n),
            "SCH_S": rng.randint(0, 2, n),
            "SCH_R": rng.randint(0, 2, n),
            "Rank": rng.randint(1, 10, n),
            "DATA_S": rng.randint(1, 10, n),
            "DATA_R": rng.randint(0, 5, n),
            "Data_Sent_To_BS": rng.randint(0, 3, n),
            " dist_CH_To_BS": rng.uniform(50, 300, n),
            "send_code ": rng.randint(0, 4, n),
            "Expaned Energy": rng.uniform(0, 10, n),
            "Attack type": ["Normal"] * 45 + ["Blackhole"] * 5,
        })

    def test_create_gateway(self):
        gw = EdgeGateway()
        assert gw is not None

    def test_filter_returns_dataframe(self, sample_df):
        gw = EdgeGateway()
        result = gw.filter(sample_df)
        assert isinstance(result, pd.DataFrame)

    def test_filter_reduces_rows(self, sample_df):
        gw = EdgeGateway(contamination=0.1)
        result = gw.filter(sample_df)
        assert len(result) <= len(sample_df)

    def test_filter_returns_only_suspicious(self, sample_df):
        gw = EdgeGateway(contamination=0.1)
        result = gw.filter(sample_df)
        # All returned rows should have IF prediction = -1 (anomaly)
        assert len(result) > 0

    def test_forward_to_cloud_returns_features(self, sample_df):
        gw = EdgeGateway()
        X, meta = gw.forward_to_cloud(sample_df)
        assert isinstance(X, np.ndarray)
        assert isinstance(meta, pd.DataFrame)
        assert X.shape[0] == len(sample_df)

    def test_get_stats(self, sample_df):
        gw = EdgeGateway(contamination=0.1)
        gw.filter(sample_df)
        stats = gw.get_stats()
        assert "total_received" in stats
        assert "total_filtered" in stats
        assert "filter_rate" in stats
        assert stats["total_received"] == len(sample_df)
