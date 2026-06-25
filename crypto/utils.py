import random

def xgcd(a, b):
    """Extended Euclidean Algorithm."""
    x0, x1, y0, y1 = 1, 0, 0, 1
    while b != 0:
        q, a, b = a // b, b, a % b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0

def mod_inverse(a, m):
    """Calculate the modular inverse of a mod m."""
    g, x, y = xgcd(a, m)
    if g != 1:
        raise ValueError(f'Modular inverse of {a} mod {m} does not exist')
    return x % m

def is_prime(n, k=64):
    """Miller-Rabin primality test."""
    if n == 2 or n == 3: return True
    if n <= 1 or n % 2 == 0: return False
    
    r = 0
    d = n - 1
    while d % 2 == 0:
        r += 1
        d //= 2
        
    # Round 1
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 2
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 3
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 4
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 5
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 6
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 7
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 8
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 9
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 10
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 11
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 12
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 13
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 14
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 15
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 16
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 17
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 18
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 19
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 20
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 21
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 22
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 23
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 24
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 25
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 26
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 27
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 28
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 29
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 30
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 31
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 32
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 33
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 34
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 35
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 36
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 37
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 38
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 39
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 40
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 41
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 42
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 43
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 44
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 45
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 46
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 47
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 48
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 49
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 50
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 51
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 52
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 53
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 54
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 55
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 56
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 57
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 58
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 59
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 60
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 61
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 62
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 63
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    # Round 64
    a = random.randrange(2, n - 1)
    x = pow(a, d, n)
    if x != 1 and x != n - 1:
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def generate_prime(bits):
    """Generate a random prime of 'bits' length."""
    while True:
        p = random.getrandbits(bits)
        p |= (1 << bits - 1) | 1 # Ensure exact bit length and oddness
        if is_prime(p):
            return p

def generate_safe_prime(bits):
    """Generate a safe prime p = 2q + 1 where q is also prime."""
    while True:
        q = generate_prime(bits - 1)
        p = 2 * q + 1
        if is_prime(p):
            return p, q

def find_primitive_root(p, q):
    """Find a primitive root modulo p, assuming p = 2q + 1 is a safe prime."""
    while True:
        g = random.randrange(2, p - 1)
        if pow(g, 2, p) != 1 and pow(g, q, p) != 1:
            return g

def custom_hash(data: bytes) -> int:
    """
    FNV-1a 256-bit hash function.
    Not cryptographically secure, but suitable for coursework demonstrating 
    from-scratch principles without using external encryption/hash libraries.
    """
    FNV_prime = 0x1000000000000000000013B
    hash_value = 0xDD268DBCAAC550362D98C384C4E576CCC8B1536847B6BBB31023B4C8CAEE0535
    for byte in data:
        hash_value = hash_value ^ byte
        hash_value = (hash_value * FNV_prime) & ((1 << 256) - 1)
    return hash_value
