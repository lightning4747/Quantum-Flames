"""POST /flames — main endpoint."""

from fastapi import APIRouter, HTTPException

from backend.circuits.qf_circuit import build_circuit
from backend.circuits.runner import run_circuit
from backend.config import get_settings
from backend.core.angles import derive_angles
from backend.core.hash_fn import name_to_seed
from backend.core.scoring import compute_score, score_to_tier
from backend.models import FlamesRequest, FlamesResponse

router = APIRouter()


@router.post("/flames", response_model=FlamesResponse)
async def flames(request: FlamesRequest) -> FlamesResponse:
    """Run the full Quantum FLAMES pipeline for two names.

    1. Hash each name to a deterministic seed (FNV-1a).
    2. Derive four gate angles from the seeds.
    3. Build the 2-qubit entangled circuit.
    4. Run the circuit on the configured backend (QPU or simulator).
    5. Compute compatibility score from the shot distribution.
    6. Map score to one of 8 relationship tiers.
    """
    cfg = get_settings()

    try:
        seed1 = name_to_seed(request.name1)
        seed2 = name_to_seed(request.name2)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    angles = derive_angles(seed1, seed2)
    circuit = build_circuit(**angles)

    try:
        counts = run_circuit(circuit)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={"error": "Quantum backend unavailable", "detail": str(exc)},
        ) from exc

    score_pct = compute_score(counts, shots=cfg.SHOT_COUNT)
    tier = score_to_tier(score_pct)

    return FlamesResponse(
        tier=tier,
        score_pct=round(score_pct, 2),
        distribution=counts,
        shots=cfg.SHOT_COUNT,
    )
