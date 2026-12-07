---
name: audit
description: Audit every cryptographic algorithm in this repo, rate each GOOD or BAD against NIST IR 8547, CNSA 2.0 and the December 2026 NSA/CISA warning, and write ALGORITHM-AUDIT.md with a replacement plan for the bad ones. Changes no code.
argument-hint: "[optional: path to audit, e.g. services/payments]"
---

Audit the cryptography in: $ARGUMENTS

If no path was given, audit the whole repo in the current directory.

Run Steps 1–4 of the `cobuildx-ai-algorithm-audit` skill in Repo mode:
inventory, classify, report, replacement plan.

- Don't run shell commands. The inventory uses only read-only search
  (`Grep`, `Glob`, `Read`) with the skill's core sweep patterns.
- Write only `ALGORITHM-AUDIT.md` and `algorithm-audit.json` at the root of the
  audited path. Never edit source, config, keys or certificates, and
  never run commands that change state.
- If `ALGORITHM-AUDIT.md` already exists, read it first. Show what changed
  since that audit (new, fixed, and still-open findings) and overwrite it
  only after saying so.
- End with the verdict counts, every Critical finding, and the first
  wave of the plan. Ask whether the user wants you to start fixing
  wave 1.
