class IsoXError(Exception):
    """Base exception for IsoX-IoT."""
    pass


class DatasetLoadError(IsoXError):
    """Failed to load dataset."""
    pass


class ModelNotTrainedError(IsoXError):
    """Model has not been trained yet."""
    pass


class PredictionError(IsoXError):
    """Prediction failed."""
    pass
