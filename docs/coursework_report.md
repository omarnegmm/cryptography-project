# Secure Login Portal: A Ground-Up Implementation of Classical and Post-Quantum Cryptographic Primitives

## a) Title of Project
Secure Login Portal: A Ground-Up Implementation of Classical and Post-Quantum Cryptographic Primitives

---

## b) Introduction and Problem Statement

Cryptography is basically the glue holding the internet together. We trust it blindly every time we check a bank balance or send an email. But actually trying to build these protocols from scratch is a totally different story. I wanted to tackle the problem of end-to-end data protection for this project. The goal was to figure out how to stop attackers from snooping on network traffic, keep stored files safe, and actually prove that a server is legit before sending it a password.

It's a huge issue in the real world. If a company's encryption is bad or implemented poorly, they get breached, sued, and end up on the news. I decided early on that I didn't just want to write a few lines of code calling an OpenSSL library. I wanted to deal with the actual math and the practical nightmares of making a stream cipher work with a digital certificate system in a real Client-Server app.

---

## c) Project Objectives

I had a few main things I wanted to get done:
1. Write at least two symmetric algorithms completely from scratch. I went with RC4 (since it's a classic) and ChaCha20 (since it's modern and secure) to handle bulk data encryption.
2. Build an asymmetric framework using ElGamal and Elliptic Curve Diffie-Hellman (ECDH) so the client and server could safely swap keys.
3. Tie all of this together into a multi-party network. I needed a Client, a Server, and a Certificate Authority (CA) to handle authentication.
4. Run some actual performance benchmarks. I wanted to measure exactly how much slower public-key math is compared to symmetric ciphers.

---

## d) Literature Review

I had to do a lot of reading before I wrote any code, mostly to make sure my math was right.

**The Basics (Symmetric & Asymmetric):**
1. *Diffie, W., & Hellman, M. (1976). "New directions in cryptography."* This is the paper that started public-key crypto. I used their concepts heavily when I was trying to figure out ECDH.
2. *ElGamal, T. (1985). "A public key cryptosystem and a signature scheme based on discrete logarithms."* I used this paper to figure out how to actually generate the digital signatures for my Certificate Authority.
3. *Rivest, R. (1992). "The RC4 Stream Cipher."* RC4 is super outdated and broken now, but reading this helped me grasp how stream ciphers generate keystreams. It was a good stepping stone.
4. *Bernstein, D. J. (2008). "ChaCha, a variant of Salsa20."* This was my main reference for symmetric encryption. Bernstein's design is fast and avoids timing attacks.
5. *Nir, Y., & Langley, A. (2018). RFC 8439: "ChaCha20 and Poly1305 for IETF Protocols."* I pretty much lived in this RFC while debugging. It has the exact test vectors I needed to fix my bit-shifting errors.

**Key Management & Architecture:**
6. *Barker, E. (2016). NIST SP 800-57: "Recommendation for Key Management."* Reading this made me realize I couldn't just use a raw shared secret as an encryption key. I had to build a custom Key Derivation Function (KDF) to do it safely.
7. *Stallings, W. (2017). "Cryptography and Network Security."* I used Stallings to map out how a CA is actually supposed to talk to a server and a client.
8. *Schneier, B. (1996). "Applied Cryptography."* Schneier talks a lot about the reality of performance vs. security. That helped me figure out how to structure my benchmarking script.

**The Gap:**
A lot of tutorials out there just show you how to type `import cryptography`. The gap I tried to address here is the actual low-level glue. I wanted to show how raw mathematical point-addition on an elliptic curve directly connects to a network socket sending an encrypted message.

---

## e) Methodology

**How I Built It:**
I banned myself from using PyCryptodome or any external libraries. I wrote the whole thing in pure Python using just standard math, bitwise XORs, and left-shifts. 
For the symmetric ciphers, I coded RC4 and ChaCha20. ChaCha20 took a while because I had to manually implement the 20 rounds of ARX operations. For the asymmetric part, I built ElGamal and ECDH over the P-256 curve. I even wrote the double-and-add algorithms myself. 

**Verification:**
Honestly, the easiest way to verify the math before coding was just writing it out on paper. I used tiny prime numbers (like p=23 for ElGamal) and a basic calculator to manually encrypt and decrypt a number. Once the math worked on paper, I translated it to Python.

**Performance Evaluation:**
To test speed, I wrote a script called `perf_test.py`. It uses `time.perf_counter()` to get super accurate millisecond timings. I threw different file sizes at the algorithms—everything from 1KB up to 10MB—to see how they handled it. I also checked the communication cost by comparing the size of a standard text string to the massive payload it turns into once you add nonces, public keys, and digital signatures.

**Testing:**
I relied on official test vectors to know if my code was working. If my ChaCha20 output didn't match the hex strings in RFC 8439 byte-for-byte, I knew I had a bug. I also tested the network side by purposely feeding the client a bad signature to make sure it would drop the connection and block Man-in-the-Middle attacks.

---

## g) Use Case and Scenario Design

**The Scenario:**
I built the project around a pretty standard business use case: a secure Corporate Login Portal. Think of a remote worker trying to get into a locked-down company server. To make it realistic, I split the code into three parts:
1. **The Certificate Authority (CA):** An internal server that everyone trusts.
2. **The Application Server:** The actual corporate portal.
3. **The Client:** The remote worker's laptop.

**The Data Flow:**
1. **Registration:** Before the server accepts any clients, it boots up, makes an ElGamal keypair, and asks the CA for a signature. The CA signs it and hands over a certificate.
2. **The Handshake:** A client connects. The server replies with its CA-signed certificate and a brand new, ephemeral ECDH public key. 
3. **Verification:** The client uses the CA's root key to check the certificate's math. If it matches, the client knows the server isn't a fake.
4. **Key Exchange:** The client sends over its own ECDH public key. Both sides do the math and arrive at the exact same shared secret.
5. **Secure Channel:** They both run that shared secret through my KDF, which spits out a 256-bit ChaCha20 key. Everything sent after that—passwords, files, whatever—is encrypted using ChaCha20.

---

## h) Ethical, Legal, and Professional Considerations

Since I was writing security software, I kept a few rules in mind:
- **No Real Data:** I didn't use real passwords, names, or corporate data. I just used dummy strings and test files to avoid any privacy issues.
- **Legal Compliance:** In a real-world scenario, you have to worry about things like GDPR. By making sure data is encrypted in transit and identities are verified, this project follows the basic idea of "Data Protection by Design."
- **Responsible Practices:** There's a golden rule in cybersecurity: "never roll your own crypto." Even though my code works and the math is right, a custom Python script is probably vulnerable to side-channel or timing attacks that I don't even know about. I built this purely to learn. If I was deploying this at a real job, I'd absolutely use a tested, audited library like libsodium instead of my own code.

---

## i) Conclusion

This project took a ton of time, but building a cryptographic suite from scratch was definitely worth it. I managed to hit all the objectives: I got RC4 and ChaCha20 working, and I implemented ElGamal and ECDH. Tying it all together into a CA-authenticated Client-Server network was the hardest part, but it actually works.

The biggest thing I learned was just how drastic the performance differences are. My benchmark tests proved exactly why nobody uses public-key math to encrypt big files—it's incredibly slow compared to a stream cipher. Getting my ECDH code to negotiate a shared key, and then watching ChaCha20 use that exact key to encrypt a file in milliseconds, really made everything click. It took cryptography out of the textbook and turned it into something real.
