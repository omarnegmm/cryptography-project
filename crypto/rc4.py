class RC4:
    def __init__(self, key: bytes):
        """
        Key-Scheduling Algorithm (KSA)
        Initializes the permutation in the array "S" based on the key.
        """
        if not key:
            raise ValueError("Key cannot be empty")
            
        self.S = list(range(256))
        j = 0
        key_len = len(key)
        for i in range(256):
            j = (j + self.S[i] + key[i % key_len]) % 256
            self.S[i], self.S[j] = self.S[j], self.S[i]
            
    def process(self, data: bytes) -> bytes:
        """
        Pseudo-Random Generation Algorithm (PRGA)
        Generates keystream and XORs it with the input data.
        Since RC4 is a symmetric stream cipher, encryption and decryption 
        use this exact same process.
        """
        # We copy the state so that the same RC4 instance can be used 
        # multiple times from the start, though in practice new keys/nonces
        # are generated per message.
        S = self.S[:]
        i = 0
        j = 0
        
        out = bytearray()
        for b in data:
            i = (i + 1) % 256
            j = (j + S[i]) % 256
            S[i], S[j] = S[j], S[i]
            k = S[(S[i] + S[j]) % 256]
            out.append(b ^ k)
            
        return bytes(out)

def encrypt(key: bytes, plaintext: bytes) -> bytes:
    """Encrypt plaintext using RC4."""
    cipher = RC4(key)
    return cipher.process(plaintext)

def decrypt(key: bytes, ciphertext: bytes) -> bytes:
    """Decrypt ciphertext using RC4 (identical to encryption)."""
    cipher = RC4(key)
    return cipher.process(ciphertext)
