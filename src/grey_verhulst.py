"""Stage 1: grey Verhulst model (Dong et al. 2026, Eq. 13-26).

Independent implementation from the paper's Table 2 data only.
Depends only on NumPy. Formula references follow the paper's equation numbers.
"""

from __future__ import annotations

import numpy as np


def inverse_ago(R: np.ndarray) -> np.ndarray:
    """Inverse 1-AGO (first differences) of the observed reliability sequence.

    The paper sets x^(1)(tau_k) = R(t_k). With unit-spaced tau (tau_k = k), the
    inverse of Eq. 15 is x^(0)(tau_1) = x^(1)(tau_1) and, for k >= 2,
    x^(0)(tau_k) = x^(1)(tau_k) - x^(1)(tau_{k-1}).
    """
    x0 = np.empty_like(R, dtype=float)
    x0[0] = R[0]
    if R.size > 1:
        x0[1:] = np.diff(R)
    return x0


def background_values(x1: np.ndarray) -> np.ndarray:
    """Background values z^(1)(tau_k), Eq. 16."""
    return (x1[:-1] + x1[1:]) / 2.0


def estimate_beta(x0: np.ndarray, z: np.ndarray) -> tuple[float, float]:
    """Estimate (beta1, beta2) via LSE, Eq. 21-23.

    Eq. 21:  x^(0)(tau_k) + beta1 * z^(1)(tau_k) = beta2 * [z^(1)(tau_k)]^2
    Rearranged for k = 2..n as B2 * [beta1, beta2]^T = Y2 with
    B2 rows [-z, z^2], Y2 = x^(0)(tau_k).
    """
    B2 = np.column_stack((-z, z**2))
    Y2 = x0[1:]
    beta, *_ = np.linalg.lstsq(B2, Y2, rcond=None)
    return float(beta[0]), float(beta[1])


def time_response(beta1: float, beta2: float, x0_first: float, tau: np.ndarray) -> np.ndarray:
    """Time response function, Eq. 24.

    tau is the failure-number index; tau_k = k, so the exponent uses tau - tau[0].
    """
    exponent = beta1 * (tau - tau[0])
    numerator = beta1 * x0_first
    denominator = beta2 * x0_first + (beta1 - beta2 * x0_first) * np.exp(exponent)
    return numerator / denominator


def fit(R: np.ndarray) -> dict:
    """Fit the grey Verhulst model to observed reliability R(t_k)."""
    tau = np.arange(1, R.size + 1, dtype=float)
    x0 = inverse_ago(R)
    z = background_values(R)
    beta1, beta2 = estimate_beta(x0, z)
    fitted = time_response(beta1, beta2, x0[0], tau)
    return {
        "tau": tau,
        "x0": x0,
        "z": z,
        "beta1": beta1,
        "beta2": beta2,
        "fitted": fitted,
    }


def delta_k(fitted: np.ndarray, R: np.ndarray) -> np.ndarray:
    """Fitting error Delta_k (%), Eq. 26."""
    return np.abs(fitted - R) / R * 100.0


def are(delta: np.ndarray) -> float:
    """Average relative error, Eq. 25."""
    return float(np.mean(delta))


def predict_until_target(
    beta1: float, beta2: float, x0_first: float, target: float, max_steps: int = 200
) -> tuple[np.ndarray, np.ndarray, int]:
    """Predict x^(1)(tau_{n+1}), ... until x^(1)(tau_{n+m-1}) < target <= x^(1)(tau_{n+m}).

    Returns (tau_values, predicted_values, m). tau_values includes the future indices
    tau_{n+1} ... tau_{n+m} (inclusive), and predicted_values the corresponding
    reliability predictions.
    """
    n = 5  # fixed by the paper's Table 2 (five observations)
    tau = np.arange(1, n + max_steps + 1, dtype=float)
    values = time_response(beta1, beta2, x0_first, tau)
    future_idx = np.where(values[n:] >= target)[0]
    if future_idx.size == 0:
        raise RuntimeError("target not reached within max_steps")
    m = int(future_idx[0]) + 1
    return tau[n : n + m], values[n : n + m], m
