# Report format

Write two files at the root of the audited scope. Never include key
material or secret values in either.

## ALGORITHM-AUDIT.md

```markdown
# Cryptography audit: <repo or path>

Date: <YYYY-MM-DD> · Scope: <paths> · Standards checked: NIST IR 8547, CNSA 2.0, NIST SP 800-131A, SP 800-63B, Dec 2026 NSA/CISA advisory

## Summary

| Verdict | Count |
|---|---|
| GOOD (keep) | n |
| BAD – Critical | n |
| BAD – High (quantum-vulnerable) | n |
| BAD – Medium | n |
| REVIEW (needs info) | n |

<3–5 sentences: the biggest risks in plain words, what is already fine,
and the first thing to do.>

## GOOD: keep as is

| ID | Location | Algorithm | Purpose | Why it's good |
|---|---|---|---|---|
| G1 | src/store.py:42 | AES-256-GCM, random nonce | data at rest | AEAD, 256-bit key `[CNSA2]` |

## BAD: needs replacement

| ID | Severity | Location | Algorithm | Purpose | Why it's bad | Source | Deadline |
|---|---|---|---|---|---|---|---|
| B1 | Critical | auth/user.js:17 | MD5 | password storage | fast unsalted hash | `[SP63B]` | now |

## REVIEW: needs information

| ID | Location | Finding | What's missing |
|---|---|---|---|

## Not visible from the repo

<Managed services, HSMs, partner endpoints, load-balancer policies set
outside the code. Ask the owner for each.>

## Coverage

Core sweep: complete / partial (say what was skipped). Files scanned: n. Hits: n (code n, test n, docs n).

| Folder | Files | Hits | Findings | Dismissed (main reasons) |
|---|---|---|---|---|

## Replacement plan

| Wave | IDs | Target | Change | Touches | Verify | Roll back |
|---|---|---|---|---|---|---|
| 1 | B1 | Argon2id | rehash on login | password table | test asserts `$argon2id$` prefix | keep MD5 check path until migrated |

## Sources
<only the source codes actually cited, with their full names>
```

## algorithm-audit.json

```json
{
  "scope": "path",
  "date": "YYYY-MM-DD",
  "summary": {"good": 0, "critical": 0, "high": 0, "medium": 0, "review": 0},
  "findings": [
    {
      "id": "B1",
      "verdict": "BAD",
      "severity": "critical",
      "file": "auth/user.js",
      "line": 17,
      "algorithm": "MD5",
      "parameters": "",
      "library": "node:crypto",
      "purpose": "password-storage",
      "reason": "fast unsalted hash",
      "sources": ["SP63B"],
      "deadline": "now",
      "replacement": "Argon2id",
      "wave": 1
    }
  ],
  "not_visible": ["ALB TLS policy managed in another repo"],
  "coverage": {"sweep": "complete", "files": 0, "hits": 0, "findings": 0, "dismissed": 0,
               "folders": {"lib": {"files": 0, "hits": 0, "findings": 0, "dismissed": 0}}}
}
```

`verdict` is `GOOD`, `BAD` or `REVIEW`. `severity` is `critical`,
`high`, `medium` or `null` for GOOD. `wave` is `null` for GOOD.
