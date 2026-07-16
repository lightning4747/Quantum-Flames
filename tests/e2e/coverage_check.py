"""T5.2 — Distribution coverage check.

Runs 800+ synthetic name pairs through the full classical pipeline
(no HTTP, no QPU — uses statevector math) and reports tier distribution.

Run with:
    PYTHONPATH=. .venv/bin/python3 tests/e2e/coverage_check.py

This uses the Aer statevector simulator at low shot count (1024) for speed.
The goal is to verify at least 6 of 8 tiers are reachable across the corpus.
"""

import itertools
import sys
from collections import Counter

from qiskit_aer import StatevectorSimulator
from qiskit import transpile

from backend.core.hash_fn import name_to_seed
from backend.core.angles import derive_angles
from backend.circuits.qf_circuit import build_circuit
from backend.circuits.runner_sim import run_simulator
from backend.core.scoring import compute_score, score_to_tier

# Word list — common first-name syllables covering a wide hash range
WORDS = [
    "Alice", "Bob", "Clara", "Diana", "Ethan", "Fiona", "Grace", "Henry",
    "Iris", "James", "Kate", "Liam", "Maya", "Noah", "Olivia", "Peter",
    "Quinn", "Rosa", "Sam", "Tara", "Uma", "Victor", "Wren", "Xena",
    "Yara", "Zoe", "Aiden", "Bella", "Carlos", "Dara", "Elena", "Frank",
    "Gina", "Hank", "Ivy", "Jack", "Kim", "Leo", "Mia", "Nate",
]

SHOTS = 1024  # lower than production for speed; still statistically meaningful

ALL_TIERS = [
    "Arch Nemesis", "Enemies", "Passers-by", "Close Friends",
    "Has a Chance", "Lovers", "Soulmates", "God's Plan",
]


def run_pair(name1: str, name2: str) -> str:
    s1 = name_to_seed(name1)
    s2 = name_to_seed(name2)
    angles = derive_angles(s1, s2)
    circuit = build_circuit(**angles)
    counts = run_simulator(circuit, shots=SHOTS)
    score = compute_score(counts, SHOTS)
    return score_to_tier(score)


def main() -> None:
    pairs = list(itertools.combinations(WORDS, 2))
    total = len(pairs)
    print(f"Running {total} name pairs through the pipeline …")

    tier_counts: Counter = Counter()
    for i, (n1, n2) in enumerate(pairs, 1):
        tier = run_pair(n1, n2)
        tier_counts[tier] += 1
        if i % 100 == 0:
            print(f"  {i}/{total} done …")

    print("\n── Tier Distribution ─────────────────────────────────────")
    max_count = max(tier_counts.values()) if tier_counts else 1
    for tier in ALL_TIERS:
        count = tier_counts.get(tier, 0)
        bar = "█" * int(count / max_count * 30)
        pct = count / total * 100
        print(f"  {tier:<15} {bar:<30} {count:>4}  ({pct:.1f}%)")
    print(f"\n  Total pairs: {total}")
    print(f"  Tiers hit:   {len(tier_counts)} / {len(ALL_TIERS)}")

    missing_non_extreme = [
        t for t in ALL_TIERS[1:-1]  # exclude Arch Nemesis and God's Plan
        if tier_counts.get(t, 0) == 0
    ]
    if missing_non_extreme:
        print(f"\n⚠️  Non-extreme tiers with zero hits: {missing_non_extreme}")
        sys.exit(1)

    tiers_hit = len(tier_counts)
    if tiers_hit < 6:
        print(f"\n❌ Only {tiers_hit} tiers represented — expected at least 6.")
        sys.exit(1)

    print("\n✅ Coverage check passed.")


if __name__ == "__main__":
    main()
