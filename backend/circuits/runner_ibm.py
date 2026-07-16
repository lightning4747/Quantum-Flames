"""IBM Quantum Runtime runner (real QPU).

Used when USE_SIMULATOR=false (the default).  Submits the circuit to a real
IBM Quantum backend via the SamplerV2 primitive and polls until done.

Prerequisites:
    - IBM_QUANTUM_TOKEN must be set in .env
    - IBM_QUANTUM_BACKEND must name an available backend (e.g. ibm_brisbane)
"""

import time

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

_POLL_INTERVAL_S = 5
_TIMEOUT_S = 300


def run_ibm(circuit: QuantumCircuit, shots: int = 8192) -> dict[str, int]:
    """Run a circuit on a real IBM Quantum backend and return shot counts.

    Args:
        circuit: A Qiskit QuantumCircuit (with measurements).
        shots:   Number of measurement shots (fixed at 8192 by convention).

    Returns:
        A dict mapping bitstring → count, e.g. {"00": 3200, "11": 4992}.

    Raises:
        RuntimeError: If the token is missing, the job fails, or times out.
    """
    from backend.config import get_settings

    cfg = get_settings()

    if not cfg.IBM_QUANTUM_TOKEN:
        raise RuntimeError(
            "IBM_QUANTUM_TOKEN is not set. "
            "Set USE_SIMULATOR=true to use the local simulator instead."
        )

    service = QiskitRuntimeService(
        channel="ibm_quantum",
        token=cfg.IBM_QUANTUM_TOKEN,
    )
    backend = service.backend(cfg.IBM_QUANTUM_BACKEND)

    transpiled = transpile(circuit, backend=backend)

    sampler = SamplerV2(mode=backend)
    job = sampler.run([transpiled], shots=shots)

    # Poll for completion
    elapsed = 0
    while elapsed < _TIMEOUT_S:
        status = job.status()
        if status.name in ("DONE", "CANCELLED", "ERROR"):
            break
        time.sleep(_POLL_INTERVAL_S)
        elapsed += _POLL_INTERVAL_S

    if job.status().name != "DONE":
        raise RuntimeError(
            f"IBM Quantum job did not complete successfully. "
            f"Status: {job.status().name}. Job ID: {job.job_id()}"
        )

    result = job.result()
    # SamplerV2 returns a PrimitiveResult — extract bitstring counts
    pub_result = result[0]
    bit_array = pub_result.data.c  # ClassicalRegister named "c" (default)
    counts: dict[str, int] = {}
    for bits in bit_array.get_bitstrings():
        counts[bits] = counts.get(bits, 0) + 1

    return counts
