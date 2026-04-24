"""
kpis/anomaly_detector.py — Z-score anomaly detection on KPI time series.
"""
import pandas as pd
import numpy as np
from dataclasses import dataclass
from typing import Optional
import os

Z_THRESHOLD = float(os.getenv("ANOMALY_Z_THRESHOLD", 2.5))
ROLLING_WINDOW = 14  # days


@dataclass
class Anomaly:
    date: str
    metric: str
    value: float
    expected: float
    z_score: float
    direction: str  # 'spike' or 'drop'


def detect_anomalies(series: pd.Series, metric_name: str, window: int = ROLLING_WINDOW,
                     threshold: float = Z_THRESHOLD) -> list[Anomaly]:
    """
    Detect anomalies in a daily time series using rolling Z-score.

    Args:
        series: pd.Series with DatetimeIndex and numeric values
        metric_name: Label for the metric (e.g., 'daily_revenue')
        window: Rolling window in days
        threshold: Z-score threshold for flagging anomalies

    Returns:
        List of Anomaly objects
    """
    rolling_mean = series.rolling(window=window, min_periods=3).mean()
    rolling_std = series.rolling(window=window, min_periods=3).std()

    z_scores = (series - rolling_mean) / rolling_std.replace(0, np.nan)

    anomalies = []
    for date, z in z_scores.items():
        if pd.isna(z) or abs(z) <= threshold:
            continue
        anomalies.append(Anomaly(
            date=str(date.date()) if hasattr(date, 'date') else str(date),
            metric=metric_name,
            value=round(float(series[date]), 2),
            expected=round(float(rolling_mean[date]), 2),
            z_score=round(float(z), 3),
            direction='spike' if z > 0 else 'drop'
        ))
    return anomalies


def run_all_anomaly_checks(df: pd.DataFrame) -> list[Anomaly]:
    """Run anomaly detection across all KPI columns."""
    all_anomalies = []
    kpi_columns = ['daily_revenue', 'order_count', 'basket_size', 'churn_rate']
    for col in kpi_columns:
        if col in df.columns:
            series = df.set_index('date')[col] if 'date' in df.columns else df[col]
            anomalies = detect_anomalies(series, metric_name=col)
            all_anomalies.extend(anomalies)
    return sorted(all_anomalies, key=lambda a: abs(a.z_score), reverse=True)
