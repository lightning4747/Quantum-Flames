# Quantum FLAMES — How it Works

Quantum FLAMES replaces the classical manual letter-counting algorithm with a physical simulation mapping name strings to the parameters of a 2-qubit quantum circuit. This document explains the underlying pipeline, mathematics, and design choices.

---

## 1. Classical Name Normalization & Hashing

Before any quantum steps, we must convert raw input strings to deterministic numerical inputs.

1. **Normalization**: The backend strips surrounding whitespace, converts the name to lowercase, and discards all non-alphabetic characters. This ensures that inputs like `"Alice "` and `"ALICE"` produce identical output.
2. **Hashing**: We hash each normalized name into a 32-bit unsigned integer using the non-cryptographic **FNV-1a** algorithm.
   ```
   seed = hash(normalized_name)
   ```
   FNV-1a ensures that small changes in input letters completely change the resulting hash seed, preventing basic letter-similarity correlations.

---

## 2. Parameter Mapping (Deriving Gate Angles)

The two hashes are combined to calculate four rotation angles (in radians):
- $\theta_1 = (\text{seed}_1 \pmod{360})^\circ$ — name 1's intrinsic rotation angle.
- $\theta_2 = (\text{seed}_2 \pmod{360})^\circ$ — name 2's intrinsic rotation angle.
- $\phi_1 = ((\text{seed}_1 \oplus \text{seed}_2) \pmod{360})^\circ$ — the first entangling rotation (uses bitwise XOR).
- $\phi_2 = ((\text{seed}_1 \times \text{seed}_2) \pmod{360})^\circ$ — the second entangling rotation (uses mathematical product).

These angles determine the rotation matrices applied inside the quantum circuit.

---

## 3. The Quantum Circuit

The circuit acts on two qubits: $q_0$ (representing Name 1) and $q_1$ (representing Name 2). 

1. **State Rotation**:
   We apply an $RY$ rotation gate to both qubits using their individual intrinsic angles. This puts both qubits into a state of superposition.
   - $q_0 \to RY(\theta_1)$
   - $q_1 \to RY(\theta_2)$

2. **Bidirectional Entanglement**:
   Next, we entangle the qubits in both directions using controlled-RY ($CRY$) gates:
   - A $CRY(\phi_1)$ gate is applied where $q_0$ controls the rotation of $q_1$.
   - A $CRY(\phi_2)$ gate is applied where $q_1$ controls the rotation of $q_0$.
   
   This bidirectional interaction ensures that the state of both names is deeply interwoven and depends directly on the combination angles $\phi_1$ and $\phi_2$.

3. **Measurement**:
   Both qubits are measured onto a classical 2-bit register. The circuit is executed for a fixed **8,192 shots**.

---

## 4. Scoring and Tier Lookup

When measurement occurs, the state vector collapses into one of four bitstrings: `00`, `01`, `10`, or `11`. We count how many times each bitstring appears and map their probabilities:
- $P(00)$: Weak Agreement (both ended in state $|0\rangle$)
- $P(11)$: Strong Agreement (both ended in state $|1\rangle$)
- $P(01)$ & $P(10)$: Disagreement (opposite states)

### Scoring Formula
The raw compatibility score is calculated using the following weights:
$$\text{score\_raw} = P(11) \times 1.0 + P(00) \times 0.7 + P(01) \times (-0.92) + P(10) \times (-0.92)$$

This raw score is scaled to a percentage $[0, 100]\%$:
$$\text{score\_pct} = \frac{\text{score\_raw} + 1}{2} \times 100$$

### Interpretation of Weights
- The disagreement weight is set to `-0.92`, placing the minimum theoretical floor at **$4\%$** (when $P(01) + P(10) = 1.0$).
- Because the math bounds the score floor to $4\%$, the **Arch Nemesis** tier ($<4\%$) is theoretically unreachable under simulator conditions. It is only reachable when executing on real quantum hardware (QPU), where thermal relaxation, gate errors, and decoherence noise push the distribution slightly beyond the mathematical boundaries. This makes landing in "Arch Nemesis" a rare, QPU-exclusive event.
- Conversely, **God's Plan** ($[99, 100]\%$) represents near-perfect constructive interference, which is rare but mathematically possible.
