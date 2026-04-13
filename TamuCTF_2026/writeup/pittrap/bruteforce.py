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
