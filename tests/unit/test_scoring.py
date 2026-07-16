"""Unit tests for scoring formula and tier lookup (T1.3)."""

import pytest

from backend.core.scoring import compute_score, score_to_tier


# ---------------------------------------------------------------------------
# compute_score
# ---------------------------------------------------------------------------

def test_all_11_gives_100pct():
    counts = {"11": 8192}
    score = compute_score(counts, shots=8192)
    assert abs(score - 100.0) < 0.01


def test_all_00_gives_85pct():
    # P("00")=1 → score_raw=0.7 → score_pct=(0.7+1)/2*100=85%
    counts = {"00": 8192}
    score = compute_score(counts, shots=8192)
    assert abs(score - 85.0) < 0.01


def test_all_01_gives_4pct():
    # P("01")=1 → score_raw=-0.92 → score_pct=(-0.92+1)/2*100=4%
    counts = {"01": 8192}
    score = compute_score(counts, shots=8192)
    assert abs(score - 4.0) < 0.01


def test_all_10_gives_4pct():
    counts = {"10": 8192}
    score = compute_score(counts, shots=8192)
    assert abs(score - 4.0) < 0.01


def test_missing_keys_default_to_zero():
    # Should not raise KeyError
    score = compute_score({"11": 4096}, shots=8192)
    # P("11")=0.5, rest=0 → score_raw=0.5 → score_pct=75%
    assert abs(score - 75.0) < 0.01


def test_empty_counts():
    # All zero → score_pct=50%
    score = compute_score({}, shots=8192)
    assert abs(score - 50.0) < 0.01


def test_score_in_valid_range():
    for counts in [
        {"00": 8192},
        {"01": 8192},
        {"10": 8192},
        {"11": 8192},
        {"00": 2048, "01": 2048, "10": 2048, "11": 2048},
    ]:
        score = compute_score(counts, shots=8192)
        assert 0.0 <= score <= 100.0, f"Score out of range: {score}"


# ---------------------------------------------------------------------------
# score_to_tier
# ---------------------------------------------------------------------------

_TIERS = [
    (0.0, "Arch Nemesis"),
    (2.0, "Arch Nemesis"),
    (3.99, "Arch Nemesis"),
    (4.0, "Enemies"),
    (12.0, "Enemies"),
    (19.99, "Enemies"),
    (20.0, "Passers-by"),
    (35.0, "Passers-by"),
    (49.99, "Passers-by"),
    (50.0, "Close Friends"),
    (65.0, "Close Friends"),
    (79.99, "Close Friends"),
    (80.0, "Has a Chance"),
    (85.0, "Has a Chance"),
    (89.99, "Has a Chance"),
    (90.0, "Lovers"),
    (92.0, "Lovers"),
    (94.99, "Lovers"),
    (95.0, "Soulmates"),
    (97.0, "Soulmates"),
    (98.99, "Soulmates"),
    (99.0, "God's Plan"),
    (99.9, "God's Plan"),
    (100.0, "God's Plan"),
]


@pytest.mark.parametrize("score,expected", _TIERS)
def test_tier_boundaries(score: float, expected: str):
    assert score_to_tier(score) == expected


def test_tier_from_full_pipeline():
    # A score we know maps to "Close Friends"
    counts = {"11": 4096, "00": 4096}
    score = compute_score(counts, shots=8192)
    # P("11")=0.5, P("00")=0.5 → raw=(0.5+0.35)=0.85 → pct=92.5%... wait
    # Actually: raw = 0.5*1.0 + 0.5*0.7 = 0.5+0.35=0.85 → pct=(0.85+1)/2*100=92.5%
    tier = score_to_tier(score)
    assert tier == "Lovers"
