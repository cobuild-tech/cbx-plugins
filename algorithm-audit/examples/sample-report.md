# Sample report

Produced by `/algorithm-audit:audit` on a small test repo (Python, Node, Java, nginx, Terraform) with planted good and bad cryptography.

### Cryptography audit: fixture

Date: 2026-12-07 · Scope: whole repo (api/, web/, svc/, deploy/) · Standards checked: NIST IR 8547, CNSA 2.0, NIST SP 800-131A, SP 800-63B, Dec 2026 NSA/CISA advisory

## Summary

| Verdict | Count |
|---|---|
| GOOD (keep) | 5 |
| BAD – Critical | 9 |
| BAD – High (quantum-vulnerable) | 3 |
| BAD – Medium | 1 |
| REVIEW (needs info) | 2 |

The biggest risks are exploitable today. SSNs are encrypted with DES in ECB mode under a key that sits in source. Legacy passwords are unsalted MD5. Password-reset tokens come from Python's `random`. The JWT secret is a short hardcoded literal. The Node code generates 1024-bit RSA keys and has an AES-128-ECB helper. The Java signer uses SHA-1 with RSA. nginx still accepts TLS 1.0 on port 443. The quantum-vulnerable items are P-256 keys in Java and KMS, plus classical-only TLS key exchange. They are BAD because of the NIST IR 8547 schedule and the December 2026 advisory. No official body has confirmed a practical break of P-256. Several things are fine: Argon2id password hashing, AES-256-GCM with random nonces, the CSPRNG, the KMS symmetric key, and the SHA-1 cache key. First step: treat the DES key and JWT secret as compromised. Rotate them, then fix the other Critical items (wave 1).

## GOOD: keep as is

| ID | Location | Algorithm | Purpose | Why it's good |
|---|---|---|---|---|
| G1 | api/users.py:11 | Argon2id (argon2-cffi default), t=3, m=64 MiB | password storage | Above the OWASP minimum (≥19 MiB, t≥2) `[OWASP]` `[SP63B]` |
| G2 | web/crypto.js:12-15 | AES-256-GCM, random 96-bit IV per message, auth tag returned | encryption at rest (`sealRecord`) | AEAD, 256-bit key `[CNSA2]`. Where the key comes from is listed under Not visible. |
| G3 | web/crypto.js:12 | `crypto.randomBytes(12)` | RNG (GCM IV) | CSPRNG `[OWASP]` |
| G4 | api/users.py:20 | SHA-1 | non-security cache key from a URL | No attacker-controlled authenticity claim. SHA-1 is acceptable for this purpose `[SP131A]` |
| G5 | deploy/kms.tf:1-3 | AWS KMS SYMMETRIC_DEFAULT (AES-256-GCM) | encryption at rest | Managed symmetric key `[CNSA2]` |

## BAD: needs replacement

| ID | Severity | Location | Algorithm | Purpose | Why it's bad | Source | Deadline |
|---|---|---|---|---|---|---|---|
| B1 | Critical | api/users.py:8 | MD5, unsalted | password storage (`legacy_hash`) | Fast hash, offline cracking | `[SP63B]` | now |
| B2 | Critical | api/users.py:14 | DES, ECB | encryption at rest (SSN) | 56-bit key, 64-bit block, ECB leaks patterns | `[SP131A]` `[OWASP]` | now |
| B3 | Critical | api/users.py:5 | Hardcoded DES key | key management | Anyone with the repo has the key (hardcoded secret) | `[OWASP]` | now, treat as an incident |
| B4 | Critical | api/users.py:17 | `random.randint` | reset token | Predictable, non-cryptographic RNG | `[OWASP]` | now |
| B5 | Critical | web/crypto.js:4 | RSA-1024 | key generation (use not visible) | Below 2048 bits, factorable | `[SP131A]` | now |
| B6 | Critical | web/crypto.js:7 | AES-128-ECB | encryption (`encryptBlob`) | ECB leaks patterns, no authentication | `[OWASP]` | now |
| B7 | Critical | web/crypto.js:18 | JWT HS256, hardcoded short secret | token signing | Anyone with the repo can forge tokens (hardcoded secret) | `[OWASP]` | now, treat as an incident |
| B8 | Critical | svc/Signer.java:4 | SHA1withRSA | signature | SHA-1 has practical collisions | `[SP131A]` | now |
| B9 | Critical | deploy/nginx.conf:3 | TLS 1.0 enabled on :443 | transport | Deprecated and attackable | `[RFC8996]` | now |
| B10 | High | svc/Signer.java:8-9 | EC P-256 (curve not named; JDK default for 256 bits is my reading, not stated in the repo) | `partnerKeys` (signature or key exchange, use not visible) | Quantum-vulnerable public-key crypto | `[IR8547]` `[ADV-2026]` | deprecated after 2030, disallowed after 2035; start now |
| B11 | High | deploy/kms.tf:4-7 | KMS ECC_NIST_P256, SIGN_VERIFY | signature | Quantum-vulnerable | `[IR8547]` `[ADV-2026]` | as B10 |
| B12 | High | deploy/nginx.conf:2-9 | TLS 1.2/1.3 with default (classical-only) key exchange, on :443 and :8443 | transport | No hybrid PQC group. This becomes harvest-now-decrypt-later if the traffic protects long-lived data, and the repo doesn't say. | `[IR8547]` `[ADV-2026]` | as B10 |
| B13 | Medium | deploy/nginx.conf:4 | `ssl_ciphers HIGH:!aNULL` | transport | Allows non-AEAD CBC suites on TLS 1.2 instead of AEAD+ECDHE only | `[RFC8996]` | wave 1, same file as B9 |

## REVIEW: needs information

| ID | Location | Finding | What's missing |
|---|---|---|---|
| R1 | api/users.py:2 | `Crypto.Cipher` could be PyCryptodome or the abandoned PyCrypto. No manifest pins it. | Which package is installed and at what version. PyCrypto is end of life and has known CVEs. |
| R2 | svc/Signer.java:3-5 | The RSA key size passed into `sign()` is unknown. | Where the key comes from and its size. The algorithm is already BAD (B8), but a key under 2048 bits would be a second Critical. |

## Not visible from the repo

- Where the AES keys for `encryptBlob` and `sealRecord` come from (web/crypto.js), and what the 1024-bit RSA pair from B5 is used for. Ask the owner.
- TLS certificate type, key size and issuer. nginx.conf has no `ssl_certificate` directives and no cert or key files are present.
- Any load balancer or CDN TLS policy in front of nginx (AWS listener `ssl_policy`, CloudFront minimum protocol).
- KMS key policy and rotation, and which services use the `data` and `signing` keys.
- Runtime versions (Python, JDK, OpenSSL, nginx) and JDK security properties. These decide the real TLS defaults and the default EC curve.
- Whether the DES key and JWT secret are overridden by env vars or a secret store at deploy time.
- There is no dependency manifest, so library versions can't be checked.

## Replacement plan

| Wave | IDs | Target | Change | Touches | Verify | Roll back |
|---|---|---|---|---|---|---|
| 0 | none (prerequisite) | Crypto agility | Put each service's crypto calls behind one module. Store an algorithm/version ID next to every ciphertext, hash and signature. List all peers. Add a dependency manifest. | all crypto call sites | review: every call goes through the module | n/a |
| 1 | B3, B2 | AES-256-GCM, random 96-bit nonce, key from KMS (`cryptography` `AESGCM`) | Rotate the DES key and treat it as compromised. Re-encrypt SSNs, lazily on read or by batch job. Remove the key from source and git history. | stored SSN column (data), key (rotate), history | test asserts the new version tag and a GCM round trip | keep the DES read path until all rows are migrated |
| 1 | B1 | Argon2id (existing `new_hash`, G1) | Rehash on next successful login, or wrap `argon2id(md5(pw))` now and replace on login. Expire accounts that never log in. | password table | test asserts `$argon2id$` prefix | keep the MD5 check path until migrated |
| 1 | B4 | `secrets` (`secrets.randbelow` or `token_urlsafe`) | Replace `random.randint`. Use a longer, single-use token with expiry. | outstanding reset tokens (invalidate) | test asserts `secrets` is used | revert the commit; old tokens are already invalidated |
| 1 | B7 | HS256 with a ≥256-bit random secret from a secret manager (`jsonwebtoken`), plus an `algorithms` allow-list on verify | Rotate the secret. Accept both keys for one token lifetime. | existing tokens, every verifier | test asserts a token signed with the old secret is rejected | accept the old key for one token lifetime |
| 1 | B6 | AES-256-GCM (existing `sealRecord`, G2) | Replace `encryptBlob` calls with `sealRecord`. Re-encrypt stored blobs. | stored blobs (data), callers | test asserts `aes-256-gcm` and a tag | keep the ECB read path until data is migrated |
| 1 | B5, R2, B8 | RSA-3072 with PSS and SHA-256 now (`crypto.generateKeyPairSync('rsa', { modulusLength: 3072 })`, Java `SHA256withRSA/PSS`), then ML-DSA in wave 3 | Raise the key size and change the signature hash. Check what uses the B5 key. | keys (rotate), every verifier of Signer output (peers must accept SHA-256 first) | test asserts modulusLength 3072 and the SHA-256 algorithm | keep SHA1withRSA verification until all peers have moved |
| 1 | B9, B13 | TLS 1.2 minimum with AEAD+ECDHE suites, or TLS 1.3 only | Set `ssl_protocols TLSv1.2 TLSv1.3` and an AEAD+ECDHE `ssl_ciphers`. Check access logs for TLS 1.0 and 1.1 clients first. | old clients will fail to connect | `openssl s_client -tls1` is refused, and a negotiated-protocol log | restore the previous config |
| 2 | B12 | hybrid X25519MLKEM768 | Build nginx on OpenSSL 3.5+ and set `ssl_ecdh_curve X25519MLKEM768:X25519`. Keep the classical group as a fallback and log negotiated groups. | nginx build, clients | `openssl s_client -groups X25519MLKEM768` | drop the hybrid group from the config |
| 3 | B10, B11 | ML-DSA-65 (ML-DSA-87 under CNSA 2.0) | Move Signer and KMS signing to ML-DSA (JDK 24+ `Signature.getInstance("ML-DSA")`, AWS KMS `ML_DSA_*`). Verifiers first, then signers. Dual-sign during the move. | KMS signing key, verifiers, partners | test asserts the ML-DSA algorithm | keep the P-256 key until every verifier accepts ML-DSA |
| 4 | none yet | retirement | Remove DES, MD5, ECB and SHA-1 read paths once logs show no use. Revoke old keys. | retired paths | logs show zero use | n/a |

## Sources

- `[ADV-2026]` Joint statement by ONCD, NSA and CISA (2 Dec 2026) and NSA Cybersecurity Advisory PP-26-4956
- `[IR8547]` NIST IR 8547 (final 27 Oct 2026)
- `[CNSA2]` NSA CNSA 2.0
- `[SP131A]` NIST SP 800-131A
- `[SP63B]` NIST SP 800-63B
- `[RFC8996]` RFC 8996
- `[OWASP]` OWASP Cryptographic Storage and Password Storage cheat sheets
