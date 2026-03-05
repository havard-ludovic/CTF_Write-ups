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
