"""Analytic sampling witness. No OMC or PhysLab execution."""
import json
from math import cos, lcm, remainder, sin, tau

n = 20
base = n + 1
refined = 10 * n
third = 211
frequency = lcm(base, refined)


def power(t):
    return 1 - cos(tau * remainder(frequency * t, 1.0))


def stored_energy(t):
    return t - sin(tau * remainder(frequency * t, 1.0)) / (tau * frequency)


def sample(intervals):
    values = [power(i / intervals) for i in range(intervals + 1)]
    return {
        "intervals": intervals,
        "sample_peak_W": max(values),
        "trapezoid_J": (sum(values[1:-1]) + (values[0] + values[-1]) / 2) / intervals,
        "exact_accumulator_delta_J": stored_energy(1.0) - stored_energy(0.0),
    }


print(json.dumps({
    "scope": "Analytic sampled signal only. No claim about OMC or a full PhysLab verdict.",
    "model": "P(t) = 1 - cos(2*pi*f*t), 0 <= t <= 1 second",
    "frequency_Hz": frequency,
    "analytic_peak_W": 2.0,
    "analytic_integral_J": 1.0,
    "samples": [sample(intervals) for intervals in (base, refined, third, 100 * frequency)],
}, indent=2))
