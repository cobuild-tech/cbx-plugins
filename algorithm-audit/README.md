# algorithm-audit

Audit the cryptography in a codebase after the December 2026 NSA / CISA /
ONCD warning and NIST IR 8547.

1. **Check:** finds every algorithm in use: code (Python, JS/TS, Java,
   Kotlin, Go, C#, Rust, PHP, Ruby), TLS/SSH/server config, JWT,
   Terraform/KMS/certificates, key files and crypto dependencies.
2. **Rate:** each one is **GOOD** (reported, left as it is) or **BAD**
   (Critical: broken now; High: quantum-vulnerable; Medium: weak for the
   purpose), with the source for every verdict.
3. **Plan:** each BAD item gets a GOOD replacement (AES-256-GCM, Argon2id,
   SHA-256+, hybrid X25519MLKEM768, ML-DSA, TLS 1.3…), what it touches,
   and a wave in the migration order.

It writes `ALGORITHM-AUDIT.md` and `algorithm-audit.json`. It changes no code
unless you ask it to fix something.

## Install

```
/plugin install algorithm-audit --marketplace cobuild-tech/cbx-plugins
```

Other tools (Copilot, Codex, Cursor): see the [repo README](../README.md).

## Use

- Claude Code: `/algorithm-audit:audit` or `/algorithm-audit:audit services/payments`
- Any Claude app: paste code or config and ask "is this crypto safe?"

See [examples/sample-report.md](examples/sample-report.md).

## Contents

- `skills/cobuildx-ai-algorithm-audit/`: workflow and references
  (classification rules, detection patterns, replacements, report format,
  migration waves)
- `skills/cobuildx-ai-algorithm-audit/references/detection-patterns.md`:
  a fixed core sweep (same patterns every run, every folder) plus
  targeted patterns per language
- `agents/algorithm-inventory.md`: runs the sweep and triages every hit

The plugin ships no scripts or executables; it is markdown only.
- `commands/audit.md`: `/algorithm-audit:audit`

No data leaves your machine; the plugin makes no network calls.
