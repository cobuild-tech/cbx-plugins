---
name: cobuildx-ai-crypto-audit
description: "Use when the user asks to audit, check, inventory, or review the cryptography in code or configuration: which encryption, hashing, signing, key-exchange, password-hashing, TLS, SSH, JWT, KMS, or certificate algorithms are used, and whether they are still safe. Also use for questions about the December 2026 NSA/CISA/ONCD cryptography warning (advisory PP-26-4956), NIST IR 8547 deprecation of RSA/ECDSA/EdDSA/(EC)DH, CNSA 2.0, post-quantum readiness or migration (ML-KEM, ML-DSA, SLH-DSA, hybrid TLS), \"is this crypto safe\", \"is MD5/SHA-1/RSA/AES-128 OK\", or for planning how to replace weak or quantum-vulnerable algorithms."
metadata:
  version: "1.0.0"
---

# Crypto Audit

Find every cryptographic algorithm in use, rate each one **GOOD** (keep it,
report it as good) or **BAD** (report why and from which source), and write
a plan that replaces each BAD algorithm with a GOOD one. This skill audits
and plans. **Don't change code** unless the user explicitly asks for a fix.

Open a reference only when a step below says to.

## Pick a mode

- **Snippet mode.** Use this when the user pastes code or config, or asks
  about one algorithm ("is AES-128 still OK?"). Read
  `references/classification.md` and, for each BAD item,
  `references/replacements.md`. Answer inline with one row per algorithm
  (verdict, why, source, replacement). Write no files. End with one line:
  "For a whole-repo audit, open the repo in Claude Code and run
  `/crypto-audit:audit`."
- **Repo mode.** Use this when there is a repo or folder to audit. Follow
  Steps 1–4. Before Step 1, tell the user in one sentence that you'll list
  every algorithm, rate it, and write a report and replacement plan, and
  that no code will change.

## Step 1: Inventory (find everything)

1. **Run the scanner first.** It searches the same way on every run, so
   no folder depends on what you think of searching. Use the absolute
   path of this skill's folder, exactly this command, with no shell
   redirection:

   ```
   python3 -I "<this skill's folder>/scripts/scan.py" "<scope>"
   ```

   It writes `crypto-scan.txt` (compact listing) and `crypto-scan.json`
   (full) to a new temp folder outside the repo and prints both paths. The
   listing has every candidate line (secrets masked), every key or secret
   file with its type, and a coverage count per top-level folder. It
   rates nothing. **If the scanner can't run** (no Python, command
   denied, sandbox), don't stop and don't ask: search by hand with
   `references/detection-patterns.md` over every top-level folder, and
   write "scanner not run" in the report's Coverage section.
2. Delegate triage to the `crypto-inventory` agent (if your tool has no
   such agent, follow `../../agents/crypto-inventory.md` yourself). Pass
   it the two paths the scanner printed and the absolute path of
   `references/detection-patterns.md`. The agent must account for
   **every** hit in code files and every key file: a finding, or
   dismissed with a reason. Then it searches for anything the scanner
   can't see.
3. Every finding needs: `file:line`, the algorithm, key size / curve /
   mode / parameters, the library, and the **purpose** (encryption at
   rest, encryption in transit, key exchange, signature, hash/integrity,
   password storage, MAC, random number generation, non-security use).
4. Note what the repo can't show: managed services configured outside
   it (KMS key specs, load-balancer TLS policies, HSMs, partner endpoints).
   List them as **Not visible** and ask the user for that config. Don't
   guess.

## Step 2: Classify (GOOD or BAD)

Read `references/classification.md` and rate each finding with its rules,
in order. The result is one of:

- **GOOD:** keep it. It is reported as good and left as it is.
- **BAD (Critical):** broken or exploitable today.
- **BAD (High):** quantum-vulnerable public-key crypto (RSA, ECDSA, ECDH,
  EdDSA, DH, DSA), on the NIST IR 8547 deprecation path and the subject of
  the December 2026 NSA/CISA warning.
- **BAD (Medium):** weak for the purpose or below CNSA 2.0, but not
  exploitable today.
- **REVIEW:** context decides. Read the code around it and settle it as
  GOOD or BAD before writing the report. Leave it REVIEW only if the
  answer depends on something outside the repo, and say what.

Purpose matters. SHA-1 for a git object ID or cache key is GOOD; SHA-1 for
a signature is BAD. MD5 as a file checksum against corruption is REVIEW;
MD5 for passwords is Critical. Every verdict cites a source from
`classification.md`.

## Step 3: Report

Read `references/report-format.md`. Write `CRYPTO-AUDIT.md` and
`crypto-audit.json` at the root of the audited scope, with:

- a summary (counts by verdict, the top risks in plain words);
- a **GOOD** table: what is fine and stays as it is;
- a **BAD** table: severity, location, algorithm, why, source, deadline;
- the **Not visible** list;
- **Coverage**: the scanner's per-folder counts, how many hits became
  findings and how many were dismissed (with grouped reasons), and any
  folder with files but no triage. A folder missing from Coverage is a
  gap; say so.

## Step 4: Replacement plan

1. For every BAD row, read the matching section of
   `references/replacements.md`. Give the GOOD target, the library and API
   to use in that language, and what the change touches: stored data
   that must be re-encrypted, keys or certificates to rotate, peers or
   clients that must upgrade, and protocol compatibility.
2. Read `references/migration-plan.md` and put every BAD row into a wave.
   Add the plan to `CRYPTO-AUDIT.md` under **Replacement plan**.
3. Stop and summarise for the user: the counts, the Critical items, and
   the first wave. If they ask you to fix something, do one item at a
   time, keep the old path readable until data and peers have moved, and
   add a test that proves the new algorithm is used.

## Always

- Never print key material, secrets, passwords, or private keys found in
  the repo, even weak or obviously fake ones (`changeme`, `secret`),
  and not in tests or verify steps either. Give the location and say
  "hardcoded secret" or "short hardcoded secret" instead.
- Never call GOOD on a guess. If you can't see the key size, mode, or
  purpose, it's REVIEW with what's missing.
- Report GOOD findings too. The user needs to see what was checked and
  passed, not only what failed.
- Don't run commands that change state (key rotation, certificate
  issuance, `terraform apply`, cloud CLI writes).
- Standards and dates move. Before stating a deadline, check it against
  `classification.md`, and, if you have web access, against the current
  NIST, NSA (CNSA 2.0) or CISA page. Send only algorithm and standard
  names in searches, never the user's code or findings.
