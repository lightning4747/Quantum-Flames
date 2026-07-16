"""Pydantic request and response models for the /flames endpoint."""

import re

from pydantic import BaseModel, field_validator

_NAME_RE = re.compile(r"^[a-zA-Z ]+$")


class FlamesRequest(BaseModel):
    name1: str
    name2: str

    @field_validator("name1", "name2")
    @classmethod
    def validate_name(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Name must not be empty.")
        if len(stripped) > 100:
            raise ValueError("Name must be 100 characters or fewer.")
        if not _NAME_RE.match(stripped):
            raise ValueError("Name must contain only letters and spaces.")
        return stripped


class FlamesResponse(BaseModel):
    tier: str
    score_pct: float
    distribution: dict[str, int]  # raw shot counts per bitstring
    shots: int
