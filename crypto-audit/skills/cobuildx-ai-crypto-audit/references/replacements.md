# Replacements: BAD → GOOD

Find the section for the finding's purpose. Give the target, the API in
the finding's language, and every **impact** line that applies. Library
support for post-quantum algorithms changes fast; check the version in the
repo against the library's current release notes before promising an API.

## Symmetric encryption (DES, 3DES, RC4, Blowfish, ECB, CBC without MAC, AES-128 under CNSA 2.0)

- **Target:** AES-256-GCM with a random 96-bit nonce per message (or
  ChaCha20-Poly1305 / XChaCha20-Poly1305 where AES hardware is missing).
- Python: `cryptography.hazmat.primitives.ciphers.aead.AESGCM`
- Node: `crypto.createCipheriv('aes-256-gcm', key, iv)` + `getAuthTag()`
- Java: `Cipher.getInstance("AES/GCM/NoPadding")`, `GCMParameterSpec(128, iv)`
- Go: `cipher.NewGCM(aes.NewCipher(key))`
- .NET: `AesGcm`
- **Impact:** data already encrypted with the old cipher must be
  re-encrypted (lazy re-encrypt on read, or a batch job). Store a version
  or algorithm ID with each ciphertext so both can be read during the
  move. Keys must be 32 bytes from a CSPRNG or KMS.

## Hashing for integrity or signatures (MD5, SHA-1)

- **Target:** SHA-256 (SHA-384/512 under CNSA 2.0); for authenticity use
  HMAC-SHA256 or a signature, never a bare hash.
- **Impact:** stored digests must be recomputed; peers that verify them
  must accept the new format.

## Password storage (MD5, SHA-*, unsalted, low-cost PBKDF2 or bcrypt)

- **Target:** Argon2id (m=19 MiB, t=2, p=1 minimum) or bcrypt cost ≥ 12.
- Python: `argon2-cffi`; Node: `argon2`; Java: Spring
  `Argon2PasswordEncoder`; Go: `golang.org/x/crypto/argon2`; .NET:
  `Konscious.Security.Cryptography.Argon2`; PHP: `password_hash(...,
  PASSWORD_ARGON2ID)`.
- **Impact:** you can't convert old hashes. Rehash on next successful
  login, or wrap old hashes (`argon2id(md5(pw))`) at once and replace on
  login. Expire accounts that never log in.

## Key exchange and key transport (RSA key transport, ECDH, X25519, DH)

- **Target:** hybrid **X25519MLKEM768** (ML-KEM-768 + X25519); ML-KEM-1024
  where CNSA 2.0 applies.
- TLS: OpenSSL 3.5+ (`Groups X25519MLKEM768:X25519`), BoringSSL,
  Go 1.24+ (on by default), rustls 0.23+, Node on OpenSSL 3.5+. Java
  has ML-KEM as an API from JDK 24 (JEP 496), but hybrid TLS groups
  arrived later; check the JDK release notes for the version in use.
  .NET 10 has `MLKem` for app-level use. Cloud: AWS ALB/NLB `-PQ-`
  TLS policies, CloudFront, Cloudflare (on by default).
- App-level: Python `oqs` / `pqcrypto` or `cryptography` when it ships
  ML-KEM; Go `crypto/mlkem`; Java `KEM.getInstance("ML-KEM")`.
- SSH: OpenSSH 9.9+ `mlkem768x25519-sha256` in `KexAlgorithms`.
- **Impact:** both ends must support it. Keep the classical group as a
  fallback for old clients and log how often it is used, so you know when
  you can remove it. Data recorded in the past stays exposed; rotate any
  long-term secrets that were sent over classical-only channels.

## Signatures and certificates (RSA, ECDSA, EdDSA, DSA)

- **Target:** ML-DSA-65 (ML-DSA-87 under CNSA 2.0); SLH-DSA for roots of
  trust that must last decades; LMS/XMSS for firmware and code signing
  (`[CNSA2]`).
- Java JDK 24+ `Signature.getInstance("ML-DSA")`; Go `crypto/mldsa`
  (check release); .NET 10 `MLDsa`; OpenSSL 3.5+; BouncyCastle 1.79+;
  AWS KMS `ML_DSA_*` key specs.
- JWT: no registered ML-DSA JOSE alg in every library yet. Short term,
  keep ES256/EdDSA with short token lifetimes and key rotation; plan
  ML-DSA when the library supports it.
- **Impact:** public CAs and browsers don't issue PQC certificates yet;
  internal PKI can start now. Every verifier must accept the new
  algorithm before signers switch. Use dual signatures or composite
  certificates during the move. Rotate keys; revoke the old ones last.

## RSA below 2048, SHA-1 signatures, PKCS#1 v1.5 encryption (Critical)

- **Now:** RSA-3072 + PSS for signatures, RSA-OAEP-SHA256 for encryption,
  so you are safe today, **then** move to ML-DSA / ML-KEM in the
  quantum waves. Don't wait for PQC to fix a Critical item.

## TLS protocol versions (SSLv3, TLS 1.0/1.1)

- **Target:** TLS 1.3 only, or TLS 1.2 minimum with AEAD + ECDHE suites,
  plus a hybrid PQC group.
- **Impact:** very old clients will fail to connect. Check access logs
  for protocol versions before switching.

## Certificate verification turned off

- **Target:** verification on; pin to a private CA bundle if needed.
- **Impact:** none to data; may expose broken internal certificates that
  must be reissued first.

## JWT problems

- **Target:** allow-list `algorithms` on verify; asymmetric keys (EdDSA or
  ES256 now, ML-DSA later) or HS256 with a ≥ 256-bit random secret from a
  secret manager.
- **Impact:** existing tokens stop verifying when the key changes; accept
  both keys for one token lifetime.

## Random numbers

- **Target:** the platform CSPRNG (`secrets`, `crypto.randomBytes`,
  `SecureRandom`, `crypto/rand`, `RandomNumberGenerator`).
- **Impact:** tokens or keys made with the weak RNG must be regenerated.

## Hardcoded keys and secrets

- **Target:** a secret manager or KMS; load at runtime.
- **Impact:** the key is compromised. Rotate it, re-encrypt data under the
  new key, and remove it from git history. Treat this as an incident.
