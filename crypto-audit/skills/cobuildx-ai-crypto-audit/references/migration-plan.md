# Migration plan: ordering the replacements

Put every BAD finding into exactly one wave. Each item must be small
enough to ship, verify and roll back on its own. Never remove the old
algorithm's read path until all data and all peers have moved.

| Wave | What | Why first |
|---|---|---|
| **0. Crypto agility** | Put crypto calls behind one module or config per service; store an algorithm/version ID next to every ciphertext, hash and signature; list every peer and client. | Without it every later wave is a rewrite. Needed for the next replacement too. |
| **1. Critical fixes** | All Critical rows: hardcoded keys (rotate first), disabled certificate checks, broken ciphers, ECB, weak RNG, MD5/SHA-1 passwords and signatures, RSA < 2048, TLS < 1.2, JWT `none`. | Exploitable today. |
| **2. Hybrid PQC key exchange** | TLS (load balancers, ingress, service mesh, API clients), SSH, VPNs and app-level key exchange to X25519MLKEM768. Start with the harvest-now-decrypt-later items. | Recorded traffic can be decrypted later; this is cheap where libraries already support it. |
| **3. PQC signatures and PKI** | Internal CA, code signing, firmware, service-to-service auth, JWT signing keys, KMS asymmetric keys → ML-DSA / SLH-DSA / LMS. Verifiers first, then signers. | Needs every verifier ready; library support still maturing. |
| **4. Data at rest and retirement** | Re-encrypt stored data under the new keys, rehash remaining passwords, revoke old keys and certificates, remove classical-only fallbacks once logs show no use. | Last, because it needs waves 0–3 in place. |
| **Medium items** | Put in the wave that already touches the same code; otherwise wave 4. | Not exploitable today. |

## Deadlines to show in the plan

- Critical: now.
- CNSA 2.0 systems: new purchases from 1 Jan 2027 `[CNSA2]`.
- Quantum-vulnerable public key: deprecated after 2030, disallowed after
  2035, at every key size `[IR8547]`; the Dec 2026 joint statement asks
  for the upgrade to happen expeditiously `[ADV-2026]`.
- US federal high-value and high-impact systems: post-quantum key
  establishment by 31 Dec 2030, signatures by 31 Dec 2031, TLS 1.3 by
  2 Jan 2030 `[OMB2615]`.

## For each plan row give

Wave, finding ID(s), target algorithm, change in one line, what it
touches (data / keys / peers), how to verify (a test that asserts the
new algorithm; a TLS scan such as `openssl s_client -groups
X25519MLKEM768`; a log of negotiated groups), and how to roll back.
