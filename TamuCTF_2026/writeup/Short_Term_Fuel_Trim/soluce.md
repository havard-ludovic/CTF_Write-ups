# [Short Term Fuel Trim] - Write-up

---
**Catégorie :** Misc
**Link :** 

---

## Introduction
<pre style="white-space: pre-wrap;"><code>
Some stupid numbers or something. Not really sure what they're for, maybe you can figure it out?

NOTE: The flag is fully lowercase!

HINT: the flag contains the letter 'i'
</code></pre>


<br>

## Overview
This challenge provides a text file containing 178,020 complex numbers. The header explicitly defines the data as a Short-Time Fourier Transform (STFT) with a shape of (129, 1380). Unlike a standard spectrogram which only provides magnitude (real numbers), this dataset includes phase information (complex numbers), allowing for a near-perfect reconstruction of the original audio signal.

<br>

## Analysis
#### 1. Data Analysis
The dimensions provided in the header, ```(129, 1380)```, represent:
- **129 Frequency Bins**: This implies a window size ($nperseg$) of $256$ (calculated as $(129 - 1) \times 2$).
- **1380 Time Frames**: The duration of the audio.
- **Complex64 Type**: Since the numbers are in the format ```(real+imaginaryj)```, we have access to both the amplitude and the phase of the signal at every point in time and frequency.

<br>

#### 2. Methodology: Inverse STFT (ISTFT)
The key to solving this challenge is the **Inverse Short-Time Fourier Transform (ISTFT)**. While a Fourier Transform moves a signal from the time domain to the frequency domain, the ISTFT reverses this process.Because we have the complex values, we do not need to estimate the phase (using algorithms like Griffin-Lim); we can simply mathematically invert the transform to hear the original sound.

<br>

#### 3. Implementation
I developed a Python solver using numpy for data parsing and scipy.signal for the signal processing.

```Python
import numpy as np
from scipy.signal import istft
import wave

# 1. Parse the complex numbers from the text file
filename = "numbers.txt"

with open(filename, "r") as f:
    lines = f.readlines()

data_lines = [l.strip() for l in lines if l.strip().startswith("(")]
values = [complex(l.strip()) for l in data_lines]

# 2. Reshape into the STFT matrix (Frequency x Time)
stft_matrix = np.array(values, dtype=np.complex64).reshape(129, 1380)

# 3. Perform the Inverse STFT
# nperseg is derived from the number of frequency bins (129)
_, audio = istft(stft_matrix, nperseg=256, noverlap=128)

# 4. Normalize and export as a WAV file
audio_norm = audio / np.max(np.abs(audio))
audio_int16 = (audio_norm * 32767).astype(np.int16)

with wave.open("output.wav", "w") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(22050)
    wf.writeframes(audio_int16.tobytes())
print("Saved: output.wav")
```

<br>

#### 4. Flag Recovery
Upon playing recovered_flag.wav, a synthesized voice reads out the flag. For higher accuracy, the audio was passed through a transcription tool (https://transcribe.org/).
- **Audio Content**: A voice spelling out the flag characters.
- **Note**: The hint confirmed the flag is fully lowercase and includes the letter 'i'.

:tada:

<br>

## Flag
:triangular_flag_on_post:
gigem{fft_is_50_0p}
:triangular_flag_on_post:

