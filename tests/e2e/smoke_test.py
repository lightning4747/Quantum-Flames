"""T5.1 — Local integration smoke test.

Submits 10 fixed name pairs to the running backend twice each and asserts
the tier is identical on both calls. Run this with the backend live:

    PYTHONPATH=. .venv/bin/uvicorn backend.main:app --port 8000 &
    PYTHONPATH=. .venv/bin/python3 tests/e2e/smoke_test.py
"""

import sys
import time

import httpx

BASE_URL = "http://localhost:8000"

PAIRS = [
    ("Alice", "Bob"),
    ("Eleanor", "Theodore"),
    ("Sophia", "James"),
    ("Luna", "Orion"),
    ("Maya", "Rohan"),
    ("Priya", "Arjun"),
    ("Clara", "Felix"),
    ("Violet", "Hugo"),
    ("Aurora", "Leo"),
    ("Nina", "Marco"),
]


def query(name1: str, name2: str) -> dict:
    r = httpx.post(f"{BASE_URL}/flames", json={"name1": name1, "name2": name2}, timeout=360)
    r.raise_for_status()
    return r.json()


def main() -> None:
    print(f"{'Name 1':<12} {'Name 2':<12} {'Tier':<15} {'Score':>7}  {'Consistent'}")
    print("-" * 65)

    failures = 0
    for name1, name2 in PAIRS:
        r1 = query(name1, name2)
        time.sleep(0.2)
        r2 = query(name1, name2)

        consistent = r1["tier"] == r2["tier"]
        if not consistent:
            failures += 1

        mark = "✅" if consistent else "❌"
        print(
            f"{name1:<12} {name2:<12} {r1['tier']:<15} {r1['score_pct']:>6.1f}%  {mark}"
        )
        if not consistent:
            print(f"  !! MISMATCH: run1={r1['tier']} run2={r2['tier']}")

    print("-" * 65)
    if failures:
        print(f"FAILED: {failures} pair(s) produced inconsistent tiers.")
        sys.exit(1)
    else:
        print(f"All {len(PAIRS)} pairs are deterministic. ✅")


if __name__ == "__main__":
    main()
