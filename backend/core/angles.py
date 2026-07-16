"""Gate angle derivation from name seeds.

Converts two integer seeds into four gate angles (in radians) for the
quantum circuit.  Uses XOR and product combination functions — these
scramble the pair rather than measuring their similarity.
"""

import math

_DEG_TO_RAD = math.pi / 180


def derive_angles(seed1: int, seed2: int) -> dict[str, float]:
    """Derive four gate angles from two name seeds.

    Combination functions used:
    - theta1: seed1's own rotation (mod 360)
    - theta2: seed2's own rotation (mod 360)
    - phi1:   XOR of seeds (mod 360) — symmetric, entangling
    - phi2:   product of seeds (mod 360) — commutative, entangling

    All angles are in radians in the range [0, 2π).

    Args:
        seed1: FNV-1a seed for name1.
        seed2: FNV-1a seed for name2.

    Returns:
        dict with keys theta1, theta2, phi1, phi2 (all floats, radians).
    """
    return {
        "theta1": (seed1 % 360) * _DEG_TO_RAD,
        "theta2": (seed2 % 360) * _DEG_TO_RAD,
        "phi1": ((seed1 ^ seed2) % 360) * _DEG_TO_RAD,
        "phi2": ((seed1 * seed2) % 360) * _DEG_TO_RAD,
    }
