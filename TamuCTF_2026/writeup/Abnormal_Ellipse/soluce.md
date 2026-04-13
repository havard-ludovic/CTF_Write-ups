# [Abnormal_Ellipse] - Write-up

---
**Catégorie :** Crypto
**Link :** 

---

<br>

## Introduction
<pre style="white-space: pre-wrap;"><code>
Some reason people are using these weird ellipses to do their encryption. But aren't quadratic curves completely broken. Anyways, I caught the data that was being sent along with how they are doing the encryption.
</code></pre>


<br>

## Overview
The challenge implements ECDH key exchange on a custom elliptic curve, then encrypts a flag with AES-CBC using the shared secret. The vulnerability lies entirely in the curve parameters.

<br>

## Analysis
The curve E is defined over a finite field $\mathbb{F}_p$
The curve is defined over a prime field with:

```p = 57896044618658103051097247842201434560310253892815534401457040244646854264811```

This is suspiciously close to $2^{255}-19$ (the Curve25519 prime https://fr.wikipedia.org/wiki/Curve25519), but with different a and b coefficients. The first thing to check is the group order:
```python
E.order()  # => p exactly
```

**`#E(𝔽ₚ) = p`** — the group order equals the field prime. This is the definition of an **anomalous curve** (trace of Frobenius = 1), and it is catastrophically weak.

<br>

## Attack (P-adic Lifting)
When **`#E(𝔽ₚ) = p`**, the ECDLP can be solved in polynomial time via **Smart's attack** (1999). The idea:

1. **Lift** the points from `E(𝔽ₚ)` up to `E(ℚₚ)` (the p-adic numbers) using Hensel's lemma — since the curve equation is smooth, any point mod p lifts uniquely to a point mod p²
2. **Multiply by p** — this sends the lifted points into the *formal group* `E₁(ℚₚ)`, the kernel of reduction mod p
3. **Apply the formal group logarithm** — in `E₁(ℚₚ)`, the map `φ(x,y) = -x/y` is an isomorphism to `(pℤₚ, +)`, turning the group law into addition
4. **Divide** — since `φ` is additive, `φ(dA·G) = dA·φ(G)`, so:
`dA = φ(p·PA) / φ(p·G)  mod p`
This reduces the elliptic curve discrete log to a simple integer division mod p — solvable in milliseconds.

<br>

## Implementation (SageMath)
Using SageMath, we can implement the lifting and the formal logarithm to recover the private key d 

```python
def smarts_attack(G, P):
    E = G.curve()
    p = E.base_field().characteristic()
    Qp = pAdicField(p, prec=2)
    Ep = EllipticCurve(Qp, [Qp(ZZ(E.a4())), Qp(ZZ(E.a6()))])

    def lift(pt):
        x, y = ZZ(pt[0]), ZZ(pt[1])
        A, B = ZZ(E.a4()), ZZ(E.a6())
        # Hensel: y_new = y - f(y)/f'(y) mod p^2
        f  = y^2 - x^3 - A*x - B
        y2 = (y - f * inverse_mod(2*y, p^2)) % p^2
        return Ep([Qp(x), Qp(y2)])

    def formal_log(pt):
        return -pt[0] / pt[1] / Qp(p)

    pGl = p * lift(G)
    pPl = p * lift(P)

    lG = ZZ(formal_log(pGl).residue(1))
    lP = ZZ(formal_log(pPl).residue(1))
    return lP * inverse_mod(lG, p) % p
```

<br>

## Decryption & Results

#### 1. AES Key Derivation
With ``dA`` recovered, we reconstruct the shared secret ``s``

In an ECDH exchange, the shared secret is obtained by multiplying one party's private key by the other's public key:

$$S = d_A \times P_B = d_A \times (d_B \times G)$$

Since elliptic curve multiplication is associative, both parties arrive at the same point. By convention, only the x-coordinate ($x$) of this point is typically used as the numeric secret.

Calculation of Shared Secret ``s``:
```Python
s = int((dA * PB).x())
```

<br>

#### 2. AES Key Derivation
```python
key = hashlib.sha256(int(s).to_bytes((s.bit_length()+7)//8, 'big')).digest()
```

A large integer cannot be used directly as an AES key. It must be converted into a fixed-size byte sequence (256 bits here):

- **`to_bytes`**: Converts the integer $s$ into binary format (big-endian).
- **`sha256`**: Hashes the secret to ensure the key is uniformly distributed and has the correct length for AES-256.

<br>

#### 3. AES-CBC Decryption
```python
cipher   = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
dec      = cipher.decryptor()
padded   = dec.update(ct) + dec.finalize()
```

The decryption engine is initialized with:

- **The algorithm**: AES with the derived key.
- **The mode**: CBC (Cipher Block Chaining). This mode requires an IV (Initialization Vector) to ensure that two identical messages do not produce the same ciphertext.

<br>

#### 4. Unpadding
```python
unpadder = sym_padding.PKCS7(128).unpadder()
print(unpadder.update(padded) + unpadder.finalize())
```

AES is a block cipher (128 bits). If the flag is not a multiple of 16 bytes in size, the sender adds padding (PKCS7). This step cleanly removes those extra bytes to display the final plaintext (the flag).

<br>

## Flag

:triangular_flag_on_post:
```
dA = 5302515257459728333067206555460709176819601641952986275899160992587299740102
shared secret x = 46862424626771023060842312162194505004189661568357160582950231202292115713415
AES key = 741569fe09a0e65dbf8d754ee90f3bc1fd2125aec3ac97acac92e34eb30f6d93
b'gigem{an0ma1ou5_curv3_ss5a_d41z8GaFF3kZ8}\n'
```
:triangular_flag_on_post:


