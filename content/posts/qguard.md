---
title: "qguard: find the cryptography a quantum computer will break"
date: 2026-12-04
tags: ["python", "security", "post-quantum", "cryptography"]
summary: "qguard audits code, websites, servers, keys and signatures for quantum-vulnerable cryptography, then gives a prioritised plan and post-quantum wrappers to fix it. A walkthrough in examples."
---

Data encrypted today can be recorded and decrypted later, once a large
quantum computer exists. [qguard](https://github.com/700799/qguard) finds
the cryptography that will break, tells you what to fix first, and ships
wrappers for ML-KEM, ML-DSA and hybrids so you can replace it.

It audits source code, dependencies, servers, websites, SSH, VPNs, keys,
certificates and software signatures.

- Code and full guide: [github.com/700799/qguard](https://github.com/700799/qguard)

![Diagram: targets go into qguard scan, which gives a score and ranked findings, then a report, then migration with the qguard.wrap module](../../img/qguard-flow.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install qguard` |
| **Python** | 3.9 or newer |
| **Scans** | Source code, dependencies, websites, servers, SSH, VPNs, keys, certificates, signatures |
| **Reports** | text, Markdown, HTML, JSON, SARIF, CycloneDX CBOM |
| **Wrappers** | ML-KEM, ML-DSA, hybrids, and liboqs algorithms with `qguard[oqs]` |
| **Exit codes** | `0` clean · `1` threshold reached · `2` bad arguments |

## Install

Needs Python 3.9 or newer.

```bash
pip install qguard                 # scanner + ML-KEM / ML-DSA wrappers
pip install "qguard[oqs]"          # + liboqs: HQC, Falcon, SLH-DSA, FrodoKEM, McEliece...

# straight from GitHub, for the latest code
pip install "git+https://github.com/700799/qguard"
```

```bash
qguard --version
qguard backends        # which post-quantum backends are usable here
```

## Example 1: scan a project

```bash
cd my-project
qguard scan .
```

```text
Score   83/100  (grade B)
Verdict Not quantum-ready: confidentiality depends on key exchange or encryption that a
        quantum computer breaks.
Found   0 critical  1 high  1 medium  0 low  2 info

== Protect confidentiality: harvest now, decrypt later (1) ==
[HIGH] X25519 key exchange
    at   app/session.py:14
  What to do:
   - Move key establishment to ML-KEM-768 (FIPS 203), ideally as a hybrid with X25519 ...
```

You get a score, a verdict, and findings grouped in the order to fix them.

| You want | Command |
|---|---|
| The reason and fix under every finding | `qguard scan . -v` |
| Only the serious ones | `qguard scan . --min-severity high` |
| Skip a folder | `qguard scan . --exclude "legacy/*"` |
| One file | `qguard scan path/to/file.py` |
| Several things at once | `qguard scan ./api ./web https://example.com` |

## Example 2: check a website

```bash
qguard web example.com
qguard web example.com:8443 api.example.com
```

It reports whether the server accepts post-quantum key exchange
(`X25519MLKEM768` and friends), whether TLS 1.3 is on, and what the
certificate chain is signed with. Only probe hosts you are authorised to
test. The probe sends a few ordinary TLS hellos and never logs in.

## Example 3: check signatures, keys and certificates

```bash
qguard sig release.tar.gz.asc          # OpenPGP signature
qguard sig app.exe installer.dll       # Authenticode
qguard sig app.jar app.apk             # JAR / APK v1 signing
qguard sig artifact.sigstore.json      # Sigstore / cosign bundle
qguard sig server.crt chain.pem id_ed25519.pub
```

And for a token:

```bash
qguard jwt eyJhbGciOiJFUzI1NiJ9.eyJzdWIiOiJ4In0.c2ln
```

## Example 4: make a report to share

The format follows the file extension.

```bash
qguard scan . -o quantum-report.html     # mobile-friendly page
qguard scan . -o quantum-report.md       # paste into an issue, PR or wiki
qguard scan . -o findings.json           # machine-readable
qguard scan . -o qguard.sarif            # GitHub code scanning
qguard scan . -o crypto.cbom.json        # CycloneDX 1.6 cryptographic BOM
```

Combine targets to get one report for a whole system:

```bash
qguard scan ./src https://example.com ssh://example.com -o report.html
```

## Example 5: gate CI on it

```yaml
# .github/workflows/qguard.yml
name: qguard
on: [push, pull_request]
jobs:
  qguard:
    runs-on: ubuntu-latest
    permissions: { contents: read, security-events: write }
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.13" }
      - run: pip install qguard
      - run: qguard scan . -o qguard.sarif --fail-on high
      - uses: github/codeql-action/upload-sarif@v3
        if: always()
        with: { sarif_file: qguard.sarif }
```

`--fail-on high` exits 1 when any high or critical finding exists. On an
existing codebase, start with `--fail-on critical`.

## Example 6: silence a false positive

```python
digest = hashlib.md5(data).hexdigest()  # qguard: ignore   (cache key, not security)
```

You can also put `qguard: ignore-file` in a file's first five lines, pass
`--exclude GLOB`, or list globs in a `.qguardignore` file.

## Example 7: replace RSA-OAEP, ECIES or sealed boxes

```python
from qguard.wrap import HybridKEM, seal, open_sealed

keys = HybridKEM().keygen()                 # do once; publish keys.public
blob = seal(keys.public, b"card=4242", aad=b"order-17")
plain = open_sealed(keys.secret, blob, aad=b"order-17")
```

![Diagram: X25519 and ML-KEM-768 together produce a shared secret, which ChaCha20-Poly1305 uses to encrypt the data](../../img/qguard-hybrid.svg)

`seal` is hybrid: X25519 plus ML-KEM-768, then ChaCha20-Poly1305. It stays
secure if either half holds.

## Example 8: replace ECDH / X25519 key agreement

```python
from qguard.wrap import HybridKEM

kem = HybridKEM()
server = kem.keygen()                              # server: publish server.public

ciphertext, client_secret = kem.encapsulate(server.public)   # client: send ciphertext
server_secret = kem.decapsulate(server.secret, ciphertext)   # server
assert client_secret == server_secret              # 32 bytes: feed your KDF / AEAD
```

Unlike Diffie-Hellman, a KEM is one-directional: one side has a key pair, and
the other encapsulates to it and sends the ciphertext.

## Example 9: replace RSA / ECDSA / Ed25519 signatures

```python
from qguard.wrap import HybridSignature

signer = HybridSignature()                  # Ed25519 + ML-DSA-65
keys = signer.keygen()
sig = signer.sign(keys.secret, b"release-1.0.tar.gz sha256=...")
ok = signer.verify(keys.public, b"release-1.0.tar.gz sha256=...", sig)   # True / False
```

A hybrid signature verifies only if both halves verify.

### Which wrapper replaces what

| You use today | Replace it with | What it combines |
|---|---|---|
| RSA-OAEP, ECIES, sealed boxes | `seal` / `open_sealed` | X25519 + ML-KEM-768, then ChaCha20-Poly1305 |
| ECDH, X25519 key agreement | `HybridKEM` | X25519 + ML-KEM-768 |
| RSA, ECDSA, Ed25519 signatures | `HybridSignature` | Ed25519 + ML-DSA-65 |
| One algorithm on its own | `KEM(...)`, `Signature(...)` | ML-KEM-768/1024, ML-DSA-44/65/87 |

## Example 10: use one algorithm directly

```python
from qguard.wrap import KEM, Signature

kem = KEM("ML-KEM-768")                     # or "ML-KEM-1024"
kp = kem.keygen()
ct, shared = kem.encapsulate(kp.public)
assert kem.decapsulate(kp.secret, ct) == shared

sig = Signature("ML-DSA-65")                # or "ML-DSA-44", "ML-DSA-87"
kp = sig.keygen()
assert sig.verify(kp.public, b"msg", sig.sign(kp.secret, b"msg"))
```

## Example 11: drive it from Python

```python
from qguard import scan, to_markdown, to_html, Severity

result = scan(["./src", "https://example.com", "ssh://example.com"])

for f in result.filtered(Severity.HIGH):
    print(f.location, "|", f.title, "->", f.recommendation)

open("report.md", "w").write(to_markdown(result))
open("report.html", "w").write(to_html(result))
```

## No terminal needed

The repository ships a GitHub Actions workflow called **Quantum-safe scan**.
Open **Actions**, pick it, press **Run workflow**, and type the targets. The
report lands on the run's Summary page, which makes it usable from a phone.
