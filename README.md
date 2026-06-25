# Applied Cryptography Coursework

This project implements a complete cryptographic software suite representing a **Secure Login Portal**, developed entirely from scratch without using external encryption libraries (e.g., PyCryptodome, OpenSSL). 

## Features
- **Symmetric Encryption**: RC4 and ChaCha20 stream ciphers.
- **Asymmetric Encryption**: ElGamal public key cryptography and digital signatures, Ephemeral Elliptic Curve Diffie-Hellman (ECDH).
- **Key Derivation**: Custom Key Derivation Function (KDF).
- **Certificate Authority (CA)**: Issues and signs certificates.
- **Client-Server Architecture**: End-to-end secure communication and file transfer.
- **Web Interface (GUI)**: Interactive dashboard for key exchange, file encryption, and performance benchmarking.
- **Performance Evaluation**: Scripts and GUI dashboard to benchmark algorithms.

## Prerequisites
- Python 3.8+
- No external encryption libraries required! (Uses standard `socket`, `math`, `random`, `struct`, `time`, etc.)
- The Web GUI requires FastAPI, Uvicorn, and python-multipart:
  ```bash
  pip install fastapi uvicorn python-multipart
  ```

## Usage Instructions

### Using the Web Interface (Recommended)
The easiest way to interact with the system is through the web interface.

1. Start the web server:
```bash
python3 gui/backend.py
```
2. Open your web browser and navigate to `http://127.0.0.1:8000`.
3. You can control the CA, Server, and Client, encrypt files, and view benchmarking results directly from the dashboard.

### Using the Command Line (CLI)

To demonstrate the full integrated system via CLI, you need to open three separate terminal windows and run the scripts in the following order:

### 1. Start the Certificate Authority (CA)
In the first terminal, run:
```bash
python3 portal/ca.py
```
*This generates a 256-bit ElGamal root keypair and listens on port 5000. It also saves the CA's public key to `ca_public_key.json`.*

### 2. Start the Secure Login Portal Server
In the second terminal, run:
```bash
python3 portal/server.py
```
*This generates the server's keypair, requests a certificate from the CA, and listens on port 5001.*

### 3. Connect the Client
In the third terminal, run:
```bash
python3 portal/client.py
```
*The client loads the CA's public key, connects to the server, verifies the certificate signature, negotiates a session key securely using ElGamal, and then uses ChaCha20 for secure messaging. It also includes a local file encryption test using RC4.*

### 4. Performance Analysis
To run the automated performance tests:
```bash
python3 analysis/perf_test.py
```

## Academic Integrity & AI Declaration
**AI Usage Statement**: Generative AI tools were used for code structuring, syntax checking, debugging, and generating boilerplate structures. The mathematical implementations of the encryption algorithms and the overall architectural logic reflect personal understanding and application of cryptographic principles learned in the coursework. AI was NOT used to fully write the final report.
