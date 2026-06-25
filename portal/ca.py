import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import socket
import json
from crypto import elgamal

HOST = '127.0.0.1'
PORT = 15000

def run_ca():
    print("Generating CA root keypair (this may take a moment)...")
    pub_key, priv_key = elgamal.generate_keys(bits=256)
    print("CA Root Keypair generated.")
    
    # Save public key for clients
    with open('ca_public_key.json', 'w') as f:
        json.dump({"p": pub_key[0], "g": pub_key[1], "y": pub_key[2]}, f)
    print("Saved CA public key to ca_public_key.json")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"CA Server listening on {HOST}:{PORT}")
        
        while True:
            try:
                conn, addr = s.accept()
                with conn:
                    print(f"Connected by {addr}")
                    data = conn.recv(4096)
                    if not data:
                        continue
                    
                    request = json.loads(data.decode('utf-8'))
                    if request.get("action") == "sign_csr":
                        domain = request["domain"]
                        server_pub = request["public_key"] # [p, g, y]
                        
                        # Create certificate data string
                        cert_data = f"{domain}:{server_pub[0]}:{server_pub[1]}:{server_pub[2]}".encode('utf-8')
                        
                        # Sign the certificate data
                        signature = elgamal.sign(priv_key, cert_data)
                        
                        response = {
                            "domain": domain,
                            "public_key": server_pub,
                            "signature": signature
                        }
                        
                        conn.sendall(json.dumps(response).encode('utf-8'))
                        print(f"Issued certificate for {domain}")
            except Exception as e:
                print(f"Error handling request: {e}")

if __name__ == "__main__":
    run_ca()

