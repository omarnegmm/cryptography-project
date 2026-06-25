"""
Cryptography Suite GUI — FastAPI Backend
Manages CA, Server, Client processes and exposes REST + WebSocket endpoints.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
import json
import secrets
import socket
import threading
import time
from contextlib import asynccontextmanager
from queue import Queue, Empty
from typing import Optional

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
import tracemalloc

from crypto import elgamal, chacha20, rc4, ecdh, kdf

# ─────────────────────────────────────────────────────────────────────────────
# Global State
# ─────────────────────────────────────────────────────────────────────────────

class AppState:
    def __init__(self):
        self.ca_running = False
        self.server_running = False
        self.ca_thread: Optional[threading.Thread] = None
        self.server_thread: Optional[threading.Thread] = None
        self.ca_log_queue: list = []
        self.server_log_queue: list = []
        self.client_log_queue: list = []
        self.ca_stop_event = threading.Event()
        self.server_stop_event = threading.Event()
        # Keys cached in memory (for demo)
        self.ca_pub_key = None
        self.ca_priv_key = None
        self.server_pub_key = None

state = AppState()

# ─────────────────────────────────────────────────────────────────────────────
# CA Thread
# ─────────────────────────────────────────────────────────────────────────────

CA_HOST = '127.0.0.1'
CA_PORT = 15000
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 15001
DOMAIN = "login.portal.local"

def log(log_list: list, msg: str, level: str = "info"):
    ts = time.strftime("%H:%M:%S")
    log_list.append({"ts": ts, "msg": msg, "level": level})

def ca_thread_fn():
    log(state.ca_log_queue, "Generating CA root ElGamal keypair (256-bit)…", "info")
    try:
        state.ca_pub_key, state.ca_priv_key = elgamal.generate_keys(bits=256)
        p, g, y = state.ca_pub_key
        log(state.ca_log_queue, f"CA keypair generated.", "success")
        log(state.ca_log_queue, f"p = {hex(p)[:32]}…", "key")
        log(state.ca_log_queue, f"g = {g}", "key")
        log(state.ca_log_queue, f"y = {hex(y)[:32]}…", "key")

        # Save CA public key for client verification
        ca_pubkey_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ca_public_key.json')
        with open(ca_pubkey_path, 'w') as f:
            json.dump({"p": p, "g": g, "y": y}, f)
        log(state.ca_log_queue, "Saved ca_public_key.json", "success")
    except Exception as e:
        log(state.ca_log_queue, f"Key generation failed: {e}", "error")
        state.ca_running = False
        return

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((CA_HOST, CA_PORT))
        except OSError as e:
            log(state.ca_log_queue, f"Bind failed: {e}", "error")
            state.ca_running = False
            return
        s.listen()
        s.settimeout(1.0)
        log(state.ca_log_queue, f"CA listening on {CA_HOST}:{CA_PORT}", "success")

        while not state.ca_stop_event.is_set():
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            except Exception:
                break
            with conn:
                log(state.ca_log_queue, f"CSR received from {addr[0]}:{addr[1]}", "info")
                try:
                    data = conn.recv(8192)
                    if not data:
                        continue
                    req = json.loads(data.decode('utf-8'))
                    if req.get("action") == "sign_csr":
                        domain = req["domain"]
                        srv_pub = req["public_key"]
                        cert_data = f"{domain}:{srv_pub[0]}:{srv_pub[1]}:{srv_pub[2]}".encode()
                        sig = elgamal.sign(state.ca_priv_key, cert_data)
                        resp = {"domain": domain, "public_key": srv_pub, "signature": sig}
                        conn.sendall(json.dumps(resp).encode('utf-8'))
                        log(state.ca_log_queue, f"Certificate issued for '{domain}'", "success")
                except Exception as e:
                    log(state.ca_log_queue, f"Error: {e}", "error")

    log(state.ca_log_queue, "CA server stopped.", "info")
    state.ca_running = False

# ─────────────────────────────────────────────────────────────────────────────
# Server Thread
# ─────────────────────────────────────────────────────────────────────────────

def server_thread_fn():
    log(state.server_log_queue, "Generating Server ElGamal keypair…", "info")
    try:
        pub_key, priv_key = elgamal.generate_keys(bits=256)
        state.server_pub_key = pub_key
        p, g, y = pub_key
        log(state.server_log_queue, f"Server keypair generated.", "success")
        log(state.server_log_queue, f"y = {hex(y)[:32]}…", "key")
    except Exception as e:
        log(state.server_log_queue, f"Key generation failed: {e}", "error")
        state.server_running = False
        return

    # Get certificate from CA
    log(state.server_log_queue, "Requesting certificate from CA…", "info")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cs:
            cs.connect((CA_HOST, CA_PORT))
            req = {"action": "sign_csr", "domain": DOMAIN, "public_key": list(pub_key)}
            cs.sendall(json.dumps(req).encode('utf-8'))
            data = cs.recv(8192)
            certificate = json.loads(data.decode('utf-8'))
        log(state.server_log_queue, f"Certificate received for '{DOMAIN}'", "success")
        log(state.server_log_queue, f"Signature r = {hex(certificate['signature'][0])[:20]}…", "key")
    except ConnectionRefusedError:
        log(state.server_log_queue, "Cannot connect to CA. Start CA first!", "error")
        state.server_running = False
        return
    except Exception as e:
        log(state.server_log_queue, f"CA error: {e}", "error")
        state.server_running = False
        return

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((SERVER_HOST, SERVER_PORT))
        except OSError as e:
            log(state.server_log_queue, f"Bind failed (port in use?): {e}", "error")
            state.server_running = False
            return
        s.listen()
        s.settimeout(1.0)
        log(state.server_log_queue, f"Server listening on {SERVER_HOST}:{SERVER_PORT}", "success")

        while not state.server_stop_event.is_set():
            try:
                conn, addr = s.accept()
            except socket.timeout:
                continue
            except Exception:
                break

            with conn:
                log(state.server_log_queue, f"Client connected from {addr[0]}:{addr[1]}", "info")
                try:
                    # Send Server Hello
                    ecdh_pub, ecdh_priv = ecdh.generate_keypair()
                    ecdh_data = f"{ecdh_pub[0]}:{ecdh_pub[1]}".encode()
                    ecdh_sig = elgamal.sign(priv_key, ecdh_data)
                    server_hello = {
                        "certificate": certificate,
                        "ecdh_pub": list(ecdh_pub),
                        "ecdh_sig": list(ecdh_sig)
                    }
                    conn.sendall(json.dumps(server_hello).encode('utf-8'))
                    log(state.server_log_queue, "→ ServerHello sent (cert + ECDH pub + signature)", "info")

                    # Receive Client Hello
                    data = conn.recv(8192)
                    client_hello = json.loads(data.decode('utf-8'))
                    client_ecdh_pub = tuple(client_hello['ecdh_pub'])

                    # Derive session key
                    shared_secret = ecdh.compute_shared_secret(ecdh_priv, client_ecdh_pub)
                    chacha_key = kdf.derive_key(shared_secret)
                    log(state.server_log_queue, f"← ClientHello received (ECDH pub)", "info")
                    log(state.server_log_queue, f"Session key derived: {chacha_key.hex()[:32]}…", "key")

                    # Nonce exchange
                    nonce = secrets.token_bytes(12)
                    conn.sendall(nonce)
                    client_nonce = conn.recv(12)

                    # Receive encrypted message
                    enc_msg = conn.recv(8192)
                    msg = chacha20.decrypt(chacha_key, client_nonce, enc_msg)
                    log(state.server_log_queue, f"← Encrypted msg received ({len(enc_msg)} bytes)", "info")
                    log(state.server_log_queue, f"  Decrypted: \"{msg.decode('utf-8')}\"", "success")

                    # Reply
                    reply = b"Welcome to the Secure Login Portal!"
                    enc_reply = chacha20.encrypt(chacha_key, nonce, reply)
                    conn.sendall(enc_reply)
                    log(state.server_log_queue, f"→ Encrypted reply sent ({len(enc_reply)} bytes)", "success")
                except Exception as e:
                    log(state.server_log_queue, f"Session error: {e}", "error")

    log(state.server_log_queue, "Server stopped.", "info")
    state.server_running = False

# ─────────────────────────────────────────────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────────────────────────────────────────────

app = FastAPI(title="CryptoSuite GUI")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# ── CA endpoints ──────────────────────────────────────────────────────────────

@app.post("/api/ca/start")
def ca_start():
    if state.ca_running:
        return {"ok": False, "msg": "CA already running"}
    state.ca_stop_event.clear()
    state.ca_running = True
    t = threading.Thread(target=ca_thread_fn, daemon=True)
    state.ca_thread = t
    t.start()
    return {"ok": True}

@app.post("/api/ca/stop")
def ca_stop():
    state.ca_stop_event.set()
    return {"ok": True}

@app.get("/api/ca/status")
def ca_status():
    return {"running": state.ca_running}

# ── Server endpoints ──────────────────────────────────────────────────────────

@app.post("/api/server/start")
def server_start():
    if state.server_running:
        return {"ok": False, "msg": "Server already running"}
    state.server_stop_event.clear()
    state.server_running = True
    t = threading.Thread(target=server_thread_fn, daemon=True)
    state.server_thread = t
    t.start()
    return {"ok": True}

@app.post("/api/server/stop")
def server_stop():
    state.server_stop_event.set()
    return {"ok": True}

@app.get("/api/server/status")
def server_status():
    return {"running": state.server_running}

# ── Client endpoint ───────────────────────────────────────────────────────────

@app.post("/api/client/connect")
def client_connect():
    """Run a full client session and stream logs."""
    def run():
        log(state.client_log_queue, "Loading CA public key…", "info")
        ca_pubkey_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ca_public_key.json')
        try:
            with open(ca_pubkey_path) as f:
                d = json.load(f)
                ca_pub_key = (d["p"], d["g"], d["y"])
            log(state.client_log_queue, "CA public key loaded.", "success")
        except FileNotFoundError:
            log(state.client_log_queue, "ca_public_key.json not found. Start CA first!", "error")
            return

        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                log(state.client_log_queue, f"Connecting to {SERVER_HOST}:{SERVER_PORT}…", "info")
                s.connect((SERVER_HOST, SERVER_PORT))
                log(state.client_log_queue, "TCP connection established.", "success")

                # ServerHello
                data = s.recv(8192)
                server_hello = json.loads(data.decode('utf-8'))
                cert = server_hello['certificate']
                domain = cert['domain']
                server_pub = cert['public_key']
                signature = cert['signature']
                log(state.client_log_queue, f"← ServerHello received (domain: {domain})", "info")

                # Verify certificate
                cert_data = f"{domain}:{server_pub[0]}:{server_pub[1]}:{server_pub[2]}".encode()
                is_valid = elgamal.verify(tuple(ca_pub_key), cert_data, tuple(signature))
                if not is_valid:
                    log(state.client_log_queue, "⚠ INVALID certificate signature! Aborting.", "error")
                    return
                log(state.client_log_queue, "✓ Certificate signature VALID", "success")

                # Verify ECDH key signature
                server_ecdh_pub = tuple(server_hello['ecdh_pub'])
                ecdh_sig = tuple(server_hello['ecdh_sig'])
                ecdh_data = f"{server_ecdh_pub[0]}:{server_ecdh_pub[1]}".encode()
                if not elgamal.verify(tuple(server_pub), ecdh_data, ecdh_sig):
                    log(state.client_log_queue, "⚠ INVALID ECDH key signature! Aborting.", "error")
                    return
                log(state.client_log_queue, "✓ ECDH ephemeral key signature VALID", "success")

                # Generate client ECDH keypair
                client_ecdh_pub, client_ecdh_priv = ecdh.generate_keypair()
                s.sendall(json.dumps({"ecdh_pub": list(client_ecdh_pub)}).encode('utf-8'))
                log(state.client_log_queue, "→ ClientHello sent (ECDH pub)", "info")

                # Derive session key
                shared_secret = ecdh.compute_shared_secret(client_ecdh_priv, server_ecdh_pub)
                chacha_key = kdf.derive_key(shared_secret)
                log(state.client_log_queue, f"Session key derived via KDF: {chacha_key.hex()[:32]}…", "key")

                # Nonce exchange
                server_nonce = s.recv(12)
                client_nonce = secrets.token_bytes(12)
                s.sendall(client_nonce)

                # Send encrypted message
                msg = b"Hello, this is a secure login request."
                enc_msg = chacha20.encrypt(chacha_key, client_nonce, msg)
                s.sendall(enc_msg)
                log(state.client_log_queue, f"→ Encrypted msg sent ({len(enc_msg)} bytes, ChaCha20)", "info")

                # Receive reply
                enc_reply = s.recv(8192)
                reply = chacha20.decrypt(chacha_key, server_nonce, enc_reply)
                log(state.client_log_queue, f"← Encrypted reply received ({len(enc_reply)} bytes)", "info")
                log(state.client_log_queue, f"  Decrypted: \"{reply.decode('utf-8')}\"", "success")

                # RC4 local file encryption demo
                log(state.client_log_queue, "— RC4 local file encryption demo —", "info")
                test_data = b"This is a highly confidential document."
                rc4_key = secrets.token_bytes(16)
                encrypted = rc4.encrypt(rc4_key, test_data)
                decrypted = rc4.decrypt(rc4_key, encrypted)
                log(state.client_log_queue, f"RC4 key: {rc4_key.hex()}", "key")
                log(state.client_log_queue, f"Ciphertext: {encrypted.hex()}", "key")
                log(state.client_log_queue, f"Decrypted: \"{decrypted.decode()}\"", "success")
                log(state.client_log_queue, "✓ Full handshake + communication COMPLETE", "success")

        except ConnectionRefusedError:
            log(state.client_log_queue, "Connection refused. Start Server (and CA) first!", "error")
        except Exception as e:
            log(state.client_log_queue, f"Client error: {e}", "error")

    t = threading.Thread(target=run, daemon=True)
    t.start()
    return {"ok": True}

# ── Crypto Tool endpoints ─────────────────────────────────────────────────────

@app.post("/api/tools/rc4/encrypt")
async def tool_rc4_encrypt(text: str = Form(...), key: str = Form(...)):
    try:
        key_bytes = key.encode('utf-8')
        plaintext = text.encode('utf-8')
        ciphertext = rc4.encrypt(key_bytes, plaintext)
        return {
            "ok": True,
            "ciphertext_hex": ciphertext.hex(),
            "key_hex": key_bytes.hex(),
            "input_len": len(plaintext),
            "output_len": len(ciphertext),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/api/tools/rc4/decrypt")
async def tool_rc4_decrypt(ciphertext_hex: str = Form(...), key: str = Form(...)):
    try:
        key_bytes = key.encode('utf-8')
        ciphertext = bytes.fromhex(ciphertext_hex)
        plaintext = rc4.decrypt(key_bytes, ciphertext)
        return {
            "ok": True,
            "plaintext": plaintext.decode('utf-8', errors='replace'),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/api/tools/chacha20/encrypt")
async def tool_chacha20_encrypt(text: str = Form(...), key_hex: str = Form("")):
    try:
        if key_hex:
            key_bytes = bytes.fromhex(key_hex)
        else:
            key_bytes = secrets.token_bytes(32)
        nonce = secrets.token_bytes(12)
        plaintext = text.encode('utf-8')
        ciphertext = chacha20.encrypt(key_bytes, nonce, plaintext)
        return {
            "ok": True,
            "ciphertext_hex": ciphertext.hex(),
            "key_hex": key_bytes.hex(),
            "nonce_hex": nonce.hex(),
            "input_len": len(plaintext),
            "output_len": len(ciphertext),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/api/tools/chacha20/decrypt")
async def tool_chacha20_decrypt(ciphertext_hex: str = Form(...), key_hex: str = Form(...), nonce_hex: str = Form(...)):
    try:
        key_bytes = bytes.fromhex(key_hex)
        nonce = bytes.fromhex(nonce_hex)
        ciphertext = bytes.fromhex(ciphertext_hex)
        plaintext = chacha20.decrypt(key_bytes, nonce, ciphertext)
        return {
            "ok": True,
            "plaintext": plaintext.decode('utf-8', errors='replace'),
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/api/tools/elgamal/keygen")
async def tool_elgamal_keygen():
    try:
        pub, priv = elgamal.generate_keys(bits=256)
        return {
            "ok": True,
            "public_key": {"p": hex(pub[0]), "g": pub[1], "y": hex(pub[2])},
            "private_key": {"p": hex(priv[0]), "g": priv[1], "x": hex(priv[2])},
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.post("/api/tools/ecdh/demo")
async def tool_ecdh_demo():
    try:
        pub_a, priv_a = ecdh.generate_keypair()
        pub_b, priv_b = ecdh.generate_keypair()
        secret_a = ecdh.compute_shared_secret(priv_a, pub_b)
        secret_b = ecdh.compute_shared_secret(priv_b, pub_a)
        match = secret_a == secret_b
        return {
            "ok": True,
            "alice_pub": {"x": hex(pub_a[0])[:20] + "…", "y": hex(pub_a[1])[:20] + "…"},
            "bob_pub": {"x": hex(pub_b[0])[:20] + "…", "y": hex(pub_b[1])[:20] + "…"},
            "alice_secret": secret_a.hex()[:32] + "…",
            "bob_secret": secret_b.hex()[:32] + "…",
            "secrets_match": match,
        }
    except Exception as e:
        return {"ok": False, "error": str(e)}


@app.post("/api/file/encrypt")
async def file_encrypt(
    file: UploadFile = File(...),
    algorithm: str = Form(...),
    key_hex: str = Form(""),
    nonce_hex: str = Form("")
):
    try:
        contents = await file.read()
        if algorithm.lower() == "chacha20":
            key_bytes = bytes.fromhex(key_hex) if key_hex else secrets.token_bytes(32)
            nonce = bytes.fromhex(nonce_hex) if nonce_hex else secrets.token_bytes(12)
            ciphertext = chacha20.encrypt(key_bytes, nonce, contents)
            filename = file.filename + ".enc" if file.filename else "file.enc"
            return Response(
                content=ciphertext,
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "X-Key-Hex": key_bytes.hex(),
                    "X-Nonce-Hex": nonce.hex(),
                    "X-Algorithm": "chacha20",
                    "Access-Control-Expose-Headers": "X-Key-Hex, X-Nonce-Hex, X-Algorithm, Content-Disposition"
                }
            )
        elif algorithm.lower() == "rc4":
            key_bytes = bytes.fromhex(key_hex) if key_hex else secrets.token_bytes(16)
            ciphertext = rc4.encrypt(key_bytes, contents)
            filename = file.filename + ".enc" if file.filename else "file.enc"
            return Response(
                content=ciphertext,
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "X-Key-Hex": key_bytes.hex(),
                    "X-Algorithm": "rc4",
                    "Access-Control-Expose-Headers": "X-Key-Hex, X-Algorithm, Content-Disposition"
                }
            )
        else:
            return JSONResponse(status_code=400, content={"error": "Unsupported algorithm"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/file/decrypt")
async def file_decrypt(
    file: UploadFile = File(...),
    algorithm: str = Form(...),
    key_hex: str = Form(...),
    nonce_hex: str = Form("")
):
    try:
        contents = await file.read()
        if algorithm.lower() == "chacha20":
            key_bytes = bytes.fromhex(key_hex)
            nonce = bytes.fromhex(nonce_hex)
            plaintext = chacha20.decrypt(key_bytes, nonce, contents)
            filename = file.filename[:-4] if file.filename and file.filename.endswith(".enc") else (file.filename + ".dec" if file.filename else "file.dec")
            return Response(
                content=plaintext,
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "Access-Control-Expose-Headers": "Content-Disposition"
                }
            )
        elif algorithm.lower() == "rc4":
            key_bytes = bytes.fromhex(key_hex)
            plaintext = rc4.decrypt(key_bytes, contents)
            filename = file.filename[:-4] if file.filename and file.filename.endswith(".enc") else (file.filename + ".dec" if file.filename else "file.dec")
            return Response(
                content=plaintext,
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "Access-Control-Expose-Headers": "Content-Disposition"
                }
            )
        else:
            return JSONResponse(status_code=400, content={"error": "Unsupported algorithm"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/api/benchmark")
async def run_benchmark(req: Request):
    try:
        body = await req.json()
        sizes = body.get("sizes", [])
        algorithms = body.get("algorithms", [])
        
        results = []
        for size in sizes:
            data = secrets.token_bytes(size)
            for algo in algorithms:
                algo = algo.upper()
                if algo == "RC4":
                    key = secrets.token_bytes(16)
                    # Encryption
                    tracemalloc.start()
                    start = time.perf_counter()
                    ct = rc4.encrypt(key, data)
                    enc_time = (time.perf_counter() - start) * 1000
                    _, enc_mem = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    
                    # Decryption
                    tracemalloc.start()
                    start = time.perf_counter()
                    pt = rc4.decrypt(key, ct)
                    dec_time = (time.perf_counter() - start) * 1000
                    _, dec_mem = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    
                    correct = (pt == data)
                    overhead = len(ct) - len(data)
                    
                    results.append({
                        "algorithm": "RC4",
                        "data_size": size,
                        "enc_time": round(enc_time, 3),
                        "dec_time": round(dec_time, 3),
                        "ct_size": len(ct),
                        "overhead": overhead,
                        "mem_kb": round(max(enc_mem, dec_mem) / 1024, 1),
                        "correct": correct
                    })
                elif algo == "CHACHA20":
                    key = secrets.token_bytes(32)
                    nonce = secrets.token_bytes(12)
                    # Encryption
                    tracemalloc.start()
                    start = time.perf_counter()
                    ct = chacha20.encrypt(key, nonce, data)
                    enc_time = (time.perf_counter() - start) * 1000
                    _, enc_mem = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    
                    # Decryption
                    tracemalloc.start()
                    start = time.perf_counter()
                    pt = chacha20.decrypt(key, nonce, ct)
                    dec_time = (time.perf_counter() - start) * 1000
                    _, dec_mem = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    
                    correct = (pt == data)
                    overhead = len(ct) - len(data)
                    
                    results.append({
                        "algorithm": "ChaCha20",
                        "data_size": size,
                        "enc_time": round(enc_time, 3),
                        "dec_time": round(dec_time, 3),
                        "ct_size": len(ct),
                        "overhead": overhead,
                        "mem_kb": round(max(enc_mem, dec_mem) / 1024, 1),
                        "correct": correct
                    })
        return JSONResponse(status_code=200, content={"results": results})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

# ── WebSocket log streams ─────────────────────────────────────────────────────

async def log_streamer(websocket: WebSocket, log_list: list):
    await websocket.accept()
    index = 0
    try:
        while True:
            if index < len(log_list):
                await websocket.send_json(log_list[index])
                index += 1
            else:
                await asyncio.sleep(0.1)
    except (WebSocketDisconnect, Exception):
        pass

@app.websocket("/ws/ca")
async def ws_ca(websocket: WebSocket):
    await log_streamer(websocket, state.ca_log_queue)

@app.websocket("/ws/server")
async def ws_server(websocket: WebSocket):
    await log_streamer(websocket, state.server_log_queue)

@app.websocket("/ws/client")
async def ws_client(websocket: WebSocket):
    await log_streamer(websocket, state.client_log_queue)

# ── Serve Frontend ────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    html_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend.html")
    with open(html_path, "r") as f:
        return f.read()

# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "127.0.0.1")
    print(f"\n🔐  Cryptography Suite GUI")
    print(f"   Open http://{host}:{port} in your browser\n")
    uvicorn.run(app, host=host, port=port, log_level="warning")
