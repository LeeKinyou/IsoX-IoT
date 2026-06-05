import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_data():
    """Generate sample data for testing."""
    rng = np.random.RandomState(42)
    n = 200
    X = pd.DataFrame(
        {
            "packet_length": rng.uniform(20, 1500, n),
            "hop_count": rng.randint(1, 10, n),
            "energy_remaining": rng.uniform(0, 1, n),
            "rssi": rng.uniform(-100, 0, n),
        }
    )
    y = pd.Series(rng.choice(["Normal", "Blackhole", "Grayhole", "Flooding"], size=n, p=[0.7, 0.1, 0.1, 0.1]))
    return X, y


@pytest.fixture
def tmp_csv(tmp_path):
    """Create a temporary CSV file factory."""
    def _make_csv(df: pd.DataFrame, name: str = "test.csv") -> str:
        csv_path = tmp_path / name
        df.to_csv(csv_path, index=False)
        return str(csv_path)
    return _make_csv
