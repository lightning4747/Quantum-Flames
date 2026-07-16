"""Shared test fixtures and configuration."""

import os

import pytest

# Force simulator mode for all tests — never hit the real QPU during CI
os.environ.setdefault("USE_SIMULATOR", "true")
os.environ.setdefault("SHOT_COUNT", "8192")
os.environ.setdefault("IBM_QUANTUM_TOKEN", "")
