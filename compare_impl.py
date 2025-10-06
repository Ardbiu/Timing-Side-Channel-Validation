# compare_impl.py
# Toy comparators + input generator for timing experiments (lab use only).

SECRET = b"ORANGEPEEL"  # <-- You can change this if you want. Keep it ASCII bytes.

def naive_compare(guess: bytes, secret: bytes = SECRET) -> bool:
    """Early-exit comparison that leaks timing proportional to matching prefix."""
    if len(guess) != len(secret):
        return False
    for i in range(len(secret)):
        if guess[i] != secret[i]:
            return False
    return True

def consttime_compare(guess: bytes, secret: bytes = SECRET) -> bool:
    """Constant-time style comparison: fixed loop count; folds in length diff."""
    res = len(guess) ^ len(secret)
    g_len = len(guess)
    # Iterate exactly len(secret) steps regardless of mismatches
    for i in range(len(secret)):
        g = guess[i] if i < g_len else 0
        res |= (g ^ secret[i])
    return res == 0

def make_guess_with_prefix(prefix_len: int, secret: bytes = SECRET) -> bytes:
    """
    Return a guess with SAME LENGTH as secret:
      - first prefix_len bytes equal to the secret,
      - next byte differs,
      - remainder filled with 'X'.
      - if prefix_len == len(secret): exact match == secret
    """
    L = len(secret)
    assert 0 <= prefix_len <= L
    if prefix_len == L:
        return secret  # exact match (success case)
    out = bytearray(secret[:prefix_len])
    mismatch = secret[prefix_len] ^ 0x01  # flip a bit to force a mismatch
    out.append(mismatch)
    while len(out) < L:
        out.append(0x58)  # 'X'
    return bytes(out)
