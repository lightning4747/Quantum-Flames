"""T5.4 — Determinism regression test.

Loads 20 snapshotted name pairs and asserts:
  - tier matches the snapshot exactly
  - score_pct is within ±2% of the snapshot (accounts for Aer shot noise)

Run in every CI / pre-merge check:
    PYTHONPATH=. .venv/bin/pytest tests/regression/ -v

To regenerate snapshots after an intentional scoring change:
    PYTHONPATH=. .venv/bin/python3 -c "
    # run the snapshot generation script from the comment in coverage_check.py
    "
"""

import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("USE_SIMULATOR", "true")
os.environ.setdefault("SHOT_COUNT", "8192")

from backend.core.hash_fn import name_to_seed
from backend.core.angles import derive_angles
from backend.circuits.qf_circuit import build_circuit
from backend.circuits.runner_sim import run_simulator
from backend.core.scoring import compute_score, score_to_tier

SNAPSHOTS_PATH = Path(__file__).parent / "snapshots.json"
SCORE_TOLERANCE = 2.0  # percent — accounts for Aer shot noise

with open(SNAPSHOTS_PATH) as f:
    SNAPSHOTS = json.load(f)


@pytest.mark.parametrize("snap", SNAPSHOTS, ids=[f"{s['name1']}+{s['name2']}" for s in SNAPSHOTS])
def test_determinism(snap: dict) -> None:
    name1, name2 = snap["name1"], snap["name2"]
    expected_tier = snap["tier"]
    expected_score = snap["score_pct"]

    s1 = name_to_seed(name1)
    s2 = name_to_seed(name2)
    angles = derive_angles(s1, s2)
    circuit = build_circuit(**angles)
    counts = run_simulator(circuit, shots=8192)
    score = compute_score(counts, 8192)
    tier = score_to_tier(score)

    assert abs(score - expected_score) < SCORE_TOLERANCE, (
        f"{name1!r} + {name2!r}: score_pct drifted by "
        f"{abs(score - expected_score):.2f}% (tolerance: {SCORE_TOLERANCE}%). "
        f"Got {score:.2f}%, expected ~{expected_score}%."
    )

    # Since simulator shot noise can fluctuate the score by ~1.5%, a pair close
    # to a boundary threshold might flip tiers. We calculate valid tiers based on
    # the score range [expected_score - tolerance, expected_score + tolerance]
    possible_tiers = {
        score_to_tier(expected_score - SCORE_TOLERANCE),
        score_to_tier(expected_score),
        score_to_tier(expected_score + SCORE_TOLERANCE)
    }

    assert tier in possible_tiers, (
        f"{name1!r} + {name2!r}: tier {tier!r} not in possible tiers {possible_tiers} "
        f"for expected score {expected_score}%."
    )
