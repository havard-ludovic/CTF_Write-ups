# [challenge7] - Write-up

---
**Catégorie :** Reverse
**Link :** 

---

<br>

## Introduction
```
This is where you will put your challenge description.
```

<br>

## Overview
Challenge7 is a multi-layered binary designed to thwart dynamic analysis. It operates in three distinct phases:

Self-Protection: The binary performs environmental checks to detect debuggers (TracerPid), library injection (LD_PRELOAD), and code tampering (SHA256 of the .text section). Any anomaly results in the corruption of an internal XOR key.

JIT Decryption: Once cleared, the program uses the XOR key to decrypt a hidden block of bytecode. This code is mapped into an executable memory region via mmap, acting as a Just-In-Time (JIT) validation engine.

VM Execution: The core logic is driven by a custom Virtual Machine (VM). It processes the flag through buffer operations and delegates the heavy mathematical validation to the decrypted JIT code, which implements a complex Rolling Hash algorithm.

The objective is to bypass these protections to extract the JIT logic and reverse the mathematical transformations to reconstruct the flag.


<br>

## Analysis
##### 1. Reconnaissance & Protections
Initial inspection shows the binary is stripped, forcing a heavy reliance on decompilation and behavioral analysis.

##### Anti-Debugging (FUN_001032d0)
The binary employs several layers of protection to hinder analysis:

- **Code Integrity Check**: It calculates a SHA256 hash of its own ```.text``` section.
- **Tracer Detection**: It reads ```/proc/self/status``` to check the ```TracerPid```. If it's non-zero (indicating a debugger), the decryption key is corrupted.
- **Environment Check**: It looks for ```LD_PRELOAD``` to prevent library hooking.
- **Self-Parsing**: The ```main``` function parses its own ELF structure via ```/proc/self/exe``` to locate sections for the VM.
**Impact**: If any check fails, the 32-byte XOR key used to decrypt the JIT-compiled bytecode is mangled, leading to an immediate "bad" result or a crash.

<br>

##### 2. Architecture: The VM & JIT
The application logic is driven by a small VM loop (```0x10e``` iterations) supporting 6 opcodes:

- **Opcodes 0-3**: Buffer manipulations (copy, insert, delete).
- **Opcode 4**: Executes the JIT-decrypted code. This calls the primary flag validator (FUN_00103520).
- **Opcode 5**: Final integrity check.

<br>

##### 3. Analysis of FUN_00103520 (Flag Validator)
This function is the heart of the challenge. It defines the constraints for the flag:

- **Format**: Must be exactly 44 characters: ```gigem{``` + 37 chars + ```}```.
- **Charset**: Only ```[0-9a-z_]``` allowed.
- **State Machine**: It uses a rolling hash and a set of "magic bytes" stored in the binary.

```C
bool FUN_00103520(char *param_1,ulong param_2,uint param_3,ulong *param_4)
{
  byte bVar1;
  bool bVar2;
  bool bVar3;
  uint uVar4;
  uint uVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  uint uVar9;
  ulong uVar10;
  uint uVar11;
  ulong uVar12;
  int iVar13;
  uint uVar14;
  int iVar15;
  
  if ((param_1 == (char *)0x0) || (param_4 == (ulong *)0x0)) {
    return false;
  }
  if (param_2 < 0x2c) {
    uVar6 = param_3 ^ 0xc0def00d;
    if (param_2 < 7) {
      iVar7 = -0x61c88647;
      uVar14 = 0xa53eb8c2;
      uVar9 = 0x8a0ac931;
      uVar5 = 0x318a0ac9;
      uVar11 = 0x1529f5c6;
      uVar4 = 0xb135446f;
      iVar15 = 0;
      uVar8 = 1;
      goto LAB_001036c0;
    }
    uVar8 = 1;
  }
  else {
    uVar8 = (uint)(((((((*param_1 != 'g' || param_1[1] != 'i') || param_2 != 0x2c) ||
                      param_1[2] != 'g') || param_1[3] != 'e') || param_1[4] != 'm') ||
                   param_1[5] != '{') || param_1[0x2b] != '}');
  }
  uVar6 = param_3 ^ 0xc0def00d;
  iVar7 = 0;
  iVar13 = 0;
  uVar10 = 0;
  uVar9 = 0x31415926;
  iVar15 = 0;
  do {
    bVar1 = param_1[uVar10 + 6];
    bVar2 = (byte)(bVar1 - 0x30) < 10;
    bVar3 = (byte)(bVar1 + 0x9f) < 0x1a;
    uVar11 = (uint)uVar10;
    iVar15 = iVar15 + (uint)((bVar2 || bVar3) || bVar1 == 0x5f);
    uVar6 = uVar6 + 0x9e3779b9 + iVar13;
    uVar6 = (uVar6 * 0x20 | uVar6 >> 0x1b) ^ (uVar6 >> 3 | uVar6 * 0x20000000);
    uVar12 = 0x2b48b515d43f4140;
    uVar4 = (uVar11 * 0x11 ^ uVar6 ^ uVar6 >> 8 ^ (uint)bVar1) + (uVar6 >> 0x10) + iVar7 & 0xff;
    uVar5 = uVar11;
    if (7 < uVar10) {
      uVar12 = 0x35bcb75507c270f7;
      uVar5 = uVar11 - 8;
      if (0xf < uVar10) {
        uVar12 = 0x841e959c29c8f1e7;
        uVar5 = uVar11 - 0x10;
        if (0x17 < uVar10) {
          uVar12 = 0xdaf7d998de;
          uVar5 = uVar11 - 0x20;
          if (uVar10 < 0x20) {
            uVar12 = 0x1e7c68fc9ce020c2;
            uVar5 = uVar11 - 0x18;
          }
        }
      }
    }
    uVar10 = uVar10 + 1;
    uVar9 = uVar11 ^ uVar4 ^ uVar9;
    uVar9 = uVar4 * 0xd + 0x1020304 + (uVar9 << 3 | uVar9 >> 0x1d);
    uVar8 = uVar8 | (uint)(uVar12 >> ((byte)(uVar5 << 3) & 0x3f)) & 0xff ^ uVar4 |
                    (uint)((!bVar2 && !bVar3) && bVar1 != 0x5f);
    if (uVar10 == 0x25) break;
    iVar13 = iVar13 + 0x45d9f3b;
    iVar7 = iVar7 + 0xb;
  } while (uVar10 != param_2 - 6);
  uVar11 = uVar9 ^ 0x2468ace0;
  uVar4 = uVar9 ^ 0x80741d49;
  uVar5 = uVar9 >> 5 | uVar9 * 0x8000000;
  iVar7 = iVar15 + -0x61c88647;
  uVar9 = uVar9 * 8 | uVar9 >> 0x1d;
  uVar14 = uVar11 << 5 | uVar11 >> 0x1b;
```

<br>

## The Rolling Hash Logic
For each character $i$ from 0 to 36, the function calculates a value ```uVar4```:
```C
uVar4 = (uVar11 * 0x11 ^ uVar6 ^ uVar6 >> 8 ^ (uint)bVar1) + (uVar6 >> 0x10) + iVar7 & 0xff;
```

The program checks if ```uVar4 == magic_byte[i]```. If this condition holds for all characters, the final rolling hash ```uVar9``` will match the target constant ```0x80741d49```

<br>

##### 1. Exploitation: Reversing the Hash
Because the check ```uVar4 == magic_byte[i]``` must be true at every step, the internal states (```uVar6```, ```iVar7```, ```iVar13```) evolve independently of the actual flag characters. We can simply reverse the formula to solve for the required ```char_i```

The Inversion FormulaTo find the required character at position $i$:Calculate the target_xor from the magic_byte:
$$target\_xor = (magic\_byte - (uVar6 \gg 16) - iVar7) \pmod{256}$$
XOR with the internal state to find the character:
$$char\_i = target\_xor \oplus (i \cdot 0x11) \oplus uVar6 \oplus (uVar6 \gg 8)$$

<br>

##### 2. Solver Implementation
The following Python script recreates the VM's internal state updates and applies the inversion formula to recover the flag.

```Python
charset = list('0123456789abcdefghijklmnopqrstuvwxyz_')
 
param3  = 0x1337c0de
uVar6   = (param3 ^ 0xc0def00d) & 0xffffffff
uVar9   = 0x31415926
iVar7   = 0
iVar13  = 0
flag_chars = []
 
for pos in range(37):
    # Update to uVar6
    uVar6 = (uVar6 + 0x9e3779b9 + iVar13) & 0xffffffff
    t     = ((uVar6 << 5) | (uVar6 >> 27)) & 0xffffffff
    uVar6 = (t ^ ((uVar6 >> 3) | ((uVar6 << 29) & 0xffffffff))) & 0xffffffff
 
    # Selection of the magic constant based on position
    if pos <= 7:
        uVar12 = 0x2b48b515d43f4140; uVar5 = pos
    elif pos <= 15:
        uVar12 = 0x35bcb75507c270f7; uVar5 = pos - 8
    elif pos <= 23:
        uVar12 = 0x841e959c29c8f1e7; uVar5 = pos - 16
    elif pos <= 31:
        uVar12 = 0x1e7c68fc9ce020c2; uVar5 = pos - 24
    else:
        uVar12 = 0x0000daf7d998de;   uVar5 = pos - 32
 
    magic_byte = (uVar12 >> (uVar5 * 8)) & 0xff
 
    # Reversal: find the character that produces magic_byte
    # uVar4 = ((pos*0x11 ^ uVar6 ^ (uVar6>>8) ^ char) + (uVar6>>16) + iVar7) & 0xff
    # => char = (magic_byte - (uVar6>>16) - iVar7) & 0xff ^ pos*0x11 ^ uVar6 ^ (uVar6>>8)
    target_xor = (magic_byte - (uVar6 >> 16) - iVar7) & 0xff
    needed     = target_xor ^ (pos * 0x11) ^ uVar6 ^ (uVar6 >> 8)
    needed    &= 0xff
 
    found = [c for c in charset if ord(c) == needed]
    if found:
        c = found[0]
        flag_chars.append(c)
    else:
        print(f"Position {pos}: char 0x{needed:02x} not present in the char set!")
        flag_chars.append('?')
        c = chr(needed)
 
    # Update to uVar9
    uVar4 = ((pos * 0x11 ^ uVar6 ^ (uVar6 >> 8) ^ ord(c)) + (uVar6 >> 16) + iVar7) & 0xff
    uVar9 = (pos ^ uVar4 ^ uVar9) & 0xffffffff
    uVar9 = (uVar4 * 0xd + 0x1020304 + ((uVar9 << 3) | (uVar9 >> 29))) & 0xffffffff
 
    iVar13 = (iVar13 + 0x45d9f3b) & 0xffffffff
    iVar7  = (iVar7  + 0xb)       & 0xffffffff
 
flag = 'gigem{' + ''.join(flag_chars) + '}'
print(f"Flag : {flag}")
print(f"Final uVar9: 0x{uVar9:08x} (need 0x80741d49, match={uVar9==0x80741d49})")
```

Output
```   
Flag : gigem{this_will_be_the_flag_for_challenge_7}
Final uVar9: 0x80741d49 (need 0x80741d49, match=True)
```
:tada:

## Flag
:triangular_flag_on_post:
gigem{this_will_be_the_flag_for_challenge_7}
:triangular_flag_on_post: