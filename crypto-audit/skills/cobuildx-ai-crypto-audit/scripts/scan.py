#!/usr/bin/env python3
"""Deterministic first pass of a crypto audit.

Walks a repo with a fixed pattern set and writes every candidate hit, so
every audit run starts from the same list. It never rates anything; the
model reads each hit and decides. Secret-looking literals are masked.

  python3 scan.py <repo-root>

Writes crypto-scan.json (full) and crypto-scan.txt (compact listing) to a
fresh folder under the system temp directory and prints their paths. No
shell redirection is needed.

Standard library only. Read-only: it never writes inside the repo.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from collections import Counter, defaultdict

SKIP_DIRS = {
    ".git", "node_modules", "vendor", ".venv", "venv", "env", "__pycache__",
    "dist", "build", "out", "target", ".next", ".nuxt", "coverage", ".idea",
    ".vscode", "bower_components", ".terraform", ".gradle", "Pods",
}
SKIP_FILES = re.compile(
    r"(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|Cargo\.lock|"
    r"go\.sum|composer\.lock|Gemfile\.lock|\.min\.(js|css)|\.map)$")
TEXT_EXT = {
    ".py", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".java", ".kt", ".kts",
    ".scala", ".go", ".cs", ".vb", ".rs", ".php", ".rb", ".swift", ".m", ".c",
    ".h", ".cc", ".cpp", ".hpp", ".ex", ".exs", ".erl", ".clj", ".dart", ".lua",
    ".pl", ".sh", ".bash", ".zsh", ".ps1", ".tf", ".tfvars", ".hcl", ".yml",
    ".yaml", ".json", ".toml", ".ini", ".cfg", ".conf", ".config", ".properties",
    ".xml", ".gradle", ".env", ".sql", ".vue", ".svelte", ".html", ".md",
}
TEXT_NAMES = {
    "Dockerfile", "Makefile", "Jenkinsfile", "Vagrantfile", "nginx.conf",
    "sshd_config", "ssh_config", "httpd.conf", "haproxy.cfg", "openssl.cnf",
    "java.security", ".env", "Gemfile", "Procfile",
}
KEY_EXT = {".pem", ".key", ".crt", ".cer", ".der", ".p12", ".pfx", ".jks",
           ".keystore", ".pub", ".asc", ".gpg", ".kdbx", ".ppk", ".p8"}
KEY_NAMES = re.compile(r"^(id_(rsa|dsa|ecdsa|ed25519)(\.pub)?|.*\.key|\.env(\..*)?)$")
MAX_BYTES = 1_000_000

# category -> regex. Order is the order categories appear in the output.
PATTERNS = [
    ("hash-weak", r"(md5|md4|ripemd|crc32|sha-?1(?![0-9]))"),
    ("hash", r"\b(sha-?(224|256|384|512)|sha3|blake2|blake3|createHash|MessageDigest|hashlib)\b"),
    ("cipher-weak", r"(\b(3des|des3|desede|des-ede\w*|tripledes|arcfour|blowfish|des-(cbc|ecb|cfb|ofb))\b|\b(DES|RC4|RC2|ECB|IDEA)\b|\b(rc4|rc2|ecb)\b|['\"]des['\"])"),
    ("cipher", r"\b(aes(-|_)?(128|192|256)?|chacha20|xchacha|gcm|cbc|ctr|createCipher(iv)?|Cipher\.getInstance|AESGCM|AesGcm|secretbox)\b"),
    ("public-key", r"\b(ethers|web3|mnemonic|HDNode|HDNodeWallet|rsa|ecdsa|ecdh|ed25519|ed448|x25519|x448|secp256k1|secp\d+r1|prime256v1|p-?256|p-?384|p-?521|dsa|diffie|dhparam|elliptic|generateKeyPair|KeyPairGenerator|modulusLength|namedCurve)\b"),
    ("pqc", r"\b(ml-?kem|mlkem|kyber|ml-?dsa|mldsa|dilithium|slh-?dsa|sphincs|falcon|X25519MLKEM768|lms|xmss)\b"),
    ("mac-kdf", r"\b(hmac|createHmac|kmac|hkdf|pbkdf2|Rfc2898DeriveBytes|scrypt|bcrypt|argon2(id|i|d)?|passlib|password_hash)\b"),
    ("rng-weak", r"(Math\.random|\brandom\.(random|randint|choice|randrange)|java\.util\.Random|new Random\(|\bmath/rand\b|\brand\(\)|\bmt_rand\b|\buniqid\b)"),
    ("rng", r"\b(randomBytes|getRandomValues|randomUUID|randomInt|SecureRandom|secrets\.(token|choice)|os\.urandom|crypto/rand|RandomNumberGenerator)\b"),
    ("jwt", r"\b(jwt|jws|jwe|jose|jsonwebtoken|express-jwt|pyjwt|alg(orithms?)?\s*[:=]|HS256|HS384|HS512|RS256|ES256|PS256|EdDSA)\b"),
    ("tls", r"\b(ssl_protocols|ssl_ciphers|ssl_ecdh_curve|SSLProtocol|SSLCipherSuite|TLSv1(\.[0-3])?|SSLv[23]|MinVersion|minVersion|min_tls_version|minimum_protocol_version|ssl_policy|security_policy|secureProtocol|ciphers|CurvePreferences|KexAlgorithms|HostKeyAlgorithms|Groups)\b"),
    ("verify-off", r"(rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED|verify\s*=\s*False|CERT_NONE|check_hostname\s*=\s*False|InsecureSkipVerify\s*:\s*true|danger_accept_invalid_certs|VERIFY_NONE|ServerCertificateValidationCallback|TrustAll|NoopHostnameVerifier)"),
    ("secret-assign", r"(?i)\b[\w.]*(secret|passw(or)?d|passphrase|api_?key|private_?key|priv_?key|signing_?key|enc(ryption)?_?key|hmac_?key|salt|token_?key|cookie_?secret|session_?secret|ctf_?key)\w*\s*[:=]\s*(['\"`][^'\"`\s]{4,}|[A-Za-z0-9+/=_\-]{8,}\s*$)"),
    ("secret-use", r"(jwt\.sign\(|createHmac\(|\bhmac\.new\(|HMAC\.new\(|Mac\.getInstance|SecretKeySpec\(|cookieParser\(|cookie-parser|express-session|session\(\s*\{|SESSION_SECRET|SECRET_KEY|app\.secret_key|secret\s*:\s*['\"`])"),
    ("key-material", r"-----BEGIN [A-Z0-9 ]*(PRIVATE KEY|CERTIFICATE|PUBLIC KEY|PGP)[A-Z ]*-----"),
    ("encoding-as-security", r"\b(z85|hashids|btoa|atob|base64|b64encode|b64decode|rot13|xor)\b"),
    ("kms-iac", r"\b(aws_kms_key|customer_master_key_spec|key_spec|key_usage|google_kms_crypto_key|azurerm_key_vault_key|aws_acm_certificate|key_algorithm|tls_private_key|aws_lb_listener|google_compute_ssl_policy|cloudfront|viewer_certificate)\b"),
    ("crypto-dep", r"[\"']?(cryptography|pycryptodome|pycrypto|pyjwt|python-jose|crypto-js|node-forge|jsrsasign|node-rsa|jsonwebtoken|express-jwt|jose|ethers|web3|tweetnacl|libsodium|bcrypt|bcryptjs|argon2|bouncycastle|bcprov|jjwt|nimbus-jose|golang\.org/x/crypto|ring|rustls|openssl|hashids|z85|otplib|speakeasy|@simplewebauthn/[\w-]+)[\"']?\s*[:=]?\s*[\"'^~>=<]*\s*[\d][\w.\-]*"),
]
CASE_SENSITIVE = {"secret-assign", "cipher-weak"}
COMPILED = [(c, re.compile(p, 0 if c in CASE_SENSITIVE else re.IGNORECASE)) for c, p in PATTERNS]
SKIP_PATH = re.compile(r"(^|/)(i18n|l10n|locales?|translations?|lang)(/|$)")
OWN_OUTPUT = {"CRYPTO-AUDIT.md", "crypto-audit.json"}
TEST_PATH = re.compile(r"(^|/)(tests?|spec|__tests__|e2e|cypress|fixtures?|mocks?)(/|$)|\.(spec|test)\.\w+$")
DOC_EXT = {".md", ".html"}


def area(rel: str) -> str:
    if TEST_PATH.search(rel):
        return "test"
    if os.path.splitext(rel)[1].lower() in DOC_EXT:
        return "docs"
    return "code"


def entropy_like(s: str) -> bool:
    """True for literals that look like keys or secrets, not module names or prose."""
    if re.fullmatch(r"[A-Z0-9]+(_[A-Z0-9]+)+", s) or re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", s):
        return False  # ENUM_NAMES and kebab-case identifiers
    if " " in s or "/" in s or "${" in s or "." in s and not any(ch.isdigit() for ch in s):
        return False
    kinds = sum([any(c.islower() for c in s), any(c.isupper() for c in s), any(c.isdigit() for c in s)])
    return kinds >= 2 and len(set(s)) >= 8
LONG_LITERAL = re.compile(r"(['\"`])([^'\"`]{12,})\1")
B64ISH = re.compile(r"[A-Za-z0-9+/=_\-]{24,}")


SECRET_CATS = {"secret-assign", "secret-use", "key-material"}
IMPORT_LINE = re.compile(r"^\s*(import\b|from\s+\S+\s+import\b|.*\brequire\(|.*\bimport\()")


def _algo_like(lit: str) -> bool:
    """Literals that name an algorithm, mode, curve or module are kept."""
    if lit.startswith(("-----BEGIN", "<")):
        return True
    return any(rx.search(lit) for c, rx in COMPILED if c not in SECRET_CATS and c != "crypto-dep") and len(lit) <= 40


def mask(line: str, cats=()) -> str:
    """Hide anything that could be a secret value; keep algorithm names."""
    line = re.sub(r"-----BEGIN ([A-Z0-9 ]+)-----.*?(-----END [A-Z0-9 ]+-----|$)",
                  lambda m: f"-----BEGIN {m.group(1)}----- <key body masked>", line)
    if SECRET_CATS & set(cats) and not IMPORT_LINE.match(line):
        line = re.sub(r"(['\"`])((?:(?!\1).)+)\1",
                      lambda m: m.group(0) if _algo_like(m.group(2))
                      else f"{m.group(1)}<{len(m.group(2))} chars>{m.group(1)}", line)
        line = re.sub(r"(?i)\b((\w*(secret|passw(or)?d|passphrase|salt|token|apikey|api_key|private_key|ctf_key))\s*[:=]\s*)(b?)([^'\"`\s<(\[{][^\s#,;)]*)",
                      lambda m: f"{m.group(1)}{m.group(5)}<{len(m.group(6))} chars>", line)
    else:
        line = LONG_LITERAL.sub(lambda m: f"{m.group(1)}<{len(m.group(2))} chars>{m.group(1)}"
                                if entropy_like(m.group(2)) else m.group(0), line)
        line = B64ISH.sub(lambda m: f"<{len(m.group(0))} chars>" if entropy_like(m.group(0)) else m.group(0), line)
    return line.strip()[:200]


def is_text(path: str, name: str) -> bool:
    _, ext = os.path.splitext(name)
    return ext.lower() in TEXT_EXT or name in TEXT_NAMES or name.startswith(".env")


def key_file_header(path: str) -> str:
    try:
        with open(path, "rb") as f:
            head = f.read(4096)
    except OSError:
        return "unreadable"
    if head.startswith(b"\x03\xd9\xa2\x9a"):
        return "KeePass database"
    m = re.search(rb"-----BEGIN ([A-Z0-9 ]+)-----", head)
    if m:
        return "PEM " + m.group(1).decode()
    if head[:2] == b"\x30\x82":
        return "DER (binary ASN.1)"
    if head.startswith(b"ssh-") or head.startswith(b"ecdsa-"):
        return "OpenSSH public key " + head.split(b" ")[0].decode(errors="replace")
    if head.startswith(b"PuTTY-User-Key-File"):
        return "PuTTY private key"
    text = head.decode("utf-8", errors="replace").strip()
    if text and all(32 <= ord(c) < 127 or c in "\r\n\t" for c in text):
        return f"plain-text secret ({len(text)} chars)"
    return "binary"


def scan(root: str) -> dict:
    root = os.path.abspath(root)
    hits, key_files = [], []
    files_by_top = Counter()
    hits_by_top = Counter()
    skipped = Counter()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        rel_dir = os.path.relpath(dirpath, root)
        if SKIP_PATH.search(rel_dir.replace(os.sep, "/")):
            skipped["translation files"] += len(filenames)
            dirnames[:] = []
            continue
        top = rel_dir.split(os.sep)[0] if rel_dir != "." else "(root)"
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            _, ext = os.path.splitext(name)
            if ext.lower() in KEY_EXT or KEY_NAMES.match(name):
                key_files.append({"file": rel, "header": key_file_header(path)})
                hits_by_top[top] += 1
                if not is_text(path, name):
                    files_by_top[top] += 1
                    continue
            if name in OWN_OUTPUT or SKIP_FILES.search(name) or not is_text(path, name):
                skipped["not text or lock file"] += 1
                continue
            try:
                if os.path.getsize(path) > MAX_BYTES:
                    skipped["over 1 MB"] += 1
                    continue
                with open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
            except OSError:
                skipped["unreadable"] += 1
                continue
            files_by_top[top] += 1
            for n, line in enumerate(lines, 1):
                line = line[:4000]
                cats = [c for c, rx in COMPILED if rx.search(line)]
                if cats:
                    hits.append({"file": rel, "line": n, "area": area(rel.replace(os.sep, "/")),
                                 "categories": cats, "text": mask(line, cats)})
                    hits_by_top[top] += 1
    per_file = defaultdict(int)
    for h in hits:
        per_file[h["file"]] += 1
    return {
        "root": root,
        "coverage": {
            "top_level": {t: {"files_scanned": files_by_top[t], "hits": hits_by_top[t]}
                          for t in sorted(set(files_by_top) | set(hits_by_top))},
            "skipped_dirs": sorted(SKIP_DIRS),
            "skipped_files": dict(skipped),
            "files_with_hits": len(per_file),
            "total_hits": len(hits),
        },
        "key_files": key_files,
        "category_counts": dict(Counter(c for h in hits for c in h["categories"])),
        "hits": hits,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root")
    ap.add_argument("--out-dir", help="folder for the output files (default: a new temp folder)")
    a = ap.parse_args()
    if not os.path.isdir(a.root):
        print(f"not a directory: {a.root}", file=sys.stderr)
        return 2
    result = scan(a.root)
    out_dir = a.out_dir or tempfile.mkdtemp(prefix="crypto-scan-")
    os.makedirs(out_dir, exist_ok=True)
    json_path = os.path.join(out_dir, "crypto-scan.json")
    txt_path = os.path.join(out_dir, "crypto-scan.txt")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    with open(txt_path, "w", encoding="utf-8") as f:
        print_brief(result, out=f)
    cov = result["coverage"]
    print(f"scanned {sum(v['files_scanned'] for v in cov['top_level'].values())} files, "
          f"{cov['total_hits']} hits in {cov['files_with_hits']} files, "
          f"{len(result['key_files'])} key files")
    print(f"listing: {txt_path}")
    print(f"full:    {json_path}")
    return 0


def print_brief(result: dict, per_file: int = 12, out=sys.stdout) -> None:
    """Compact listing for the model: code first, then tests and docs."""
    w = lambda text="": out.write(text + "\n")
    by_file = defaultdict(list)
    for h in result["hits"]:
        by_file[h["file"]].append(h)
    w("## Coverage")
    for top, v in result["coverage"]["top_level"].items():
        w(f"- {top}: {v['files_scanned']} files, {v['hits']} hits")
    w(f"- skipped: {result['coverage']['skipped_files']}")
    w("\n## Key and secret files")
    for k in result["key_files"]:
        w(f"- {k['file']}: {k['header']}")
    for want in ("code", "test", "docs"):
        files = [f for f, hs in by_file.items() if hs[0]["area"] == want]
        if not files:
            continue
        w(f"\n## Hits in {want} files ({len(files)})")
        for f in sorted(files):
            hs = by_file[f]
            w(f"### {f} ({len(hs)})")
            shown = hs if want == "code" else hs[:per_file]  # never truncate code files
            for h in shown:
                w(f"{h['line']}: [{','.join(h['categories'])}] {h['text']}")
            if len(hs) > len(shown):
                w(f"... {len(hs) - len(shown)} more in the JSON")

if __name__ == "__main__":
    sys.exit(main())
