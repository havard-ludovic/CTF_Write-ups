import numpy as np
from scipy.signal import istft
import wave

filename = "numbers.txt"

with open(filename, "r") as f:
    lines = f.readlines()

data_lines = [l.strip() for l in lines if l.strip().startswith("(")]
values = [complex(l.strip()) for l in data_lines]

stft = np.array(values, dtype=np.complex64).reshape(129, 1380)

# ── ISTFT → reconstruct the audio ──────────────────────────────────────────
# nperseg = (129-1)*2 = 256
_, audio = istft(stft, nperseg=256, noverlap=128)
print(f"Audio length: {len(audio)} samples")

# Save as a WAV file
audio_norm = audio / np.max(np.abs(audio))
audio_int16 = (audio_norm * 32767).astype(np.int16)

with wave.open("output.wav", "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(22050)
    wf.writeframes(audio_int16.tobytes())
print("Saved: output.wav")