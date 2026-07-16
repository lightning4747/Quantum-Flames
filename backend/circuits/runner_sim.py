"""Local Aer simulator runner.

Used during offline development and testing when USE_SIMULATOR=true.
Identical logic path to the IBM QPU runner — only the backend differs.
"""

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def run_simulator(circuit: QuantumCircuit, shots: int = 8192) -> dict[str, int]:
    """Run a circuit on the local Aer simulator and return shot counts.

    Args:
        circuit: A Qiskit QuantumCircuit (with measurements).
        shots:   Number of measurement shots to run.

    Returns:
        A dict mapping bitstring → count, e.g. {"00": 4096, "11": 4096}.
        Missing bitstrings have an implicit count of 0.
    """
    backend = AerSimulator()
    transpiled = transpile(circuit, backend)
    job = backend.run(transpiled, shots=shots)
    result = job.result()
    counts: dict[str, int] = result.get_counts()
    return counts
