"""Quantum circuit builder for Quantum FLAMES.

Builds a fixed-structure 2-qubit circuit with bidirectional entanglement.
Gate angles are derived from the two name seeds — not from name similarity.

Circuit structure:
    q0: RY(theta1) ──●──────────────────────────●──
                     │                          │
    q1: RY(theta2) ──CRY(phi1)──●──────────────CRY(phi2) (q1 → q0)
                                (q1 controls back onto q0)
    measure both qubits
"""

from qiskit import QuantumCircuit


def build_circuit(
    theta1: float,
    theta2: float,
    phi1: float,
    phi2: float,
) -> QuantumCircuit:
    """Build the Quantum FLAMES 2-qubit entangled circuit.

    Args:
        theta1: RY rotation angle for q0 (name1's rotation, radians).
        theta2: RY rotation angle for q1 (name2's rotation, radians).
        phi1:   CRY angle for q0→q1 entangling gate (XOR combination).
        phi2:   CRY angle for q1→q0 entangling gate (product combination).

    Returns:
        A Qiskit QuantumCircuit ready for transpilation and execution.
    """
    qc = QuantumCircuit(2, 2)

    # Individual rotations — encode each name's "character"
    qc.ry(theta1, 0)   # q0 ← name1
    qc.ry(theta2, 1)   # q1 ← name2

    # Forward entanglement: q0 controls q1
    qc.cry(phi1, 0, 1)

    # Backward entanglement: q1 controls q0 (bidirectional)
    # Needed for enough spread across all 8 tiers — validated via simulation
    qc.cry(phi2, 1, 0)

    # Measure both qubits
    qc.measure([0, 1], [0, 1])

    return qc


def draw_circuit(circuit: QuantumCircuit) -> None:
    """Print the circuit as an ASCII diagram (for debugging)."""
    print(circuit.draw(output="text"))
