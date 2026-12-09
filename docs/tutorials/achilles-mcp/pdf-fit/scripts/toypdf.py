"""The toy PDF, shared by every step: x u_v(x) = A x^a (1-x)^b, A fixed by the sum rule
integral_0^1 u_v dx = N, so A = N / B(a, b+1)."""
import numpy as np
from scipy.special import beta


def norm(a, b, n_val):
    return n_val / beta(a, b + 1.0)


def xuv(x, a, b, n_val):
    return norm(a, b, n_val) * x ** a * (1.0 - x) ** b
