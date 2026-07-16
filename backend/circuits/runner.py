"""Runner dispatch — selects simulator or IBM QPU based on config."""

from qiskit import QuantumCircuit

from backend.config import get_settings


def run_circuit(circuit: QuantumCircuit) -> dict[str, int]:
    """Run the circuit on the configured backend and return shot counts.

    Reads USE_SIMULATOR from config:
    - True  → local Aer simulator (fast, noise-free, for offline dev)
    - False → real IBM Quantum QPU (default, authentic hardware noise)

    Args:
        circuit: A Qiskit QuantumCircuit with measurements attached.

    Returns:
        A dict mapping bitstring → count.
    """
    cfg = get_settings()

    if cfg.USE_SIMULATOR:
        from backend.circuits.runner_sim import run_simulator
        return run_simulator(circuit, shots=cfg.SHOT_COUNT)
    else:
        from backend.circuits.runner_ibm import run_ibm
        return run_ibm(circuit, shots=cfg.SHOT_COUNT)
