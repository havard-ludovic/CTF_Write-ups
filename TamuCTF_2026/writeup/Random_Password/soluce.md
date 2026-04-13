# [Pittrap] - Write-up

---
**Catégorie :** Misc
**Link :** 

---

## Introduction
```
don't fall for the oldest trick in the book
```

<br>

## Overview
The "pittrap" challenge presents an ONNX (Open Neural Network Exchange) model that acts as a black-box validator for the flag. The title refers to a common pitfall in machine learning: Local Maxima. The model is specifically designed to mislead simple optimization algorithms (like a basic greedy search), trapping them in "almost correct" strings that fail to reach the necessary global threshold.

<br>

## Analysis
#### 1. Architectural Analysis (archi_modele.py)

The first step was to understand what we were dealing with. I wrote ```archi_modele.py``` to inspect the ONNX graph.

```Python
model = onnx.load("gigem.onnx")
weights = {init.name: numpy_helper.to_array(init) for init in model.graph.initializer}

print("Inputs:")
session = ort.InferenceSession("gigem.onnx")
for inp in session.get_inputs():
    print(f"  {inp.name}: {inp.shape} {inp.type}")

print("\nInitializers (weight):")
for init in model.graph.initializer:
    arr = numpy_helper.to_array(init)
    print(f"  {init.name}: shape={arr.shape} dtype={arr.dtype}")
```

Output
```
Inputs:
  input_ids: ['batch_size', 48] tensor(int64)

Initializers (poids):
  embed.weight: shape=(256, 64) dtype=float32
  conv.weight: shape=(128, 64, 3) dtype=float32
  conv.bias: shape=(128,) dtype=float32
  fc1.weight: shape=(64, 6144) dtype=float32
  fc1.bias: shape=(64,) dtype=float32
  fc2.weight: shape=(1, 64) dtype=float32
  fc2.bias: shape=(1,) dtype=float32
  val_3: shape=(1,) dtype=int64
```

Input: Fixed at 48 tokens (ASCII).

Core: A Dilated Conv1d (dilation=2). This is the "trap": because of the dilation, each character's score depends on characters further down the string, making a simple one-by-one character guess unreliable.

Output: A single float (the score).

<br>

#### 2. Escaping the Trap: Beam Search (beam_search.py)
A simple greedy search gets stuck immediately. To solve this, I developed a Beam Search script with a width of 200. Instead of keeping only the "best" character, it tracks the 200 most likely paths simultaneously.

```Python
session = ort.InferenceSession("gigem.onnx")
FLAG_LEN = 48

def score_full(seq):
    padded = (seq + [ord('a')] * FLAG_LEN)[:FLAG_LEN]
    inp = np.array([padded], dtype=np.int64)
    return float(session.run(None, {"input_ids": inp})[0][0])

prefix = list(b"gigem{")
charset = "abcdefghijklmnopqrstuvwxyz0123456789_'"
BEAM_WIDTH = 200

beams = [(prefix, -999.0)]

for pos in range(FLAG_LEN - len(prefix) - 1):  # -1 to reserve the position of }
    candidates = []
    for beam_seq, _ in beams:
        for c in charset:
            new_seq = beam_seq + [ord(c)]
            # Always end with } for scoring
            test = (new_seq + [ord('}')] + [ord('a')] * FLAG_LEN)[:FLAG_LEN]
            s = score_full(test)
            candidates.append((new_seq, s))
    candidates.sort(key=lambda x: x[1], reverse=True)
    beams = candidates[:BEAM_WIDTH]
    best_seq, best_score = beams[0]
    current = ''.join(chr(c) for c in best_seq) + '}'
    print(f"pos {pos:2d} score={best_score:8.4f}: {current}")

print(f"\nTop 5 results:")
for seq, s in beams[:5]:
    flag = ''.join(chr(c) for c in seq) + '}'
    print(f"  {s:.4f}: {flag}")
```

Output
```
...
Top 5 results:
  79.2178: gigem{judfTc_tShdtqe8local_max_and_ubll_be_fine}
  79.2054: gigem{judfTc_tShdZ8e8local_max_and_ubll_be_fine}
  79.1695: gigem{judfTc_tShdz8e8local_max_and_ubll_be_fine}
  79.0592: gigem{judfTc_tShqZ8e8local_max_and_ubll_be_fine}
  79.0233: gigem{judfTc_tShqz8e8local_max_and_ubll_be_fine}
```

Despite the Beam Search, the model's complexity still led to "hallucinated" characters that looked like English but weren't perfect. The first successful run gave me a template:
```gigem{judfTc_tShdtqe8local_max_and_ubll_be_fine}```

The suffixes ```local_max``` and ```be_fine``` were clearly stable, but the middle was still trapped in a local maximum.

<br>

#### 3. Iterative Refinement (bruteforce\.py)
The final stage of my strategy was an iterative refinement. I used bruteforce\.py to test every possible character at every position, using my previous best result as a "base."

```Python
# pip install onnx numpy onnxruntime

import onnxruntime as ort
import numpy as np

session = ort.InferenceSession("gigem.onnx")

def score(s):
    if len(s) != 48: return -999
    return float(session.run(None, {"input_ids": np.array([[ord(c) for c in s]], dtype=np.int64)})[0][0])

#base = "gigem{judfTc_tShdtqe8local_max_and_ubll_be_fine}"
#base = "gigem{just8cateh8t8e8local_max_and_u'll_be_fine}"
#base = "gigem{just_catch8the8local_max_and_u'll_be_fine}"
base = "gigem{just_catch_the_local_max_and_u'll_be_fine}"
charset = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPKRSTUVWXYZ0123456789_'"
base_score = score(base)

print(f"Base score: {base_score:.4f}: {base}\n")

for pos in range(6, 47):
    results = []
    for c in charset:
        candidate = base[:pos] + c + base[pos+1:]
        s = score(candidate)
        results.append((s, c, candidate))
    
    results.sort(reverse=True)
    best_s, best_c, best_flag = results[0]
    original_c = base[pos]
    
    top3 = [(c, round(s, 4)) for s, c, _ in results[:3]]
    marker = " ***" if best_c != original_c else ""
    print(f"pos {pos:2d} '{original_c}': best='{best_c}'({best_s:.4f}) top3={top3}{marker}")

```

I ran this process three times, manually fixing the flag as it became more readable and the score increased:

- Iteration 1: Started with the Beam Search output. Identified that ```judfTc``` was actually ```just_ca```....

Base: ```gigem{judfTc_tShdtqe8local_max_and_ubll_be_fine}```

- Iteration 2: Fixed obvious typos and tested the "yall" vs "u'll" logic.

Base: ```gigem{just8cateh8t8e8local_max_and_u'll_be_fine}```

- Iteration 3: Final polish to fix the underscores and the word "catch."

Base: ```gigem{just_catch_the_local_max_and_u'll_be_fine}```

Key Discovery: The "u'll" Trap
During the second iteration, I noticed that ```u'll``` (with an apostrophe) scored significantly higher than ```ubll``` or ```yall```. This proved the model was trained on specific English contractions.

Output from the final bruteforce\.py run:
```Python
pos 35 'y': best='u'(97.100)  # vs 94.74 for 'y' The model prefers 'u' over 'y'
pos 36 'a': best="'"(98.281)  # vs 94.74 for 'a' The model specifically wants the apostrophe
```
<br>

#### 4. Final Verification
After three rounds of refinement, the script confirmed a base score of 100.6753, which is the global maximum for this challenge.

:tada:

<br>

## Flag
:triangular_flag_on_post:
gigem{just_catch_the_local_max_and_u'll_be_fine}
:triangular_flag_on_post:

