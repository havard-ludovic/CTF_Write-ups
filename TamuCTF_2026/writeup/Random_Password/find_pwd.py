import random

random.seed(121728)
pool = [random.random() for _ in range(100000)]

target_pos = 5719

def consume_zero(pool, pos):
    time_elapsed = 0
    while time_elapsed < 5:
        time_elapsed += pool[pos]
        pos += 1
    return pos

def consume_one(pool, pos):
    time_elapsed = 0
    while time_elapsed < 17:
        time_elapsed += pool[pos]
        pos += 1
    return pos

# Precompute costs from each position
# cost0[p] = how many values consumed for a '0' bit starting at pos p
# This is too expensive to do for all positions, but we can do it lazily

# Use BFS/DP backwards or forward with pruning
# State: (bit_index, pool_pos) -> bool reachable
# But pool_pos can be up to ~8704, and bit_index up to 256 -> 256 * 9000 states

# Let's do forward DP: dp[pos] = set of bit counts that can reach this pos
# Actually: dp[bit] = set of possible positions after `bit` bits processed
# Start: dp[0] = {0}
# Transition: dp[i+1] = {consume_zero(pool, p) for p in dp[i]} | {consume_one(pool, p) for p in dp[i]}
# Goal: 5719 in dp[256]

# The number of reachable positions grows but stays manageable if we track paths

# Let's try DP with path tracking - but that's huge memory
# Alternative: BFS with pruning based on feasible range

# At bit i with current pos p:
# Min additional consumption: (256-i) * min_cost_per_bit
# Max additional consumption: (256-i) * max_cost_per_bit
# So p must satisfy: target_pos - max_add <= p <= target_pos - min_add

# Let's estimate min/max cost per bit
# Precompute some costs
test_positions = list(range(0, 6000, 1))
costs_zero = []
costs_one = []
for p in range(0, 100):
    costs_zero.append(consume_zero(pool, p) - p)
    costs_one.append(consume_one(pool, p) - p)

min_zero = min(costs_zero)
max_zero = max(costs_zero)
min_one = min(costs_one)
max_one = max(costs_one)
print(f"Zero bit costs: min={min_zero}, max={max_zero}, avg={sum(costs_zero)/len(costs_zero):.1f}")
print(f"One bit costs: min={min_one}, max={max_one}, avg={sum(costs_one)/len(costs_one):.1f}")

# DP approach: dp[i] = dict of {pos -> path_bits}
# Too memory-heavy for full paths, let's just track reachability and reconstruct

# Forward DP tracking reachable positions
from collections import defaultdict

# dp[pos] = bit_string to reach this pos after processing `i` bits
# Use dict: pos -> bits_list
dp = {0: []}

for i in range(256):
    remaining = 255 - i  # bits remaining after this step
    new_dp = {}
    
    for pos, path in dp.items():
        # Pruning: check if from this pos, we can reach target_pos in `remaining` more steps
        # (after choosing current bit, remaining steps remain)
        
        for bit, consume_fn in [('0', consume_zero), ('1', consume_one)]:
            new_pos = consume_fn(pool, pos)
            
            # Prune: can new_pos reach target_pos in `remaining` more steps?
            # We need: target_pos - new_pos to be achievable in `remaining` steps
            need = target_pos - new_pos
            if remaining == 0:
                if new_pos == target_pos:
                    new_dp[new_pos] = path + [bit]
            else:
                # Rough bounds (use conservative estimates)
                # Min per step ~6, max per step ~40
                if need >= remaining * 6 and need <= remaining * 40:
                    if new_pos not in new_dp:
                        new_dp[new_pos] = path + [bit]
    
    dp = new_dp
    if i % 50 == 0:
        print(f"Bit {i}: {len(dp)} reachable positions, range: {min(dp) if dp else 'N/A'}-{max(dp) if dp else 'N/A'}")
    
    if not dp:
        print(f"DP empty at bit {i}!")
        break

print(f"\nFinal dp positions: {list(dp.keys())}")
if target_pos in dp:
    bit_str = ''.join(dp[target_pos])
    password = hex(int(bit_str, 2))[2:].zfill(64)
    print(f"Password: {password}")
    print(f"Password length: {len(password)}")
