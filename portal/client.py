import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import json
import secrets
from crypto import elgamal, chacha20, rc4, ecdh, kdf

SERVER_HOST = '127.0.0.1'
SERVER_PORT = 15001

def load_ca_pubkey():
    try:
        with open('ca_public_key.json', 'r') as f:
            data = json.load(f)
            return (data["p"], data["g"], data["y"])
    except FileNotFoundError:
        print("CA public key not found. Run ca.py first.")
        sys.exit(1)

def run_client():
    ca_pub_key = load_ca_pubkey()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(f"Connecting to {SERVER_HOST}:{SERVER_PORT}...")
        try:
            s.connect((SERVER_HOST, SERVER_PORT))
        except ConnectionRefusedError:
            print("Could not connect to server. Make sure server.py is running.")
            return
            
        # 1. Receive Server Hello
        data = s.recv(4096)
        server_hello = json.loads(data.decode('utf-8'))
        
        cert = server_hello['certificate']
        domain = cert['domain']
        server_pub = cert['public_key']
        signature = cert['signature']
        
        # Verify Certificate
        cert_data = f"{domain}:{server_pub[0]}:{server_pub[1]}:{server_pub[2]}".encode('utf-8')
        is_valid = elgamal.verify(ca_pub_key, cert_data, signature)
        
        if not is_valid:
            print("SECURITY ALERT: Invalid server certificate signature! Aborting connection.")
            return
            
        print(f"Certificate verified successfully for domain: {domain}")
        
        # Verify ECDH Key Signature
        server_ecdh_pub = tuple(server_hello['ecdh_pub'])
        ecdh_sig = tuple(server_hello['ecdh_sig'])
        ecdh_data = f"{server_ecdh_pub[0]}:{server_ecdh_pub[1]}".encode('utf-8')
        
        if not elgamal.verify(server_pub, ecdh_data, ecdh_sig):
            print("SECURITY ALERT: Invalid ECDH signature! Aborting connection.")
            return
            
        print("Server ephemeral ECDH key verified successfully.")
        
        # 2. Generate and send client ECDH key
        client_ecdh_pub, client_ecdh_priv = ecdh.generate_keypair()
        
        client_hello = {
            "ecdh_pub": client_ecdh_pub
        }
        s.sendall(json.dumps(client_hello).encode('utf-8'))
        
        # Derive session key
        shared_secret = ecdh.compute_shared_secret(client_ecdh_priv, server_ecdh_pub)
        chacha_key = kdf.derive_key(shared_secret)
        print(f"Derived ChaCha20 Key ({len(chacha_key)} bytes): {chacha_key.hex()}")
        
        # 3. Secure communication using ChaCha20
        server_nonce = s.recv(12)
        
        client_nonce = secrets.token_bytes(12)
        s.sendall(client_nonce)
        
        # Send a secure message
        msg = b"Hello, this is a secure login request."
        enc_msg = chacha20.encrypt(chacha_key, client_nonce, msg)
        s.sendall(enc_msg)
        print("Sent encrypted message to server.")
        
        # Receive secure reply
        enc_reply = s.recv(4096)
        reply = chacha20.decrypt(chacha_key, server_nonce, enc_reply)
        print(f"Server securely says: {reply.decode('utf-8')}")

        # 4. Local File Encryption Test (using RC4 as requested by requirements)
        print("\n--- Testing Local File Encryption with RC4 ---")
        test_file_data = b"This is a highly confidential document."
        rc4_key = secrets.token_bytes(16)
        
        encrypted_file = rc4.encrypt(rc4_key, test_file_data)
        print(f"Encrypted file data (hex): {encrypted_file.hex()}")
        
        decrypted_file = rc4.decrypt(rc4_key, encrypted_file)
        print(f"Decrypted file data: {decrypted_file.decode('utf-8')}")

if __name__ == "__main__":
    run_client()
