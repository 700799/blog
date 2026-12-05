---
title: "safe-web: a website security inspector in plain language"
date: 2026-12-05
tags: ["security", "web", "javascript", "cloudflare"]
summary: "safe-web scans a site in a headless browser and reports how safe it is in nine plain-language categories, with a barometer score, recommendations and a speed test. How it works, what it checks and how it is locked down."
---

**Code:** [github.com/700799/safe-web](https://github.com/700799/safe-web)

safe-web is a website security inspector. You sign in, enter an approved URL
(or let it spider), and it reports how safe the site is in nine
plain-language categories, with a barometer score, recommendations, a speed
test and a JSON API.

![Diagram: sign in, solve the CAPTCHA, pass the allowlist, the scan runs on GitHub Actions, and the private result is served from R2](../../img/safe-web-flow.svg)

## At a glance

| | |
|---|---|
| **What it does** | Scans a website and scores how safe it is |
| **Categories** | Nine, each with findings and recommendations |
| **Stack** | All JavaScript: Next.js on Cloudflare Workers, scanner in Node |
| **Scanner runs on** | GitHub Actions, in a headless browser |
| **Sign-in** | Clerk, plus a Cloudflare Turnstile CAPTCHA on every scan |
| **Results** | Private, stored in R2, served only to signed-in users |

## What it checks

![Nine tiles: Transport and TLS, DNS and Domain, Headers and Cookies, Software Inventory, Known CVEs, Call-outs, Ads and Trackers, Runtime and Processes, Exposure and Exploits](../../img/safe-web-tiles.svg)

| Tile | What is inspected |
|---|---|
| Transport & TLS | HTTPS redirect, certificate validity, expiry and key, TLS versions including legacy 1.0/1.1, HSTS |
| DNS & Domain | A/AAAA/NS/MX/CAA records, SPF, DMARC, DNSSEC, domain age and expiry, dangling CNAMEs, punycode |
| Headers & Cookies | CSP, clickjacking, nosniff, referrer and permissions policy, CORS reflection, version leaks, cookie flags |
| Software Inventory | An SBOM built from headers, markup, script URLs and runtime globals; outdated and end-of-life software |
| Known CVEs | Built-in landmark rules (Heartbleed, Drupalgeddon, Apache 2.4.49 and more), OSV.dev, NVD, known-exploited flag |
| Call-outs | Every host the page contacts, classified; compromised CDNs, malware hosts, missing SRI |
| Ads & Trackers | Ad networks, pop-unders, forced redirects, permission bait, session replay, fingerprinting |
| Runtime & Processes | An activity timeline, late call-outs, the browser process tree the site spawns, downloads, miners, hidden iframes, drift since the last scan |
| Exposure & Exploits | Debug and error pages, secrets in page source, insecure login forms, mixed content, exposed API specs and source maps, identity misconfigurations |

The **speed test** (TTFB, FCP, LCP, TBT, CLS, page weight and request count,
with fixes) is shown beside the barometer. It does not affect the safety
score.

## How the pieces fit

| Piece | Where it runs | What it does |
|---|---|---|
| `web/` | Cloudflare Workers (Next.js via OpenNext) | Sign-in, CAPTCHA, allowlist, rate limit, triggers the scan, serves results |
| `private-scan.yml` | GitHub Actions | Runs the headless-browser scan and uploads results to R2 |
| `lib/`, `bin/` | Node, locally or in CI | The scanner core |
| Triage model | Any OpenAI-compatible endpoint | Reviews findings and marks likely false positives |

A Cloudflare Worker can't run Chromium, so the scanner stays on GitHub
Actions and the Worker only gates and serves.

## Three gates before any scan

![Diagram: three gates in a row. Clerk sign-in proves who you are, a Turnstile CAPTCHA is checked on every scan, and the allowlist decides which domains may be scanned](../../img/safe-web-gates.svg)

| Gate | What it proves |
|---|---|
| Clerk sign-in | Who you are |
| Turnstile CAPTCHA | That a person asked for this scan; checked fresh every time |
| Domain allowlist | Which domains may be scanned |

All three must pass. There is no allow-all, and each user is rate-limited.

## Fewer false positives

Two things keep the report honest.

**404 calibration.** Before any active probing, the scanner requests a couple
of paths that cannot exist, such as `/zzz-nonexistent-xyz123`. A server that
answers `200` for everything would otherwise turn every probe into a finding.

**The noise toggle.** It hides informational items, low-confidence matches
(for example a CVE matched only on a version banner) and anything the triage
model dismissed. Then it recalculates the barometer from what is left.

## The triage model

After the rule-based checks, a small language model reviews the findings,
marks likely false positives and writes a two-sentence verdict.

| Setting | Default | Notes |
|---|---|---|
| `SAFEWEB_AI_URL` | GitHub Models when `GITHUB_TOKEN` is present | Point it at a local model in Ollama if you prefer |
| `SAFEWEB_AI_MODEL` | `openai/gpt-4o-mini` | Any small model |
| `SAFEWEB_AI_KEY` | `GITHUB_TOKEN` | For other providers |
| `SAFEWEB_AI` | on | Set to `off` to disable |

Scanned content is untrusted, so the model can only annotate. It cannot
delete findings, and it cannot dismiss critical or high findings that have
direct evidence. If the model is unreachable, the scan finishes without it.

## Example 1: run the scanner locally

```bash
npm install && npx playwright install chromium
node bin/scan.js example.com --spider 5 --observe 30 --out /tmp/safeweb-api
npm test                     # scans the deliberately insecure site in test/fixture.js
```

## Example 2: request a scan through the API

```text
POST /api/scan
{ "url": "example.com", "turnstileToken": "..." }
```

This needs a valid Clerk session. The gate checks you, the CAPTCHA, the
allowlist and the rate limit before it triggers anything.

## Example 3: read the results

```text
GET /api/result/{host}              full report (findings, call-outs, process trace, CVEs, speed, graph)
GET /api/result/{host}/screenshot   page screenshot
GET /api/scan/{scanId}              scan status (queued / done / error)
GET /api/list                       your recent scans
```

## Example 4: inspect the raw traffic with mitmproxy

```bash
node bin/debug-proxy.js                                   # one shell
SAFEWEB_BROWSER_PROXY=http://127.0.0.1:8080 \
  node bin/scan.js example.com --active                   # another
```

## Example 5: run the web app locally

```bash
cd web && npm install && npm run dev
npm test                     # gate unit tests (allowlist, Turnstile, auth order)
```

## What it will not do

The identity checks are passive and report-only. The scanner inspects tokens
the site already issued, the OAuth parameters in links and redirects, and
which identity provider is in use. It never forges tokens, submits
credentials, sprays passwords or attempts sign-up.

Active probes are always off from the web app. Only a maintainer running the
scanner directly can enable them, for sites they are authorised to test. They
are read-only GETs, and no exploit payloads are ever sent.

## Limits worth knowing

| Limit | Why |
|---|---|
| Process tracing covers the browser only | Processes on the server cannot be observed remotely by any tool |
| Some flaws are flagged, not proven | SQL injection, access-control bugs and Log4Shell-style flaws need authorised exploit testing |
| Version-based CVE matches are leads | They are labelled low confidence unless the flaw is known-exploited or the version was read from the running page |
| Private addresses are refused | Loopback, link-local and private ranges are blocked during a scan |
