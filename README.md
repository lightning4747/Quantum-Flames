# Quantum FLAMES

## Planning to update the circuit, i am not getting the expected results

⚛ **Quantum FLAMES** is a modern, quantum-powered implementation of the classic FLAMES relationship compatibility game. Instead of relying on simplistic character-matching rules, Quantum FLAMES maps the FNV-1a hashes of two names to the rotation angles of a 2-qubit quantum circuit. The qubits representing both names are entangled bidirectionally, measured over 8,192 shots on an Aer simulator or real IBM Quantum hardware, and decoded into one of eight relationship tiers based on the resulting probability distribution.

For detailed developer setup, architecture, and theoretical explanations, refer to the documentation inside the `/docs` folder:
- [Developer Setup Guide](file:///home/bow/projects/sha/docs/dev_setup.md)
- [How it Works — Pipeline Explainer](file:///home/bow/projects/sha/docs/how_it_works.md)
- [API Documentation](file:///home/bow/projects/sha/docs/api.md)
