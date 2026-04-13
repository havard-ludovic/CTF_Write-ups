# pip install onnx numpy onnxruntime

import onnx
import numpy as np
from onnx import numpy_helper
import onnxruntime as ort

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
