from .utils import custom_hash

def derive_key(shared_secret: bytes, salt: bytes = b"", info: bytes = b"") -> bytes:
    """
    A simple custom Key Derivation Function (KDF).
    Uses the project's custom FNV-1a hash to implement an extract-and-expand
    pattern similar to HKDF.
    
    Args:
        shared_secret (bytes): The raw shared secret from ECDH.
        salt (bytes): Optional salt value.
        info (bytes): Optional context/application info.
        
    Returns:
        bytes: A 32-byte derived symmetric key.
    """
    # 1. Extract
    prk_int = custom_hash(salt + shared_secret)
    prk_bytes = prk_int.to_bytes(32, 'big')
    
    # 2. Expand
    # For a 32-byte key, we only need one iteration
    key_int = custom_hash(prk_bytes + info + b"\x01")
    
    return key_int.to_bytes(32, 'big')
