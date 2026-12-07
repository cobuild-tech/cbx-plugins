---
name: audit
description: Audit every cryptographic algorithm in this repo, rate each GOOD or BAD against NIST IR 8547, CNSA 2.0 and the December 2026 NSA/CISA warning, and write CRYPTO-AUDIT.md with a replacement plan for the bad ones. Changes no code.
argument-hint: "[optional: path to audit, e.g. services/payments]"
---

Audit the cryptography in: $ARGUMENTS

If no path was given, audit the whole repo in the current directory.

Run Steps 1–4 of the `cobuildx-ai-crypto-audit` skill in Repo mode:
inventory, classify, report, replacement plan.

- The only command to run is the skill's read-only scanner
  (`scripts/scan.py`); it writes to a temp folder by itself. If it can't
  run, continue with the manual sweep; don't stop to ask.
- Write only `CRYPTO-AUDIT.md` and `crypto-audit.json` at the root of the
  audited path. Never edit source, config, keys or certificates, and
  never run commands that change state.
- If `CRYPTO-AUDIT.md` already exists, read it first. Show what changed
  since that audit (new, fixed, and still-open findings) and overwrite it
  only after saying so.
- End with the verdict counts, every Critical finding, and the first
  wave of the plan. Ask whether the user wants you to start fixing
  wave 1.
