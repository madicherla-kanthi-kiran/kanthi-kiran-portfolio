"""Quantum circuit simulator from scratch: qubits, gates, measurement probabilities.
No external libraries. Supports X, H, Z gates and CNOT for 2 qubits.
"""
import cmath, math
def apply_gate(state, gate, target, n):
    out = [0j] * len(state)
    for i, amp in enumerate(state):
        bit = (i >> target) & 1
        for new_bit in (0, 1):
            j = (i & ~(1 << target)) | (new_bit << target)
            out[j] += gate[new_bit][bit] * amp
    return out
X = [[0,1],[1,0]]; Z = [[1,0],[0,-1]]
H = [[1/math.sqrt(2),1/math.sqrt(2)],[1/math.sqrt(2),-1/math.sqrt(2)]]
def bell_state():
    state = [1+0j,0j,0j,0j]
    state = apply_gate(state, H, 1, 2)
    # CNOT control=qubit1 target=qubit0
    out = [0j]*4
    for i, amp in enumerate(state):
        j = i ^ 1 if (i >> 1) & 1 else i
        out[j] += amp
    return out
def probabilities(state):
    return {format(i, f"0{int(math.log2(len(state)))}b"): round(abs(a)**2, 4) for i, a in enumerate(state)}
if __name__ == "__main__":
    print("Bell state probabilities:", probabilities(bell_state()))
