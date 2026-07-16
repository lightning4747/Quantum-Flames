"""Unit tests for gate angle derivation (T1.2)."""

import math

import pytest

from backend.core.angles import derive_angles


def test_all_angles_in_range():
    angles = derive_angles(12345, 67890)
    two_pi = 2 * math.pi
    for key, val in angles.items():
        assert 0 <= val < two_pi, f"{key} = {val} out of [0, 2π)"


def test_deterministic():
    a1 = derive_angles(111, 222)
    a2 = derive_angles(111, 222)
    assert a1 == a2


def test_theta1_depends_only_on_seed1():
    angles_a = derive_angles(500, 100)
    angles_b = derive_angles(500, 999)
    assert angles_a["theta1"] == angles_b["theta1"]


def test_theta2_depends_only_on_seed2():
    angles_a = derive_angles(100, 500)
    angles_b = derive_angles(999, 500)
    assert angles_a["theta2"] == angles_b["theta2"]


def test_phi1_is_symmetric():
    # XOR is commutative: seed1^seed2 == seed2^seed1
    a = derive_angles(1234, 5678)
    b = derive_angles(5678, 1234)
    assert a["phi1"] == b["phi1"]


def test_phi2_is_symmetric():
    # Product is commutative: seed1*seed2 == seed2*seed1
    a = derive_angles(1234, 5678)
    b = derive_angles(5678, 1234)
    assert a["phi2"] == b["phi2"]


def test_returns_four_keys():
    angles = derive_angles(0, 1)
    assert set(angles.keys()) == {"theta1", "theta2", "phi1", "phi2"}


def test_zero_seeds_give_zero_angles():
    angles = derive_angles(0, 0)
    for val in angles.values():
        assert val == 0.0


def test_large_seeds_stay_in_range():
    big = 0xFFFFFFFF
    angles = derive_angles(big, big)
    two_pi = 2 * math.pi
    for val in angles.values():
        assert 0 <= val < two_pi
