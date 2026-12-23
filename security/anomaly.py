"""
Anomaly Detection Utilities (Enhanced v122)
Statistical, velocity, entropy, residual, correlation, and isolation forest proxy anomaly detection.
"""
import numpy as np
from typing import List, Dict
import math

class AnomalyDetector:
    def __init__(self, threshold_z: float = 3.0):
        self.threshold_z = threshold_z

    def detect_price_anomaly(self, prices: List[float]) -> Dict:
        if len(prices) < 10:
            return {"anomaly": False}
        arr = np.array(prices)
        mean = np.mean(arr[:-1])
        std = np.std(arr[:-1]) + 1e-8
        z = abs(arr[-1] - mean) / std
        return {"anomaly": z > self.threshold_z, "zscore": float(z), "type": "price"}

    def detect_volume_spike(self, volumes: List[float]) -> Dict:
        if len(volumes) < 5:
            return {"anomaly": False}
        recent = np.mean(volumes[-3:])
        baseline = np.mean(volumes[:-3]) + 1e-8
        ratio = recent / baseline
        return {"anomaly": ratio > 4.5, "ratio": float(ratio), "type": "volume"}  # slightly tighter

    def detect_entropy_anomaly(self, series: List[float], window: int = 20) -> Dict:
        if len(series) < window:
            return {"anomaly": False}
        returns = np.diff(series[-window:]) / (np.array(series[-window:-1]) + 1e-8)
        hist, _ = np.histogram(returns, bins=10)
        probs = hist / np.sum(hist) + 1e-8
        entropy = -np.sum(probs * np.log2(probs))
        return {"anomaly": entropy > 3.5 or entropy < 1.0, "entropy": float(entropy), "type": "entropy"}

    def detect_residual_anomaly(self, prices: List[float], window: int = 20) -> Dict:
        if len(prices) < window:
            return {"anomaly": False}
        arr = np.array(prices[-window:])
        x = np.arange(len(arr))
        coeffs = np.polyfit(x, arr, 1)
        trend = np.polyval(coeffs, x)
        residuals = arr - trend
        std_res = np.std(residuals) + 1e-8
        z_res = abs(residuals[-1]) / std_res
        return {"anomaly": z_res > 2.5, "zscore": float(z_res), "type": "residual"}

    def detect_correlation_anomaly(self, series_a: List[float], series_b: List[float], window: int = 15) -> Dict:
        if len(series_a) < window or len(series_b) < window:
            return {"anomaly": False}
        a = np.array(series_a[-window:])
        b = np.array(series_b[-window:])
        corr = np.corrcoef(a, b)[0, 1]
        return {"anomaly": abs(corr) < 0.25, "corr": float(corr), "type": "correlation"}  # tighter threshold

    def detect_isolation_forest_proxy(self, features: List[List[float]]) -> Dict:
        """Simple isolation proxy via distance from mean in feature space."""
        if len(features) < 5:
            return {"anomaly": False}
        arr = np.array(features)
        mean = np.mean(arr, axis=0)
        dists = np.linalg.norm(arr - mean, axis=1)
        thresh = np.mean(dists) + 2 * np.std(dists)
        return {"anomaly": dists[-1] > thresh, "dist": float(dists[-1]), "type": "isolation_proxy"}
