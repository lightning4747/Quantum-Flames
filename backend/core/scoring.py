"""Scoring formula and tier lookup.

Converts raw shot counts from the quantum circuit into a 0-100% score,
then maps that score to one of 8 relationship tier labels.
"""

# Disagreement weight = 0.92 (not 0.98).
# This makes the theoretical score floor ~4%, so Arch Nemesis (<4%) is
# only reachable via QPU hardware noise — intentional thematic choice.
_W_AGREE_STRONG = 1.0    # P("11") — both excited: strong agreement
_W_AGREE_WEAK = 0.7      # P("00") — both ground: weak agreement
_W_DISAGREE = -0.92      # P("01") and P("10") — disagreement

# Tier thresholds — half-open intervals [low, high)
# Confirmed: [0, 4) is theoretically unreachable without hardware noise.
_TIERS: list[tuple[float, float, str]] = [
    (0.0, 4.0, "Arch Nemesis"),
    (4.0, 20.0, "Enemies"),
    (20.0, 50.0, "Passers-by"),
    (50.0, 80.0, "Close Friends"),
    (80.0, 90.0, "Has a Chance"),
    (90.0, 95.0, "Lovers"),
    (95.0, 99.0, "Soulmates"),
    (99.0, 101.0, "God's Plan"),   # upper bound 101 so 100% lands here
]


def compute_score(counts: dict[str, int], shots: int) -> float:
    """Compute a 0-100% compatibility score from measurement counts.

    Formula:
        score_raw = P("11")*1.0 + P("00")*0.7 + P("01")*(-0.92) + P("10")*(-0.92)
        score_pct = (score_raw + 1) / 2 * 100

    Args:
        counts: Bitstring → count dict (missing keys treated as 0).
        shots:  Total number of shots fired.

    Returns:
        score_pct in the range approximately [4.0, 100.0].
    """
    p = {k: counts.get(k, 0) / shots for k in ("00", "01", "10", "11")}
    score_raw = (
        p["11"] * _W_AGREE_STRONG
        + p["00"] * _W_AGREE_WEAK
        + p["01"] * _W_DISAGREE
        + p["10"] * _W_DISAGREE
    )
    return (score_raw + 1) / 2 * 100


def score_to_tier(score_pct: float) -> str:
    """Map a score percentage to a relationship tier label.

    Uses half-open intervals [low, high) for unambiguous boundary handling.

    Args:
        score_pct: A float, nominally in [0, 100].

    Returns:
        One of the 8 tier label strings.
    """
    for low, high, label in _TIERS:
        if low <= score_pct < high:
            return label
    # Fallback for any floating-point value exactly at 100.0 or above
    return "God's Plan"
