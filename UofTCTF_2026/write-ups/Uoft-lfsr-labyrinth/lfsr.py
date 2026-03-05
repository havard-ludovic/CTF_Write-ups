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
