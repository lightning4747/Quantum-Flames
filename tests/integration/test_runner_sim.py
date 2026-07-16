"""Integration tests for the Aer simulator runner (T2.2).

These tests actually run the quantum circuit on the local simulator.
Requires qiskit-aer to be installed.
"""

import math

import pytest

from backend.circuits.qf_circuit import build_circuit
from backend.circuits.runner_sim import run_simulator

SHOTS = 8192
TOLERANCE = 0.05  # allow 5% relative deviation from expected


def test_zero_angles_gives_all_00():
    """With all angles = 0, both qubits stay in |0>, so all shots should be '00'."""
    circuit = build_circuit(0.0, 0.0, 0.0, 0.0)
    counts = run_simulator(circuit, shots=SHOTS)
    total = sum(counts.values())
    p_00 = counts.get("00", 0) / total
    assert p_00 > 0.99, f"Expected ~all '00' but got P('00')={p_00:.3f}"


def test_half_pi_angles_give_mixed_distribution():
    """With theta1=theta2=pi/2, both qubits are in superposition — expect spread."""
    circuit = build_circuit(math.pi / 2, math.pi / 2, math.pi / 4, math.pi / 4)
    counts = run_simulator(circuit, shots=SHOTS)
    total = sum(counts.values())
    # With superposition, no single outcome should dominate (>95%)
    for bits, count in counts.items():
        assert count / total < 0.95, f"State '{bits}' dominates with {count/total:.2%}"


def test_returns_dict_of_bitstrings():
    circuit = build_circuit(1.0, 1.0, 0.5, 0.5)
    counts = run_simulator(circuit, shots=SHOTS)
    assert isinstance(counts, dict)
    for key in counts:
        assert all(c in "01" for c in key), f"Non-bitstring key: {key!r}"


def test_total_shots_match():
    circuit = build_circuit(0.5, 0.5, 0.5, 0.5)
    counts = run_simulator(circuit, shots=SHOTS)
    assert sum(counts.values()) == SHOTS


def test_near_deterministic_distribution():
    """Same circuit run twice → distributions should be very similar."""
    circuit = build_circuit(1.2, 0.8, 0.4, 1.6)
    counts1 = run_simulator(circuit, shots=SHOTS)
    counts2 = run_simulator(circuit, shots=SHOTS)
    all_keys = set(counts1) | set(counts2)
    for key in all_keys:
        p1 = counts1.get(key, 0) / SHOTS
        p2 = counts2.get(key, 0) / SHOTS
        assert abs(p1 - p2) < TOLERANCE, (
            f"Distribution mismatch for '{key}': {p1:.3f} vs {p2:.3f}"
        )
