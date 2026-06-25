import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import json
import secrets
from crypto import elgamal, chacha20, ecdh, kdf

CA_HOST = '127.0.0.1'
CA_PORT = 15000
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 15001
DOMAIN = "login.portal.local"

def get_certificate(pub_key):
    print("Requesting certificate from CA...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((CA_HOST, CA_PORT))
        request = {
            "action": "sign_csr",
            "domain": DOMAIN,
            "public_key": pub_key
        }
        s.sendall(json.dumps(request).encode('utf-8'))
        data = s.recv(4096)
        cert = json.loads(data.decode('utf-8'))
        print("Received certificate from CA.")
        return cert

def run_server():
    print("Generating Server ElGamal keypair...")
    pub_key, priv_key = elgamal.generate_keys(bits=256)
    
    # Get certificate from CA
    try:
        certificate = get_certificate(pub_key)
    except ConnectionRefusedError:
        print("Could not connect to CA. Make sure ca.py is running.")
        return

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((SERVER_HOST, SERVER_PORT))
        s.listen()
        print(f"Secure Portal Server listening on {SERVER_HOST}:{SERVER_PORT}")
        
        while True:
            try:
                conn, addr = s.accept()
                with conn:
                    print(f"\n--- New connection from {addr} ---")
                    
                    # 1. Send Certificate and Ephemeral ECDH key
                    ecdh_pub, ecdh_priv = ecdh.generate_keypair()
                    ecdh_data = f"{ecdh_pub[0]}:{ecdh_pub[1]}".encode('utf-8')
                    ecdh_sig = elgamal.sign(priv_key, ecdh_data)
                    
                    server_hello = {
                        "certificate": certificate,
                        "ecdh_pub": ecdh_pub,
                        "ecdh_sig": ecdh_sig
                    }
                    conn.sendall(json.dumps(server_hello).encode('utf-8'))
                    
                    # 2. Receive client ECDH public key
                    data = conn.recv(4096)
                    if not data: continue
                    
                    client_hello = json.loads(data.decode('utf-8'))
                    client_ecdh_pub = tuple(client_hello['ecdh_pub'])
                    
                    # Derive session key
                    shared_secret = ecdh.compute_shared_secret(ecdh_priv, client_ecdh_pub)
                    chacha_key = kdf.derive_key(shared_secret)
                    print(f"Derived ChaCha20 Key ({len(chacha_key)} bytes): {chacha_key.hex()}")
                    
                    # 3. Secure communication loop using ChaCha20
                    nonce = secrets.token_bytes(12) # Generate a nonce for server->client
                    conn.sendall(nonce)
                    
                    client_nonce = conn.recv(12)
                    
                    # Receive encrypted message
                    enc_msg = conn.recv(4096)
                    msg = chacha20.decrypt(chacha_key, client_nonce, enc_msg)
                    print(f"Client securely says: {msg.decode('utf-8')}")
                    
                    # Reply securely
                    reply = b"Welcome to the Secure Login Portal!"
                    enc_reply = chacha20.encrypt(chacha_key, nonce, reply)
                    conn.sendall(enc_reply)
                    print("Sent encrypted reply.")
            except Exception as e:
                print(f"Error handling connection: {e}")

if __name__ == "__main__":
    run_server()
