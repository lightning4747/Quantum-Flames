"""Unit tests for FNV-1a name hashing (T1.1)."""

import pytest

from backend.core.hash_fn import name_to_seed


def test_same_name_same_seed():
    assert name_to_seed("Alice") == name_to_seed("Alice")


def test_deterministic_across_calls():
    for _ in range(10):
        assert name_to_seed("quantum") == name_to_seed("quantum")


def test_different_names_different_seeds():
    pairs = [
        ("Alice", "Bob"),
        ("Charlie", "Diana"),
        ("Emma", "Frank"),
        ("Grace", "Henry"),
        ("Ivy", "Jack"),
    ]
    for a, b in pairs:
        assert name_to_seed(a) != name_to_seed(b), f"{a!r} and {b!r} collide"


def test_case_insensitive():
    assert name_to_seed("Alice") == name_to_seed("alice")
    assert name_to_seed("alice") == name_to_seed("ALICE")
    assert name_to_seed("Alice") == name_to_seed("ALICE")


def test_whitespace_stripped():
    assert name_to_seed("Alice") == name_to_seed("  Alice  ")
    assert name_to_seed("Alice") == name_to_seed("\tAlice\n")


def test_empty_string_raises():
    with pytest.raises(ValueError, match="alphabetic"):
        name_to_seed("")


def test_whitespace_only_raises():
    with pytest.raises(ValueError, match="alphabetic"):
        name_to_seed("   ")


def test_digits_ignored_or_raises():
    # Names with only digits after stripping alpha → should raise
    with pytest.raises(ValueError):
        name_to_seed("123")


def test_returns_32bit_int():
    seed = name_to_seed("test")
    assert 0 <= seed <= 0xFFFFFFFF


def test_known_fnv1a_vector():
    # FNV-1a of b"a" = 0xe40c292c (well-known test vector)
    assert name_to_seed("a") == 0xe40c292c
