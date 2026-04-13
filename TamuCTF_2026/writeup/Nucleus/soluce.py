# pip install pefile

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
