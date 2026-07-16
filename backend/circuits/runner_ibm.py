"""IBM Quantum Runtime runner (real QPU).

Used when USE_SIMULATOR=false (the default).  Submits the circuit to a real
IBM Quantum backend via the SamplerV2 primitive and polls until done.

Prerequisites:
    - IBM_QUANTUM_TOKEN must be set in .env
    - IBM_QUANTUM_BACKEND must name an available backend (e.g. ibm_kingston)

Tested against qiskit-ibm-runtime >= 0.48.0 (ibm_quantum_platform channel).
"""

import logging
import time

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2

log = logging.getLogger(__name__)

_POLL_INTERVAL_S = 5
_TIMEOUT_S = 900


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
            "Set USE_SIMULATOR=true to use the local Aer simulator instead."
        )

    # qiskit-ibm-runtime >= 0.35 uses 'ibm_quantum_platform' (not 'ibm_quantum')
    service = QiskitRuntimeService(
        channel="ibm_quantum_platform",
        token=cfg.IBM_QUANTUM_TOKEN,
    )

    backend = service.backend(cfg.IBM_QUANTUM_BACKEND)
    log.info("Submitting to backend: %s", backend.name)

    transpiled = transpile(circuit, backend=backend)

    sampler = SamplerV2(mode=backend)
    job = sampler.run([transpiled], shots=shots)
    log.info("Job submitted: %s", job.job_id())

    # Poll for completion
    elapsed = 0
    while elapsed < _TIMEOUT_S:
        status = job.status()
        status_name = status if isinstance(status, str) else status.name
        log.info("Job status: %s (%ds elapsed)", status_name, elapsed)
        if status_name in ("DONE", "CANCELLED", "ERROR"):
            break
        time.sleep(_POLL_INTERVAL_S)
        elapsed += _POLL_INTERVAL_S

    status = job.status()
    status_name = status if isinstance(status, str) else status.name
    if status_name != "DONE":
        raise RuntimeError(
            f"IBM Quantum job did not complete successfully. "
            f"Status: {status_name}. Job ID: {job.job_id()}"
        )

    result = job.result()
    pub_result = result[0]

    # data is a DataBin — get the first classical register (always "c" for our circuit)
    data_bin = pub_result.data
    register_key = list(data_bin)[0]
    bit_array = data_bin[register_key]

    # get_counts() returns {bitstring: count} — e.g. {"00": 4096, "11": 4096}
    counts: dict[str, int] = bit_array.get_counts()
    log.info("Counts received: %s", counts)
    return counts
