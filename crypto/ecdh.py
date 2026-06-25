import secrets
from .utils import mod_inverse
from . import kdf, chacha20

# secp256r1 (P-256) parameters
P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
A = P - 3
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
G_X = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
G_Y = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551

def point_add(p1, p2):
    """Add two points on the elliptic curve."""
    if p1 is None:
        return p2
    if p2 is None:
        return p1

    x1, y1 = p1
    x2, y2 = p2

    if x1 == x2 and y1 != y2:
        return None # Point at infinity

    if x1 == x2:
        # Point doubling
        if y1 == 0:
            return None
        s = ((3 * x1 * x1 + A) * mod_inverse(2 * y1, P)) % P
    else:
        # Point addition
        s = ((y1 - y2) * mod_inverse((x1 - x2) % P, P)) % P

    x3 = (s * s - x1 - x2) % P
    y3 = (s * (x1 - x3) - y1) % P

    return (x3, y3)

def point_mul(k, point):
    """Multiply a point by a scalar using double-and-add."""
    result = None
    addend = point

    while k:
        if k & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        k >>= 1

    return result

def generate_keypair():
    """Generate an ECDH keypair."""
    private_key = secrets.randbelow(N - 1) + 1
    public_key = point_mul(private_key, (G_X, G_Y))
    return public_key, private_key

def compute_shared_secret(private_key, peer_public_key):
    """Compute the ECDH shared secret."""
    shared_point = point_mul(private_key, peer_public_key)
    if shared_point is None:
        raise ValueError("Invalid public key: resulting point is at infinity")
    # Return the x-coordinate of the shared point as bytes
    return shared_point[0].to_bytes(32, 'big')

def encrypt(peer_public_key, message: bytes) -> tuple:
    """
    Encrypt a message using ECIES (Elliptic Curve Integrated Encryption Scheme).
    Generates an ephemeral ECDH keypair, derives a shared key via KDF, and encrypts with ChaCha20.
    
    Args:
        peer_public_key: The recipient's ECDH public key (x, y tuple).
        message: The plaintext bytes to encrypt.
        
    Returns:
        (ephemeral_public_key, nonce, ciphertext)
    """
    # 1. Generate an ephemeral keypair
    eph_pub, eph_priv = generate_keypair()
    
    # 2. Compute shared secret
    shared_secret = compute_shared_secret(eph_priv, peer_public_key)
    
    # 3. Derive symmetric key
    sym_key = kdf.derive_key(shared_secret)
    
    # 4. Encrypt message using ChaCha20
    nonce = secrets.token_bytes(12)
    ciphertext = chacha20.encrypt(sym_key, nonce, message)
    
    return eph_pub, nonce, ciphertext

def decrypt(private_key, ephemeral_public_key, nonce: bytes, ciphertext: bytes) -> bytes:
    """
    Decrypt an ECIES encrypted message.
    
    Args:
        private_key: The recipient's ECDH private key (integer).
        ephemeral_public_key: The sender's ephemeral ECDH public key.
        nonce: The 12-byte ChaCha20 nonce.
        ciphertext: The encrypted message bytes.
        
    Returns:
        The decrypted plaintext bytes.
    """
    # 1. Reconstruct shared secret
    shared_secret = compute_shared_secret(private_key, ephemeral_public_key)
    
    # 2. Derive the same symmetric key
    sym_key = kdf.derive_key(shared_secret)
    
    # 3. Decrypt message using ChaCha20
    plaintext = chacha20.decrypt(sym_key, nonce, ciphertext)
    
    return plaintext
