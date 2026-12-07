# Classification rules

Apply these rules to each finding **in this order** and stop at the first
match. Cite the source code (e.g. `[IR8547]`) in the report.

## Sources

| Code | Source |
|---|---|
| `[ADV-2026]` | "Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities", ONCD, NSA and CISA, 2 Dec 2026 (cisa.gov). AI companies disclosed discoveries affecting "some cryptography currently in use"; **no algorithm is named**; the current assessment is that they "do not present an immediate and widespread threat", but infrastructure must be upgraded "expeditiously". It cites Executive Order 14412. The accompanying NSA advisory PP-26-4956 ("Immediate Actions to Push Toward Post-Quantum") is reported by secondary sources; nsa.gov was not reachable to verify it. |
| `[IR8547]` | NIST IR 8547, *Transition to Post-Quantum Cryptography Standards*, final 27 Oct 2026. **All** quantum-vulnerable public-key algorithms (RSA, ECDSA, EdDSA, finite-field DH/MQV, ECDH/ECMQV) at every security strength are deprecated after 2030 and disallowed after 2035. The 2024 draft limited the 2030 step to 112-bit strength; the final extends it to all strengths, including RSA-3072, P-256 and Ed25519. Symmetric standards at the 112-bit level are disallowed in 2030. Replacements: FIPS 203/204/205. |
| `[OMB2615]` | OMB M-26-15 and EO 14412, as cited in IR 8547: US federal high-value assets and high-impact systems must use post-quantum key establishment by 31 Dec 2030 and post-quantum signatures by 31 Dec 2031; agencies must support TLS 1.3 by 2 Jan 2030 (EO 14306). Applies to federal systems and their suppliers. |
| `[CNSA2]` | NSA CNSA 2.0: ML-KEM-1024, ML-DSA-87, LMS/XMSS, AES-256, SHA-384/512 (ML-KEM-768 and ML-DSA-65 don't meet it). New national security system acquisitions must support it from 1 Jan 2027, per secondary sources; the NSA FAQ was not reachable to verify. |
| `[SP131A]` | NIST SP 800-131A: transitions for key lengths and algorithms (DES, 3DES, SHA-1 signatures, RSA < 2048). |
| `[SP63B]` | NIST SP 800-63B: password storage (salted, memory-hard or iterated KDF). |
| `[RFC8996]` | RFC 8996: TLS 1.0 and 1.1 deprecated. |
| `[FIPS203/204/205]` | ML-KEM, ML-DSA and SLH-DSA standards. |
| `[OWASP]` | OWASP Cryptographic Storage and Password Storage cheat sheets. |

At the time of writing, no official body has confirmed a practical break
of RSA-2048, P-256, secp256k1 or Ed25519. Say so when you report
quantum-vulnerable items. They are BAD because of the deprecation
schedule and the advisory, not because they are broken today.

## Rule 1: Critical (BAD, broken or exploitable today)

| Finding | Why | Source |
|---|---|---|
| Hardcoded key, IV, salt, or password in source or committed config | Anyone with the repo has the key | `[OWASP]` |
| Static, zero, or reused IV/nonce with GCM, CTR, ChaCha20 | Nonce reuse breaks confidentiality and, for GCM, authenticity | `[OWASP]` |
| MD5 or SHA-1 used for signatures, certificates, HMAC-less integrity of untrusted data, or passwords | Practical collisions | `[SP131A]` |
| MD5/SHA-1/SHA-256 (plain, unsalted, or single-pass) for passwords | Fast hash, offline cracking | `[SP63B]` |
| DES, 3DES/TDEA, RC4, RC2, Blowfish, IDEA, any 64-bit block cipher | Broken or Sweet32 | `[SP131A]` |
| ECB mode for any data larger than one block | Leaks patterns | `[OWASP]` |
| CBC or CTR without a MAC on data an attacker can modify | Padding oracle / malleability | `[OWASP]` |
| RSA or DSA below 2048 bits; DH groups below 2048 bits; curves below 224 bits | Factorable / disallowed | `[SP131A]` |
| RSA PKCS#1 v1.5 **encryption** | Bleichenbacher attacks | `[OWASP]` |
| SSLv2, SSLv3, TLS 1.0, TLS 1.1 enabled; NULL, EXPORT, anon, RC4, DES cipher suites | Deprecated, attackable | `[RFC8996]` |
| TLS certificate verification turned off (`verify=False`, `rejectUnauthorized: false`, `InsecureSkipVerify: true`, trust-all managers) | Man-in-the-middle | `[OWASP]` |
| JWT `alg: none`, alg taken from the token without an allow-list, or HS256 with a short or hardcoded secret | Token forgery | `[OWASP]` |
| Crypto, JWT, TLS or auth library with a known signature-bypass, `alg: none`, algorithm-confusion or key-recovery flaw in the version used (e.g. `jsonwebtoken` < 9, `express-jwt` < 6, old `node-jose`, `pyjwt` < 2.4) | Tokens can be forged | vendor advisory |
| Non-cryptographic RNG for keys, tokens, IVs, salts, secrets, OTPs, CAPTCHA answers, reset codes, or any value an attacker must not guess (`Math.random`, `random.random`, `java.util.Random`, `rand()`, `math/rand`) | Predictable | `[OWASP]` |
| Encoding or obfuscation used as protection: Base64, z85, hex, Hashids, XOR, ROT, or a reversible scheme with a hardcoded salt, where the server trusts the decoded value (coupons, discount codes, IDs, progress codes, "signed" links) | Anyone can forge it; there is no key | `[OWASP]` |
| Real-looking credentials, TOTP seeds, API keys or wallet mnemonics committed in seed, fixture or config data that ships with the app or is loaded at startup | Anyone with the repo can log in or sign; "demo data" still runs in every deployment that loads it | `[OWASP]` |
| Private key, keystore or secret file committed to the repo (`*.key`, `*.pem` with PRIVATE KEY, `*.p12`, `*.pfx`, `*.jks`, `*.kdbx`, `.env`), unless its header shows it is only public (`PUBLIC KEY`, `CERTIFICATE`) | Anyone with the repo has it | `[OWASP]` |

## Rule 2: High (BAD, quantum-vulnerable public-key crypto)

Federal systems and their suppliers have earlier dates: post-quantum key
establishment by 31 Dec 2030 and signatures by 31 Dec 2031 for
high-value and high-impact systems `[OMB2615]`. Ask whether the repo is
in that scope and use those dates if it is.

Any size, any curve:

| Finding | Purpose | Note |
|---|---|---|
| RSA (2048+, including 3072 and 4096), RSA-PSS, RSA-OAEP | signatures, key transport | `[IR8547]` `[ADV-2026]` |
| ECDSA (P-256, P-384, P-521, secp256k1) | signatures, certificates, JWT ES*, code signing | `[IR8547]` `[ADV-2026]` |
| EdDSA (Ed25519, Ed448) | signatures, SSH keys | `[IR8547]` `[ADV-2026]` |
| ECDH / X25519 / X448 alone, finite-field DH, DSA | key exchange | `[IR8547]` `[ADV-2026]` |
| TLS 1.2 or 1.3 with only classical key exchange | transport | `[IR8547]` |

Raise priority (mark **High, harvest-now-decrypt-later**) when the
**key exchange or key transport** protects data that must stay secret for
more than about 5 years: health, financial, identity, legal or government
data, long-lived backups, VPN tunnels between sites. Recorded traffic can
be decrypted later. Signatures matter only from the moment a forgery is
possible, so they come after key exchange in the plan, except for
long-lived roots of trust (firmware, code signing, root CAs).

A hybrid key exchange (`X25519MLKEM768`, `SecP256r1MLKEM768`) is **GOOD**;
the classical half is fine there.

## Rule 3: Medium (BAD, weak for the purpose or below CNSA 2.0)

| Finding | Why | Source |
|---|---|---|
| AES-128 where the repo is in scope for CNSA 2.0 / national security systems | CNSA 2.0 requires AES-256 | `[CNSA2]` |
| SHA-224, or SHA-256 where CNSA 2.0 applies | CNSA 2.0 requires SHA-384/512 | `[CNSA2]` |
| PBKDF2 below 600,000 iterations (SHA-256), bcrypt cost below 10, scrypt below N=2^17 | Too cheap to brute-force | `[OWASP]` |
| CBC + HMAC done correctly (encrypt-then-MAC) | Safe but error-prone; prefer AEAD | `[OWASP]` |
| TLS 1.2 with only AEAD/ECDHE suites | Acceptable today, plan TLS 1.3 + hybrid | `[RFC8996]` |
| Crypto library or OpenSSL version past end of life, with no known exploitable flaw in how this repo uses it | Patch exposure | vendor advisory |

## Rule 4: REVIEW (purpose decides)

Settle each one from the surrounding code; leave REVIEW only if the answer
is outside the repo.

| Finding | GOOD if | BAD if |
|---|---|---|
| SHA-1 / MD5 | non-security IDs: git, cache keys, ETags, dedup, checksums against accidental corruption | anything an attacker can influence or that proves authenticity → Critical |
| AES-128-GCM | not in CNSA 2.0 scope | in CNSA 2.0 scope → Medium |
| HMAC-SHA1 | legacy TOTP (RFC 6238 default) or protocol-fixed | new design → Medium |
| CRC32, xxHash, MurmurHash | non-security | used as a MAC or integrity proof → Critical |
| Base64, z85, Hashids, other encodings | nothing trusts the decoded value (display, transport) | the server acts on the decoded value without a MAC or signature → Critical |
| Key size, curve or mode not visible | – | Report REVIEW with "parameter not visible" |

## Rule 5: GOOD (keep)

| Algorithm | Notes |
|---|---|
| AES-256-GCM, AES-256-GCM-SIV, AES-256 with a random nonce per message | `[CNSA2]` |
| ChaCha20-Poly1305, XChaCha20-Poly1305 | random/unique nonce |
| AES-128-GCM outside CNSA 2.0 scope | GOOD; note the CNSA 2.0 gap |
| SHA-256, SHA-384, SHA-512, SHA-3, BLAKE2, BLAKE3 | for hashing and integrity |
| HMAC-SHA256/384/512, KMAC | – |
| Argon2id (≥ 19 MiB, t≥2), scrypt (N≥2^17), bcrypt (cost ≥ 12), PBKDF2-SHA256 ≥ 600k | password storage `[OWASP]` |
| HKDF with SHA-256+ | key derivation |
| ML-KEM-768/1024 (FIPS 203), hybrid X25519MLKEM768 | key exchange `[FIPS203]` |
| ML-DSA-65/87 (FIPS 204), SLH-DSA (FIPS 205), LMS/XMSS | signatures `[FIPS204/205]` |
| TLS 1.3 with a hybrid PQC group enabled | transport |
| CSPRNG: `secrets`, `os.urandom`, `crypto.randomBytes`, `crypto.getRandomValues`, `SecureRandom`, `crypto/rand`, `RandomNumberGenerator` | – |
| Managed KMS symmetric keys (AWS KMS `SYMMETRIC_DEFAULT`, GCP `GOOGLE_SYMMETRIC_ENCRYPTION`, Azure AES-256) | encryption at rest |
