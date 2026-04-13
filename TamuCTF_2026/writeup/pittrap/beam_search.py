# pip install onnx numpy onnxruntime

import onnxruntime as ort
import numpy as np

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
