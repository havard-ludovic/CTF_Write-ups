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