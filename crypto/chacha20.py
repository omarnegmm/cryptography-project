import struct

def _rotl32(x, y):
    """Rotate left 32-bit integer."""
    return ((x << y) & 0xFFFFFFFF) | (x >> (32 - y))

def _quarter_round(x, a, b, c, d):
    """The ChaCha20 quarter round operation."""
    x[a] = (x[a] + x[b]) & 0xFFFFFFFF
    x[d] = _rotl32(x[d] ^ x[a], 16)
    x[c] = (x[c] + x[d]) & 0xFFFFFFFF
    x[b] = _rotl32(x[b] ^ x[c], 12)
    x[a] = (x[a] + x[b]) & 0xFFFFFFFF
    x[d] = _rotl32(x[d] ^ x[a], 8)
    x[c] = (x[c] + x[d]) & 0xFFFFFFFF
    x[b] = _rotl32(x[b] ^ x[c], 7)

def _chacha20_block(key, counter, nonce):
    """Generate a single 64-byte keystream block."""
    # Constants "expand 32-byte k"
    state = [
        0x61707865, 0x3320646e, 0x79622d32, 0x6b206574
    ]
    # Key (8 words)
    state.extend(struct.unpack('<8I', key))
    # Block counter (1 word)
    state.append(counter)
    # Nonce (3 words)
    state.extend(struct.unpack('<3I', nonce))
    
    working_state = list(state)
    # Round 1 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 2 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 3 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 4 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 5 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 6 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 7 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 8 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 9 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 10 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 11 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 12 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 13 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 14 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 15 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 16 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 17 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 18 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    # Round 19 (Column)
    _quarter_round(working_state, 0, 4, 8,  12)
    _quarter_round(working_state, 1, 5, 9,  13)
    _quarter_round(working_state, 2, 6, 10, 14)
    _quarter_round(working_state, 3, 7, 11, 15)
    # Round 20 (Diagonal)
    _quarter_round(working_state, 0, 5, 10, 15)
    _quarter_round(working_state, 1, 6, 11, 12)
    _quarter_round(working_state, 2, 7, 8,  13)
    _quarter_round(working_state, 3, 4, 9,  14)
    state[0] = (state[0] + working_state[0]) & 0xFFFFFFFF
    state[1] = (state[1] + working_state[1]) & 0xFFFFFFFF
    state[2] = (state[2] + working_state[2]) & 0xFFFFFFFF
    state[3] = (state[3] + working_state[3]) & 0xFFFFFFFF
    state[4] = (state[4] + working_state[4]) & 0xFFFFFFFF
    state[5] = (state[5] + working_state[5]) & 0xFFFFFFFF
    state[6] = (state[6] + working_state[6]) & 0xFFFFFFFF
    state[7] = (state[7] + working_state[7]) & 0xFFFFFFFF
    state[8] = (state[8] + working_state[8]) & 0xFFFFFFFF
    state[9] = (state[9] + working_state[9]) & 0xFFFFFFFF
    state[10] = (state[10] + working_state[10]) & 0xFFFFFFFF
    state[11] = (state[11] + working_state[11]) & 0xFFFFFFFF
    state[12] = (state[12] + working_state[12]) & 0xFFFFFFFF
    state[13] = (state[13] + working_state[13]) & 0xFFFFFFFF
    state[14] = (state[14] + working_state[14]) & 0xFFFFFFFF
    state[15] = (state[15] + working_state[15]) & 0xFFFFFFFF
        
    return struct.pack('<16I', *state)

def encrypt(key: bytes, nonce: bytes, plaintext: bytes, initial_counter: int = 1) -> bytes:
    """
    Encrypt plaintext using ChaCha20 stream cipher.
    Key must be exactly 32 bytes.
    Nonce must be exactly 12 bytes.
    """
    if len(key) != 32:
        raise ValueError("Key must be exactly 32 bytes")
    if len(nonce) != 12:
        raise ValueError("Nonce must be exactly 12 bytes")
        
    out = bytearray()
    for j in range(0, len(plaintext), 64):
        block = _chacha20_block(key, initial_counter + (j // 64), nonce)
        chunk = plaintext[j:j+64]
        for i, b in enumerate(chunk):
            out.append(b ^ block[i])
    return bytes(out)

def decrypt(key: bytes, nonce: bytes, ciphertext: bytes, initial_counter: int = 1) -> bytes:
    """
    Decrypt ciphertext using ChaCha20 (identical to encryption).
    """
    return encrypt(key, nonce, ciphertext, initial_counter)
