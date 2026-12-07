# Detection patterns

Search for these patterns, then **read each hit in context**. A pattern
match isn't a finding until you know the algorithm, its parameters and
its purpose. Skip `node_modules/`, `vendor/`, `.venv/`, `dist/`, `build/`,
lock files and test fixtures, unless the user asks. List dependency
versions from manifests instead.

Search case-insensitively. Patterns below are regex fragments.

## Algorithm names (all languages)

`md5|sha1|sha-1|\bdes\b|3des|tripledes|desede|rc4|arcfour|rc2|blowfish|idea|ecb|cbc|ctr|gcm|chacha|aes(-|_)?(128|192|256)|rsa|ecdsa|ecdh|ed25519|ed448|x25519|x448|secp256|prime256v1|p-256|p-384|dsa|diffie|dhparam|pbkdf2|bcrypt|scrypt|argon2|hmac|ml-kem|mlkem|kyber|ml-dsa|mldsa|dilithium|slh-dsa|sphincs|falcon`

## Python

- `hashlib\.(md5|sha1|new\()`, `hashlib\.pbkdf2_hmac`
- `from Crypto|from Cryptodome` (PyCryptodome): `AES\.new\(.*MODE_(ECB|CBC|CTR|GCM)`, `DES|DES3|ARC4|Blowfish`, `RSA\.generate\((\d+)`, `PKCS1_v1_5`
- `cryptography.hazmat`: `algorithms\.(TripleDES|ARC4|Blowfish|AES)`, `modes\.(ECB|CBC|GCM)`, `rsa\.generate_private_key\(.*key_size`, `ec\.(SECP\w+)`, `ed25519|x25519`, `padding\.PKCS1v15`
- `ssl\.PROTOCOL_(TLSv1|SSLv)`, `verify=False`, `CERT_NONE`, `check_hostname\s*=\s*False`
- `jwt\.(encode|decode)\(.*algorithms?=`, `options=\{.*verify_signature.*False`
- `random\.(random|randint|choice)` near key/token/salt/nonce/otp
- `passlib`, `bcrypt\.gensalt\((\d+)`, `argon2`

## JavaScript / TypeScript (Node, browser)

- `crypto\.createHash\(['"](md5|sha1)`, `createHmac\(`
- `createCipheriv\(['"]([\w-]+)`, deprecated `createCipher\(`
- `generateKeyPair(Sync)?\(['"](rsa|ec|ed25519|dsa|dh)`, `modulusLength:\s*(\d+)`, `namedCurve`
- `crypto\.subtle\.(generateKey|importKey|encrypt|sign)\(` with `name:\s*['"](RSA-OAEP|RSASSA|ECDSA|ECDH|AES-CBC|AES-GCM)`
- `node-forge`, `crypto-js` (`CryptoJS\.(MD5|SHA1|DES|TripleDES|RC4|AES)`), `jsencrypt`, `elliptic`, `tweetnacl`
- `rejectUnauthorized:\s*false`, `NODE_TLS_REJECT_UNAUTHORIZED`, `secureProtocol|minVersion:\s*['"]TLSv1(\.1)?['"]`
- `jsonwebtoken`, `jose`: `algorithm:\s*['"](none|HS256|RS256|ES256)`, `algorithms:` missing on `verify`
- `Math\.random\(` near key/token/id/secret/nonce

## Java / Kotlin

- `MessageDigest\.getInstance\("(MD5|SHA-?1)`
- `Cipher\.getInstance\("([^"]+)"` (no mode means `AES/ECB/PKCS5Padding`)
- `KeyPairGenerator\.getInstance\("(RSA|EC|DSA|DH|Ed25519)`, `\.initialize\((\d+)`
- `Signature\.getInstance\("(\w+with\w+)`, e.g. `SHA1withRSA`, `SHA256withECDSA`
- `SSLContext\.getInstance\("(SSL|TLSv1|TLSv1\.1)`, `X509TrustManager` with an empty `checkServerTrusted`, `HostnameVerifier.*true`
- `new Random\(`, `SecureRandom`, BouncyCastle `org\.bouncycastle`
- Spring: `NoOpPasswordEncoder`, `MessageDigestPasswordEncoder`, `BCryptPasswordEncoder\((\d+)`

## Go

- `crypto/(md5|sha1|des|rc4|dsa)` imports
- `rsa\.GenerateKey\(.*,\s*(\d+)`, `elliptic\.P\d+`, `ecdsa\.`, `ed25519\.`, `ecdh\.`, `x509`
- `tls\.Config\{` with `MinVersion:\s*tls\.VersionTLS1[01]`, `InsecureSkipVerify:\s*true`, `CurvePreferences` (look for `X25519MLKEM768`)
- `math/rand` near key/token
- `cipher\.NewCBC|NewCTR|NewGCM`, `golang.org/x/crypto/(bcrypt|argon2|scrypt|chacha20poly1305)`

## .NET (C#)

- `MD5\.Create|SHA1\.Create|SHA1Managed|MD5CryptoServiceProvider`
- `DES\.Create|TripleDES|RC2|Rijndael`, `CipherMode\.ECB`
- `RSA\.Create\((\d+)`, `RSACryptoServiceProvider\((\d+)`, `ECDsa|ECDiffieHellman`
- `SslProtocols\.(Ssl3|Tls|Tls11)`, `ServerCertificateValidationCallback.*true`
- `new Random\(`, `Rfc2898DeriveBytes\(.*(\d+)`

## Rust, PHP, Ruby

- Rust: `md5|sha1` crates, `rsa::`, `p256|k256`, `ed25519_dalek`, `aes_gcm`, `rustls` (`kx_groups`, `X25519MLKEM768`), `danger_accept_invalid_certs`
- PHP: `md5\(|sha1\(|crypt\(|mcrypt_|openssl_encrypt\(.*'([\w-]+)'`, `password_hash\(.*PASSWORD_(DEFAULT|BCRYPT|ARGON2ID)`
- Ruby: `Digest::(MD5|SHA1)`, `OpenSSL::Cipher\.new\('([\w-]+)'`, `OpenSSL::PKey::RSA\.new\((\d+)`, `VERIFY_NONE`

## TLS, SSH and server config

- nginx: `ssl_protocols`, `ssl_ciphers`, `ssl_ecdh_curve`, `ssl_conf_command Groups`
- Apache: `SSLProtocol`, `SSLCipherSuite`, `SSLOpenSSLConfCmd Curves`
- HAProxy: `ssl-min-ver`, `ciphers`, `curves`
- OpenSSL config: `MinProtocol`, `CipherString`, `Groups`
- SSH: `sshd_config` / `ssh_config` `KexAlgorithms` (look for `mlkem768x25519-sha256` or `sntrup761x25519-sha512`), `HostKeyAlgorithms`, `Ciphers`, `MACs`; key files `id_rsa`, `id_ecdsa`, `id_ed25519`
- Java `java.security` `jdk.tls.disabledAlgorithms`, Spring `server.ssl.*`
- Kubernetes Ingress annotations `ssl-protocols`, `ssl-ciphers`; Envoy/Istio `tls_minimum_protocol_version`, `ecdh_curves`

## Infrastructure as code and cloud

- AWS: `aws_kms_key` `customer_master_key_spec` / `key_spec` (`RSA_*`, `ECC_*` = quantum-vulnerable; `SYMMETRIC_DEFAULT` = GOOD; `ML_DSA_*` = GOOD), `aws_lb_listener` `ssl_policy` (look for a `-PQ-` policy), `aws_acm_certificate` `key_algorithm`, CloudFront `minimum_protocol_version`, `aws_api_gateway_domain_name` `security_policy`
- GCP: `google_kms_crypto_key` `algorithm`, `google_compute_ssl_policy` `min_tls_version`, `profile`
- Azure: `azurerm_key_vault_key` `key_type`, `key_size`, `curve`, `min_tls_version`
- Certificates and keys in repo: `*.pem`, `*.crt`, `*.key`, `*.p12`, `*.pfx`, `*.jks`. Read the header only (`BEGIN RSA PRIVATE KEY`, `BEGIN EC PRIVATE KEY`, `BEGIN CERTIFICATE`). Never print the body. A committed private key is a Critical "hardcoded secret".

## Encodings and home-made schemes used as security

`z85|base64|btoa|atob|Buffer\.from\(.*'base64'|hashids|xor|rot13|obfuscat`.
For each, find where the decoded value is used. If a route, discount,
permission or identity depends on it with no MAC or signature, it's a
finding (see `classification.md`, Rule 1).

## Dependencies

Record crypto libraries and versions from `requirements*.txt`,
`pyproject.toml`, `package.json`, `pom.xml`, `build.gradle`, `go.mod`,
`*.csproj`, `Cargo.toml`, `composer.json`, `Gemfile`, base Docker images
(OpenSSL version). Flag libraries that are abandoned (`pycrypto`,
`crypto-js` 3.x, `node-rsa` old, `jsrsasign` old) and note whether the
library already supports ML-KEM / ML-DSA (see `replacements.md`).
