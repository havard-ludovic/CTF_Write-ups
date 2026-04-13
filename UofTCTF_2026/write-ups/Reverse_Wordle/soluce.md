# [Reverse Wordle] - Write-up

---
**Catégorie :** Misc
**Link :** https://github.com/UofTCTF/uoftctf-2026-chals-public/tree/main/reverse-wordle

---

<br>

## Introduction
<pre style="white-space: pre-wrap;"><code>
My friend said they always use the same starting word, can you help me find out what it is?

Submit the sha256 hash of the ALL CAPS word wrapped in the flag format uoftctf{...}
</code></pre>

<br>

## Overview

The goal of this misc challenge was to iterate through a dictionary of 5-letter words and find the one that produces the exact feedback patterns observed for the targets rebut (#1), crass (#67), and ditty (#1,336).

<br>

## Logic & Constraints

#### The Feedback Engine
In Wordle, the color logic is specific, especially regarding duplicate letters. If the target is DITTY and you guess TOOLS, only the first O might be yellow if there's only one O in the target. Our script must handle this accurately using a Counter.

<br>

#### Hard Mode Rules
Hard Mode introduces strict constraints for the second guess:

Green: If a letter was green, it must remain in that exact position.

Yellow: If a letter was yellow, it must appear somewhere in the next word (but not in the same spot).

Grey: These letters can be reused, but usually, we focus on ensuring the Green/Yellow constraints are met.

<br>

#### The Targets
Based on the Wordle archive:

Wordle 1: rebut
Wordle 67: crass
Wordle 1,336: ditty

<br>

## Final Exploit

```Python
from collections import Counter

# ===============================
# Wordle feedback exact
# ===============================

def feedback(guess, target):
    res = ["⬛"] * 5
    remaining = Counter(target)

    # Greens
    for i in range(5):
        if guess[i] == target[i]:
            res[i] = "🟩"
            remaining[guess[i]] -= 1

    # Yellows
    for i in range(5):
        if res[i] == "⬛" and remaining[guess[i]] > 0:
            res[i] = "🟨"
            remaining[guess[i]] -= 1

    return "".join(res)


# ===============================
# Hard Mode check
# ===============================

def respects_hard_mode(prev_guess, prev_fb, new_guess):
    for i in range(5):
        if prev_fb[i] == "🟩" and new_guess[i] != prev_guess[i]:
            return False
        if prev_fb[i] == "🟨" and new_guess[i] == prev_guess[i]:
            return False

    # all yellow letters must appear somewhere
    required = [
        prev_guess[i] for i in range(5)
        if prev_fb[i] == "🟨"
    ]
    for c in required:
        if c not in new_guess:
            return False

    return True


# ===============================
# Wordle definitions (CTF)
# ===============================

wordles = [
    {
        "target": "rebut",
        "guesses": ["?????", "rebut"],
        "feedbacks": ["⬛⬛🟨⬛🟨", "🟩🟩🟩🟩🟩"]
    },
    {
        "target": "crass",
        "guesses": ["?????", "crass"],
        "feedbacks": ["🟨⬛⬛⬛⬛", "🟩🟩🟩🟩🟩"]
    },
    {
        "target": "ditty",
        "guesses": ["?????", "ditty"],
        "feedbacks": ["⬛⬛⬛🟨⬛", "🟩🟩🟩🟩🟩"]
    }
]


# ===============================
# Validation of a candidate word
# ===============================

def valid_candidate(word):
    for w in wordles:
        prev_guess = word
        prev_fb = feedback(word, w["target"])

        if prev_fb != w["feedbacks"][0]:
            return False

        # check hard mode for final guess
        final_guess = w["target"]
        if not respects_hard_mode(prev_guess, prev_fb, final_guess):
            return False

    return True


# ===============================
# Wordle Dictionary
# ===============================

with open("wordle_words.txt") as f:
    words = [w.strip().lower() for w in f if len(w.strip()) == 5]


solutions = [w for w in words if valid_candidate(w)]
print("Solution(s) :", solutions)

```

The script give us the solution:
Solution(s) : ['squib']  :tada:

All that remains is to obtain the sha256 hash of the word "SQUIB"

:triangular_flag_on_post:Flag: uoftctf{64b28ded00856c89688f8376f58af02dc941535cbb0b94ad758d2a77b2468646}:triangular_flag_on_post:

