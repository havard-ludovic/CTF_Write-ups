#Sagemath

n = 71016310005824589926747341243598522145452505235842335510488353587223142066921470760443852767377534776713566052988373656012584808377496091765373981120165220471527586994259252074709653090148780742972203779666231432769553199154214563039426087870098774883375566546770723222752131892953195949848583409407713489831
e = 65537
c = 1479919887254219636530919475050983663848182436330538045427636138917562865693442211774911655964940989306960131568709021476461747472930022641984797332621318327273825157712858569934666380955735263664889604798016194035704361047493027641699022507373990773216443687431071760958198437503246519811635672063448591496

p_rsa = 7233682312898124798813999758724328451861760261430962506789158568378001308490377060975917204998238979771204089996859470029764292402061101680564467673620759
q_rsa = 9817449389392993178082512184931516761739055198154644133390600377869601177450212816530345290427897319668763785112916685331620914963057436924334765622017009

# Diagnose first
print(f"p mod 4 = {p_rsa % 4}")
print(f"q mod 4 = {q_rsa % 4}")
print(f"n == p*q: {n == p_rsa * q_rsa}")

# Use Sage's integer_ring sqrt mod p (Tonelli-Shanks, works for any prime)
Fp = GF(p_rsa)
Fq = GF(q_rsa)

# Compute square roots mod p and mod q
c_mod_p = Fp(c)
c_mod_q = Fq(c)

# Check c is a QR mod both primes
print(f"c is QR mod p: {c_mod_p.is_square()}")
print(f"c is QR mod q: {c_mod_q.is_square()}")

r1 = ZZ(c_mod_p.sqrt())
r2 = ZZ(c_mod_q.sqrt())

# CRT to combine — gives 4 roots
roots = []
for s1 in [r1, p_rsa - r1]:
    for s2 in [r2, q_rsa - r2]:
        root = ZZ(crt([ZZ(s1), ZZ(s2)], [p_rsa, q_rsa]))
        roots.append(root)

print(f"\n[*] 4 Rabin roots:")
for i, root in enumerate(roots):
    # Verify: root^2 mod n == c
    assert pow(root, 2, n) == c, f"Root {i} is wrong!"
    
    raw = root.to_bytes((root.bit_length() + 7) // 8, 'big')
    print(f"\n  [{i}] {raw[:60]}")
    
    # Try direct ASCII decode
    try:
        print(f"       ASCII: {raw.decode('ascii')}")
    except:
        pass
    
    # Try stripping leading null/garbage bytes and decode
    for start in range(min(20, len(raw))):
        chunk = raw[start:]
        if len(chunk) < 4:
            break
        try:
            decoded = chunk.decode('ascii')
            if any(c in decoded for c in '{}') and decoded.isprintable():
                print(f"       [FLAG at offset {start}]: {decoded}")
                break
        except:
            pass
    
    # Check if it looks like it starts with a flag format
    printable = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in raw[:40])
    print(f"       printable: {printable}")