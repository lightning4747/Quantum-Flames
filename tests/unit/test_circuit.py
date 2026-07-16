"""Unit tests for the quantum circuit builder (T2.1)."""

import math

from qiskit import QuantumCircuit

from backend.circuits.qf_circuit import build_circuit


def _get_gate_names(circuit: QuantumCircuit) -> list[str]:
    return [instr.operation.name for instr in circuit.data]


def test_circuit_has_2_qubits_2_cbits():
    qc = build_circuit(0.1, 0.2, 0.3, 0.4)
    assert qc.num_qubits == 2
    assert qc.num_clbits == 2


def test_gate_sequence():
    qc = build_circuit(0.1, 0.2, 0.3, 0.4)
    names = _get_gate_names(qc)
    # Expected order: ry, ry, cry, cry, measure, measure
    assert names[:4] == ["ry", "ry", "cry", "cry"]
    assert names.count("measure") == 2


def test_gate_count():
    qc = build_circuit(0.1, 0.2, 0.3, 0.4)
    names = _get_gate_names(qc)
    assert names.count("ry") == 2
    assert names.count("cry") == 2


def test_circuit_is_deterministic():
    qc1 = build_circuit(1.0, 2.0, 0.5, 1.5)
    qc2 = build_circuit(1.0, 2.0, 0.5, 1.5)
    assert qc1 == qc2


def test_zero_angles_builds_without_error():
    qc = build_circuit(0.0, 0.0, 0.0, 0.0)
    assert isinstance(qc, QuantumCircuit)


def test_full_rotation_angles():
    qc = build_circuit(math.pi, math.pi, math.pi, math.pi)
    assert isinstance(qc, QuantumCircuit)


def test_returns_quantum_circuit():
    result = build_circuit(0.5, 0.5, 0.5, 0.5)
    assert isinstance(result, QuantumCircuit)
