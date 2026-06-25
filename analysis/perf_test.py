import sys
import os
import time
import tracemalloc
import secrets

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from crypto import rc4, chacha20, elgamal

def measure_symmetric(name, encrypt_func, decrypt_func, key_args, data_size=1024*1024):
    print(f"\n--- Testing {name} ({data_size//1024} KB) ---")
    data = secrets.token_bytes(data_size)
    
    # Encrypt
    tracemalloc.start()
    start = time.time()
    ciphertext = encrypt_func(*key_args, data)
    enc_time = time.time() - start
    _, peak_mem_enc = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    # Decrypt
    tracemalloc.start()
    start = time.time()
    decrypted = decrypt_func(*key_args, ciphertext)
    dec_time = time.time() - start
    _, peak_mem_dec = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    assert decrypted == data, f"{name} decryption failed!"
    
    print(f"Encryption Time: {enc_time:.4f}s")
    print(f"Decryption Time: {dec_time:.4f}s")
    print(f"Peak Memory (Enc): {peak_mem_enc / 1024:.2f} KB")
    print(f"Peak Memory (Dec): {peak_mem_dec / 1024:.2f} KB")
    print(f"Ciphertext Size: {len(ciphertext)} bytes")

def measure_asymmetric(bits=256):
    print(f"\n--- Testing ElGamal ({bits}-bit) ---")
    data = secrets.token_bytes(30) # small session key (max 31 bytes for 256-bit prime)
    
    tracemalloc.start()
    start = time.time()
    pub, priv = elgamal.generate_keys(bits)
    kg_time = time.time() - start
    _, kg_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    tracemalloc.start()
    start = time.time()
    c1, c2 = elgamal.encrypt(pub, data)
    enc_time = time.time() - start
    _, enc_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    tracemalloc.start()
    start = time.time()
    decrypted = elgamal.decrypt(priv, (c1, c2))
    dec_time = time.time() - start
    _, dec_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    # Ensure bytes are identical (padding might be needed if leading zeros were dropped in int conversion)
    dec_padded = decrypted.rjust(len(data), b'\x00')
    assert dec_padded == data, "ElGamal decryption failed!"
    
    print(f"Key Gen Time: {kg_time:.4f}s (Peak Mem: {kg_mem / 1024:.2f} KB)")
    print(f"Encryption Time: {enc_time:.4f}s (Peak Mem: {enc_mem / 1024:.2f} KB)")
    print(f"Decryption Time: {dec_time:.4f}s (Peak Mem: {dec_mem / 1024:.2f} KB)")
    size_c1 = (c1.bit_length() + 7) // 8
    size_c2 = (c2.bit_length() + 7) // 8
    print(f"Ciphertext Size: {size_c1 + size_c2} bytes")



if __name__ == "__main__":
    rc4_key = secrets.token_bytes(16)
    measure_symmetric("RC4", rc4.encrypt, rc4.decrypt, (rc4_key,))
    
    chacha_key = secrets.token_bytes(32)
    chacha_nonce = secrets.token_bytes(12)
    measure_symmetric("ChaCha20", chacha20.encrypt, chacha20.decrypt, (chacha_key, chacha_nonce))
    
    measure_asymmetric(256)
    measure_asymmetric(512)
