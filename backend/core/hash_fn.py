"""FNV-1a (32-bit) name hashing.

Converts a name string into a deterministic 32-bit unsigned integer seed.
Same name → same seed, every run.
"""

# FNV-1a 32-bit constants (standard)
_FNV_OFFSET: int = 2166136261
_FNV_PRIME: int = 16777619


def name_to_seed(name: str) -> int:
    """Hash a name to a deterministic 32-bit unsigned integer seed.

    Normalises the input (strip whitespace, lowercase, letters only)
    before hashing, so casing and surrounding spaces don't affect output.

    Args:
        name: A person's name (letters and spaces).

    Returns:
        A 32-bit unsigned integer seed.

    Raises:
        ValueError: If the name contains no alphabetic characters.
    """
    normalized = "".join(c for c in name.strip().lower() if c.isalpha())
    if not normalized:
        raise ValueError("Name must contain at least one alphabetic character.")

    h = _FNV_OFFSET
    for byte in normalized.encode("utf-8"):
        h ^= byte
        h = (h * _FNV_PRIME) & 0xFFFFFFFF  # keep within 32 bits
    return h
