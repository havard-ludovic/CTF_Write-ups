# [UofT LFSR Labyrinth] - Write-up

---
**Catégorie :** Crypto
**Link :** https://github.com/UofTCTF/uoftctf-2026-chals-public

---

<br>

## Introduction
<pre style="white-space: pre-wrap;"><code>
A quirky 48-bit UofT stream taps through a WG-flavoured filter, leaving 80 bits of trace and a sealed flag. The blueprint is public; the hidden state is the dance you need to unravel.
</code></pre>

<br>

## Overview
The goal of this crypto challenge was to recover the initial state of a Non-Linear Filtered Generator (NLFG). While a standard Linear Feedback Shift Register (LFSR) is easy to break with linear algebra, this challenge added a layer of complexity by passing the state through a non-linear Boolean function in Algebraic Normal Form (ANF) to produce the keystream. Once the 48-bit initial state is recovered, it is used as a seed for HKDF to derive a ChaCha20-Poly1305 key and decrypt the flag.

<br>

## Analysis

The challenge consists of three main components:
- **The LFSR (Linear)**: A 48-bit register that shifts every cycle. A new feedback bit is calculated by XORing bits at positions [0, 1, 2, 3, 47].
- **The Filter Function (Non-Linear)**: At each clock cycle, 7 bits from the state (filter_taps) are used as input for a complex Boolean function. This function involves XORing multiple "terms," where some terms are products (AND) of multiple bits.
- **The Encryption**: The 48 bits of the initial state are treated as a sequence of bytes (0 or 1), which are then hashed via HKDF-SHA256 to create a 256-bit symmetric key.

The vulnerability lies in the state size. $2^{48}$ is slightly too large for a raw brute-force attack, but because the state transitions are linear and we are given 80 bits of keystream (more than the 48 unknown variables), we can model this as a Constraint Satisfaction Problem.

<br>

## Exploitation

The most efficient way to solve this is using Z3, a SAT/SMT solver. We treat each bit of the initial state as a symbolic variable and simulate the LFSR's execution. For every bit of the provided keystream, we add a constraint to the solver representing the non-linear filter function.
<br>
- **Modeling with Z3**
We define the state as a list of 48 BitVec objects of size 1. We then iterate through the known keystream bits, reproducing the logic found in filter_cypher.py and challenge.json.
<br>
- **Solving the System**
Even though the filter function is non-linear (containing products like $s_1 \cdot s_2 \cdot s_3 \dots$), Z3 handles these Boolean AND/XOR operations efficiently. Since we have 80 constraints for only 48 variables, the solver quickly converges on the unique valid initial state.
<br>
- **Decryption**
After recovering the bits, we follow the key derivation process:Convert the list of bits into a bytes object (where each byte is \x00 or \x01).Pass these bytes through HKDF with the info string b"nlfg-ctf".Use the resulting 32-byte key to decrypt the ciphertext with ChaCha20Poly1305.

<br>

Python code:
```Python
import json
from z3 import *
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

# 1. Load the Challenge Data
with open('challenge.json', 'r') as f:
    data = json.load(f)

L = data['L']
feedback_taps = data['feedback_taps']
filter_taps = data['filter_taps']
filter_terms = data['filter_terms']
ks = data['keystream']
nonce_hex = data['nonce']
ct_hex = data['ct']

def solve_initial_state():
    # Use QF_FD (Quantifier-Free Finite Domains) for high-speed SAT solving
    solver = SolverFor("QF_FD")
    
    # Define the 48 bits of the initial state as 1-bit BitVectors
    state = [BitVec(f's_{i}', 1) for i in range(L)]
    initial_vars = list(state)

    print("[*] Modeling LFSR and Filter Function...")
    
    # We use the keystream bits to constrain the possible initial states
    for bit in ks:
        # Evaluate the Filter Function (ANF)
        # taps are the specific state bits used for the non-linear output
        taps = [state[i] for i in filter_taps]
        z_expr = BitVecVal(0, 1)
        
        for term in filter_terms:
            term_prod = BitVecVal(1, 1)
            for idx in term:
                term_prod &= taps[idx]
            z_expr ^= term_prod
        
        # Add constraint: calculated bit must match observed keystream bit
        solver.add(z_expr == bit)

        # Update LFSR State (Linear Feedback)
        fb = BitVecVal(0, 1)
        for idx in feedback_taps:
            fb ^= state[idx]
        state = [fb] + state[:-1]

    print("[*] Running Solver...")
    if solver.check() == sat:
        m = solver.model()
        recovered_state = [m[initial_vars[i]].as_long() for i in range(L)]
        print("[+] Initial State Recovered!")
        return recovered_state
    else:
        print("[-] Failed to find a valid state.")
        return None

def decrypt_flag(state_bits, nonce_hex, ct_hex):
    # The crypto.py uses the state bits as bytes (0s and 1s) for the KDF
    state_bytes = bytes(state_bits)
    
    # Derive the ChaCha20 key using HKDF
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"nlfg-ctf"
    )
    key = hkdf.derive(state_bytes)
    
    # Decrypt the ciphertext
    aead = ChaCha20Poly1305(key)
    nonce = bytes.fromhex(nonce_hex)
    ciphertext = bytes.fromhex(ct_hex)
    
    try:
        flag = aead.decrypt(nonce, ciphertext, None)
        return flag.decode()
    except Exception as e:
        return f"Decryption failed: {e}"

# --- Execution ---
recovered_bits = solve_initial_state()
if recovered_bits:
    print(f"[*] State: {recovered_bits}")
    flag = decrypt_flag(recovered_bits, nonce_hex, ct_hex)
    print(f"\n[!] FLAG: {flag}")

```

**Final Result**: Running the script reveals the initial state, allowing us to derive the key and reveal the flag :tada:

:triangular_flag_on_post:flag:uoftctf{n0n_l1n34r_f1lt3r_l4byr1nth_s0lv3d!}:triangular_flag_on_post: