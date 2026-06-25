import random
from .utils import generate_safe_prime, find_primitive_root, mod_inverse, custom_hash, xgcd

def generate_keys(bits=512):
    """
    Generate ElGamal public and private keys.
    Returns:
        public_key: (p, g, y)
        private_key: (p, g, x)
    """
    p, q = generate_safe_prime(bits)
    g = find_primitive_root(p, q)
    x = random.randrange(2, p - 2) # Private key
    y = pow(g, x, p) # Public key
    return (p, g, y), (p, g, x)

def encrypt_int(public_key, m: int) -> tuple:
    p, g, y = public_key
    if m >= p:
        raise ValueError("Message is too large for the key size.")
        
    k = random.randrange(2, p - 2)
    c1 = pow(g, k, p)
    c2 = (m * pow(y, k, p)) % p
    return c1, c2

def decrypt_int(private_key, ciphertext: tuple) -> int:
    p, g, x = private_key
    c1, c2 = ciphertext
    s = pow(c1, x, p)
    s_inv = mod_inverse(s, p)
    m = (c2 * s_inv) % p
    return m

def encrypt(public_key, data: bytes) -> tuple:
    """Encrypt bytes using ElGamal. Suitable for small session keys."""
    m = int.from_bytes(data, 'big')
    return encrypt_int(public_key, m)

def decrypt(private_key, ciphertext: tuple) -> bytes:
    """Decrypt ElGamal ciphertext back to bytes."""
    m = decrypt_int(private_key, ciphertext)
    byte_len = (m.bit_length() + 7) // 8
    if byte_len == 0:
        byte_len = 1
    return m.to_bytes(byte_len, 'big')

def sign(private_key, message: bytes) -> tuple:
    """Generate an ElGamal signature for the given message bytes."""
    p, g, x = private_key
    h = custom_hash(message) % (p - 1)
    
    while True:
        k = random.randrange(2, p - 2)
        if xgcd(k, p - 1)[0] == 1:
            break
            
    r = pow(g, k, p)
    k_inv = mod_inverse(k, p - 1)
    s = ((h - x * r) * k_inv) % (p - 1)
    
    if s < 0:
        s += p - 1
        
    return (r, s)

def verify(public_key, message: bytes, signature: tuple) -> bool:
    """Verify an ElGamal signature."""
    p, g, y = public_key
    r, s = signature
    if not (0 < r < p and 0 < s < p - 1):
        return False
        
    h = custom_hash(message) % (p - 1)
    
    v1 = (pow(y, r, p) * pow(r, s, p)) % p
    v2 = pow(g, h, p)
    
    return v1 == v2
