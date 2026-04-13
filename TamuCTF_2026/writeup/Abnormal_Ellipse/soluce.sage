p = 57896044618658103051097247842201434560310253892815534401457040244646854264811
a = 57896044618658103051097247842201434560310253892815534336455328262589759096811
b = 6378745995050415640528904257536000
E = EllipticCurve(GF(p), [a, b])

Gx  = 46876917648549268272641716936114495226812126512396931121066067980475334056759
Gy  = 29018161638760518123770904309639572979634020954930188106398864033161780615057
PAx = 41794565872898552028378254333448511042514164360566217446125286680794907163222
PAy = 28501067479064047326107608780246105661757692260405498327414296914217192089882
PBx = 832923623940209904267388169663314834051489004894067103155141367420578675552
PBy = 7382962163953851721569729505742450736497607615866914193411926051803583826592

G  = E(Gx, Gy)
PA = E(PAx, PAy)
PB = E(PBx, PBy)

def smarts_attack(G, P):
    E = G.curve()
    p = E.base_field().characteristic()

    # Use Sage's built-in p-adic field with enough precision
    Qp = pAdicField(p, prec=2)
    Ep = EllipticCurve(Qp, [Qp(ZZ(E.a4())), Qp(ZZ(E.a6()))])

    # Lift points to E(Qp) — coordinates are just integers, valid mod p
    # Hensel's lemma: (x, y) on E/Fp lifts uniquely to E(Zp)
    # Sage does this automatically when we pass integer coords to E(Qp)
    def lift(pt):
        x = ZZ(pt[0])
        y = ZZ(pt[1])
        # Hensel lift y: y_new = y - f(y)/(2y) mod p^2
        # f(y) = y^2 - x^3 - ax - b
        A = ZZ(E.a4())
        B = ZZ(E.a6())
        f  = y^2 - x^3 - A*x - B
        df = 2*y
        y2 = y - f * inverse_mod(df, p^2)
        y2 = y2 % p^2
        return Ep([Qp(x), Qp(y2)])

    Gl = lift(G)
    Pl = lift(P)

    # Multiply by p: result is in the kernel of reduction E1(Qp)
    pGl = p * Gl
    pPl = p * Pl

    # In E1(Qp), the formal group coordinate is t = -x/y
    # with v_p(t) = 1. The formal logarithm log_E(t) = t + ...
    # To first order: log_E(t) ≡ t (mod p^2)
    # We extract t mod p^2 then divide by p to get an element of Zp*

    def formal_log(pt):
        # pt is in E1(Qp), coords are p-adic numbers
        x = pt[0]
        y = pt[1]
        # t = -x/y in Qp
        t = -x / y
        # t has valuation 1; t/p has valuation 0
        # formal log to precision 1: log(t) = t - t^3/3 + ...
        # mod p^2, t^3 has valuation 3 so log(t) = t mod p^2
        # We want log(t)/p mod p = t/p mod p
        return t / Qp(p)

    lG = formal_log(pGl)
    lP = formal_log(pPl)

    # Extract integer value mod p
    lG_int = ZZ(lG.residue(1))   # lift to ZZ, mod p
    lP_int = ZZ(lP.residue(1))

    return lP_int * inverse_mod(lG_int, p) % p

dA = smarts_attack(G, PA)
print(f"dA = {dA}")
assert dA * G == PA, "verification failed!"

s = int((dA * PB).x())
print(f"shared secret x = {s}")

import hashlib
key = hashlib.sha256(int(s).to_bytes((s.bit_length()+7)//8, 'big')).digest()
print(f"AES key = {key.hex()}")

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding as sym_padding

iv  = bytes.fromhex("478876e42be078dceb3aee3a6a8f260f")
ct  = bytes.fromhex("e31e0e638110d1e5c39764af90ac6194c1f9eaabd396703371dc2e6bb2932a18d824d86175ab071943cba7c093ccc6c6")

cipher   = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
dec      = cipher.decryptor()
padded   = dec.update(ct) + dec.finalize()
unpadder = sym_padding.PKCS7(128).unpadder()
print(unpadder.update(padded) + unpadder.finalize())