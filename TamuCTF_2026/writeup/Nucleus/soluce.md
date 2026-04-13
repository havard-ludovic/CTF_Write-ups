# [Nucleus] - Write-up

---
**Catégorie :** Reverse
**Link :** 

---

## Introduction
<pre style="white-space: pre-wrap;"><code>
This lab specimen is mysterious... it seems to be evolving. Get to the bottom of it for me, will you?
</code></pre>

<br>

## Overview
The challenge features a Windows executable that behaves like a "matryoshka doll." It is a self-replicating stager where each iteration increments its filename (e.g., ```nucleus21.exe``` to ```nucleus22.exe```) and embeds an encrypted version of itself into the next stage. The key to the challenge lies in reversing this chain to extract the XOR keys used at each step, which ultimately form the flag.

<br>

## Analysis (Ghidra)
##### 1. Main Logic (FUN_140001360)

The binary starts by obtaining its own path via ```GetModuleFileNameA()```. It checks the character at a specific offset from the end of the filename:
- If the digit is ```'9'```, it resets the sequence to ```"10.exe"```.
- Otherwise, it increments the digit (e.g., 2 becomes 3).
- It then uses ```CopyFileA()``` to create the next stage and calls the encryption/embedding function.

```C
undefined8 FUN_140001360(void)
{
  ...
  
  local_18 = DAT_140005000 ^ (ulonglong)auStack_258;
  lpFilename = local_128;
  _Src = (byte *)0x104;
  DVar2 = GetModuleFileNameA((HMODULE)0x0,(LPSTR)lpFilename,0x104);
  if (DVar2 != 0) {
    _Src = local_128;
    strcpy_s((char *)local_238,0x104,(char *)_Src);
    pbVar3 = local_238 + (int)(DVar2 - 5);
    bVar1 = *pbVar3;
    lpFilename = (byte *)(ulonglong)bVar1;
    if ((byte)(bVar1 - 0x30) < 10) {
      if (bVar1 == 0x39) {
        FUN_140001070(pbVar3,(longlong)(int)(0x104 - (DVar2 - 5)),"10.exe",in_R9);
      }
      else {
        *pbVar3 = bVar1 + 1;
      }
      _Src = (byte *)0x0;
      lpFilename = local_238;
      CopyFileA((LPCSTR)local_128,(LPCSTR)lpFilename,0);
    }
  }
  FUN_1400010d0((LPCSTR)local_238,lpFilename,_Src,in_R9);
  return 0;
}
```

<br>

##### 2. XOR & Resource Embedding (FUN_1400010d0)

This function handles the "evolution" of the binary:
- Key Input: It reads exactly one byte from ```stdin``` using ```getchar()```. This byte is the XOR key.
- Encryption: It reads the current executable and XORs the entire buffer with this single byte. The process is optimized using SSE2 SIMD instructions (```xorps```) for speed.
- Resource Update: Using ```UpdateResourceA()```, it embeds the encrypted blob into the next stage's executable as a resource of type ```0xA``` (RT_RCDATA) with ID ```0x65``` (101).

```C
void FUN_1400010d0(LPCSTR param_1,undefined8 param_2,undefined8 param_3,undefined8 param_4)
{
  ...
  DVar8 = GetFileSize(pvVar12,(LPDWORD)0x0);
  uVar16 = (ulonglong)DVar8;
  lpBuffer = malloc((ulonglong)DVar8);
  if (lpBuffer != (void *)0x0) {
    lpNumberOfBytesRead = local_148;
    BVar9 = ReadFile(pvVar12,lpBuffer,DVar8,lpNumberOfBytesRead,(LPOVERLAPPED)0x0);
    if (BVar9 != 0) {
      CloseHandle(pvVar12);
      DVar7 = local_148[0];
      if (local_148[0] != 0) {
        iVar10 = getchar();
        iVar11 = iVar10;
        while ((iVar11 != 10 && (iVar11 != -1))) {
          iVar11 = getchar();
        }
        bVar17 = (byte)iVar10;
        uVar21 = CONCAT22(CONCAT11(bVar17,bVar17),CONCAT11(bVar17,bVar17));
        if (DVar7 != 0) {
          if (0x3f < DVar7) {
            uVar18 = 0x20;
            uVar16 = uVar14;
            do {
              uVar15 = (int)uVar16 + 0x40;
              uVar14 = (ulonglong)uVar15;
              puVar2 = (uint *)((longlong)lpBuffer + uVar16);
              uVar1 = puVar2[1];
              uVar4 = puVar2[2];
              uVar5 = puVar2[3];
              puVar3 = (uint *)((longlong)lpBuffer + uVar16);
              *puVar3 = *puVar2 ^ uVar21;
              puVar3[1] = uVar1 ^ uVar21;
              puVar3[2] = uVar4 ^ uVar21;
              puVar3[3] = uVar5 ^ uVar21;
              puVar2 = (uint *)((ulonglong)(uVar18 - 0x10) + (longlong)lpBuffer);
              uVar1 = puVar2[1];
              uVar4 = puVar2[2];
              uVar5 = puVar2[3];
              puVar3 = (uint *)((ulonglong)(uVar18 - 0x10) + (longlong)lpBuffer);
              *puVar3 = *puVar2 ^ uVar21;
              puVar3[1] = uVar1 ^ uVar21;
              puVar3[2] = uVar4 ^ uVar21;
              puVar3[3] = uVar5 ^ uVar21;
              puVar2 = (uint *)((ulonglong)uVar18 + (longlong)lpBuffer);
              uVar1 = puVar2[1];
              uVar4 = puVar2[2];
              uVar5 = puVar2[3];
              puVar3 = (uint *)((ulonglong)uVar18 + (longlong)lpBuffer);
              *puVar3 = *puVar2 ^ uVar21;
              puVar3[1] = uVar1 ^ uVar21;
              puVar3[2] = uVar4 ^ uVar21;
              puVar3[3] = uVar5 ^ uVar21;
              uVar1 = uVar18 + 0x10;
              uVar18 = uVar18 + 0x40;
              puVar2 = (uint *)((ulonglong)uVar1 + (longlong)lpBuffer);
              uVar4 = puVar2[1];
              uVar5 = puVar2[2];
              uVar6 = puVar2[3];
              puVar3 = (uint *)((ulonglong)uVar1 + (longlong)lpBuffer);
              *puVar3 = *puVar2 ^ uVar21;
              puVar3[1] = uVar4 ^ uVar21;
              puVar3[2] = uVar5 ^ uVar21;
              puVar3[3] = uVar6 ^ uVar21;
              uVar16 = uVar14;
            } while (uVar15 < (DVar7 & 0xffffffc0));
            if (DVar7 <= uVar15) goto LAB_1400012d5;
          }
          pbVar13 = (byte *)(uVar14 + (longlong)lpBuffer);
          uVar14 = (ulonglong)(DVar7 - (int)uVar14);
          do {
            *pbVar13 = *pbVar13 ^ bVar17;
            pbVar13 = pbVar13 + 1;
            uVar14 = uVar14 - 1;
          } while (uVar14 != 0);
        }
      }
    LAB_1400012d5:
      pvVar12 = BeginUpdateResourceA(param_1,0);
      if (pvVar12 != (HANDLE)0x0) {
        BVar9 = UpdateResourceA(pvVar12,(LPCSTR)0xa,(LPCSTR)0x65,0,lpBuffer,DVar8);
        EndUpdateResourceW(pvVar12,(uint)(BVar9 == 0));
    ...
```

##### 3. The Chain Structure
The chain runs approximately 21 times. Because each stage embeds the previous encrypted executable, the file size shrinks by ~13-14 KB per iteration until the logic terminates.

<br>

##### Key Insight
Since XOR is symmetric, decrypting the resource is identical to encrypting it. We don't need the actual ```stdin``` inputs if we have the binaries. We can brute-force the single-byte key (256 possibilities) for each stage by looking for the standard Windows executable header (```MZ``` or ```0x4D 0x5A```) at the start of the decrypted data.

<br>

##### Solution Script (Python)
Using ```pefile```, we can automate the extraction and decryption of the nested stages:

```Python
import pefile
import os
import shutil

def extract_and_decrypt(filename):
    try:
        pe = pefile.PE(filename)
    except Exception as e:
        print(f"  Failed to parse: {e}")
        return None, None

    if not hasattr(pe, 'DIRECTORY_ENTRY_RESOURCE'):
        print(f"  No resources found")
        return None, None

    for entry in pe.DIRECTORY_ENTRY_RESOURCE.entries:
        if entry.id == 0xA:
            for sub in entry.directory.entries:
                if sub.id == 0x65:
                    data = sub.directory.entries[0].data
                    rva = data.struct.OffsetToData
                    size = data.struct.Size
                    blob = pe.get_data(rva, size)
                    print(f"  Resource: {size} bytes")
                    for key in range(256):
                        dec = bytes(b ^ key for b in blob)
                        if dec[:2] == b'MZ':
                            print(f"  Key: 0x{key:02x} = {chr(key)!r}")
                            return dec, chr(key)
                    print("  No valid PE found for any key")
                    return None, None

    print("  Resource type 0xA/0x65 not found")
    return None, None

keys = []
current = "nucleus21.exe"
stage = 0

while True:
    print(f"\n[stage {stage}] {current}")
    dec, key = extract_and_decrypt(current)
    if dec is None:
        print("Chain ended.")
        break
    keys.append(key)
    next_file = f"stage_{stage}.exe"
    with open(next_file, "wb") as f:
        f.write(dec)
    print(f"  Saved → {next_file}")
    current = next_file
    stage += 1

print(f"\n{'='*40}")
print(f"Keys in order : {''.join(keys)}")
print(f"Keys reversed : {''.join(reversed(keys))}")
print(f"Total stages  : {stage}")
```

<br>

#### Execution Trace
 
Stage | File           | Resource size | Key char | Key hex
------|----------------|---------------|----------|---------
  0   | nucleus21.exe  | 289792 bytes  |    }     |  0x7d
  1   | stage_0.exe    | 275968 bytes  |    T     |  0x54
  2   | stage_1.exe    | 262144 bytes  |    a     |  0x61
  3   | stage_2.exe    | 248320 bytes  |    3     |  0x33
  4   | stage_3.exe    | 234496 bytes  |    N     |  0x4e
  5   | stage_4.exe    | 220672 bytes  |    _     |  0x5f
  6   | stage_5.exe    | 206848 bytes  |    5     |  0x35
  7   | stage_6.exe    | 193024 bytes  |    i     |  0x69
  8   | stage_7.exe    | 179200 bytes  |    _     |  0x5f
  9   | stage_8.exe    | 165376 bytes  |    a     |  0x61
 10   | stage_9.exe    | 151552 bytes  |    T     |  0x54
 11   | stage_10.exe   | 137728 bytes  |    4     |  0x34
 12   | stage_11.exe   | 123904 bytes  |    D     |  0x44
 13   | stage_12.exe   | 110080 bytes  |    C     |  0x43
 14   | stage_13.exe   |  96256 bytes  |    R     |  0x52
 15   | stage_14.exe   |  82432 bytes  |    {     |  0x7b
 16   | stage_15.exe   |  68608 bytes  |    m     |  0x6d
 17   | stage_16.exe   |  54784 bytes  |    e     |  0x65
 18   | stage_17.exe   |  40960 bytes  |    g     |  0x67
 19   | stage_18.exe   |  27136 bytes  |    i     |  0x69
 20   | stage_19.exe   |  13312 bytes  |    g     |  0x67
 21   | stage_20.exe   |  (no resource)| chain end|
 
Keys collected (forward): } T a 3 N _ 5 i _ a T 4 D C R { m e g i g
Keys reversed: g i g e m { R C D 4 T a _ i 5 _ N 3 a T }
:tada:

<br>

## Flag
:triangular_flag_on_post:
gigem{RCD4Ta_i5_N3aT}
:triangular_flag_on_post:

