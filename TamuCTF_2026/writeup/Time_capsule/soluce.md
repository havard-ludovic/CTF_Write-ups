# [Time Capsule] - Write-up

---
**Catégorie :** Forensics
**Link :** 

---

## Introduction
<pre style="white-space: pre-wrap;"><code>
My friend Bob found an old drive of his with a bunch of images from his childhood dated back to 2007. You could almost call it a time capsule of sorts. To motivate people to go through the images, he has hidden a flag somewhere. Do you think you could try to find it for me?
</code></pre>

<br>

## Overview
The "Time Capsule" challenge presents a Linux disk image (ext4) supposedly containing childhood photos from 2007. However, the forensic objective is not within the visual content of the images themselves, but rather hidden within the filesystem metadata. By examining the **MACB (Modification, Access, Change, Birth)** timestamps of the files—including those that were deleted—we can extract a hidden sequence of bytes that forms the flag.

<br>

## Analysis
#### 1. Initial File Analysis
The provided file is a standard 64-bit ext4 filesystem.
```Bash
file time-capsule.img
time-capsule.img: Linux rev 1.0 ext4 filesystem data, UUID=53831e12-4f87-40e6-96f3-060db86e5d16 (extents) (64bit) (large files) (huge files)
```

Using fls from **The Sleuth Kit (TSK)**, we can list the directory contents. We find a folder named nostalgia containing 17 image files and three "Orphan" (deleted) files associated with Inodes 33, 34, and 35.

```Bash
fls -r time-capsule.img
d/d 13: home
+ d/d 14: bob
++ d/d 15: nostalgia
+++ r/r 16: memory_1.jpg
...
+++ r/r 32: memory_17.jpg
+ -/r * 33: OrphanFile-33
+ -/r * 34: OrphanFile-34
+ -/r * 35: OrphanFile-35
```

<br>

#### 2. Identifying the Temporal Anomaly
A deep dive into Inode 33 using istat reveals a suspicious discrepancy. While the challenge claims the files are from 2007, the deletion and modification timestamps are set to **March 2026**.

More importantly, the **atime (Access Time)** shows nanoseconds set to exactly zero (.000000000), a strong indicator that the timestamp was manually edited to store specific data.

#### 3. Extraction Strategy
The flag data is encoded in the seconds field of the **atime** for each Inode in the sequence (16 through 35). We use **debugfs** to extract the raw hexadecimal values of these timestamps.

Hex Extraction Command:
```Bash
for i in {16..35}; do
    printf "Inode $i: ";
    debugfs -R "stat <$i>" time-capsule.img | grep "atime:" | awk '{print $2}';
done
```

Output:
```
Inode 16: 0x4598b1d7
Inode 17: 0x4598b1d9
Inode 18: 0x4598b1d7
Inode 19: 0x4598b1d5
Inode 20: 0x4598b1dd
Inode 21: 0x4598b1eb
Inode 22: 0x4598b1d2
Inode 23: 0x4598b1e9
Inode 24: 0x4598b1d7
Inode 25: 0x4598b1a0
Inode 26: 0x4598b1de
Inode 27: 0x4598b1a3
Inode 28: 0x4598b1cf
Inode 29: 0x4598b1a3
Inode 30: 0x4598b1e2
Inode 31: 0x4598b1a4
Inode 32: 0x4598b1ed
Inode 33: 0x4598b1e2
Inode 34: 0x4598b1a4
Inode 35: 0x4598b1ed
```

<br>

#### 4. Decoding the Flag
By isolating the last byte of each hexadecimal value, we get a sequence of numbers. Since we know the flag starts with ```g``` (ASCII 103) and the first byte is ```0xd7``` (215), we calculate the offset: $215 - 103 = 112$.

Subtracting this constant offset from each extracted byte reveals the flag characters:
```Bash
python3 -c "h=[0xd7,0xd9,0xd7,0xd5,0xdd,0xeb,0xd2,0xe9,0xd7,0xa0,0xde,0xa3,0xcf,0xa3,0xe2,0xa4,0xed,0xe2,0xa4,0xed]; print(''.join([chr(x-112) for x in h]))"
```

Output:
```
gigem{byg0n3_3r4}r4}
```

Note : Les derniers caractères "r4}" sont des répétitions issues des inodes orphelins (fichiers supprimés).


:tada:

<br>

## Flag
:triangular_flag_on_post:
gigem{byg0n3_3r4}
:triangular_flag_on_post:

