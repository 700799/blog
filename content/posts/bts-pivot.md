---
title: "bts-pivot: pivot tables that fit themselves, for log triage"
date: 2026-11-14
tags: ["python", "pypi", "security", "data-analysis"]
summary: "bts-pivot looks at a DataFrame and picks a sensible pivot for you, then helps you find what changed: spikes, new entities, surprising cells. Examples on a weekend of security logs."
---

Most log triage starts with the same question: what should I even pivot on?
[bts-pivot](https://pypi.org/project/bts-pivot/) answers it for you. Hand it
a DataFrame and it fits a pivot, then gives you tools to find the cells that
matter: spikes, drops, new entities and anything that breaks the usual
pattern.

- PyPI: [pypi.org/project/bts-pivot](https://pypi.org/project/bts-pivot/)
- Notebook: [06-bts-pivot.ipynb](https://github.com/700799/notebooks/blob/main/06-bts-pivot.ipynb)

The examples use the notebook's dataset: 49,167 rows of made-up auth,
firewall and proxy events from one weekend, with a few attacks planted in it.

![Diagram: a DataFrame goes into bp.fit, which picks the layout; then slice and toggle, spikes and novel, and explain](../../img/bts-pivot-flow.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install bts-pivot` |
| **Import** | `import bts_pivot as bp` |
| **Input** | A pandas DataFrame, a file path, or a DuckDB table |
| **First call** | `bp.fit(df)` |
| **Finds** | Spikes, drops, new entities, surprising cells, event chains |
| **Also ships** | A CLI, a Jupyter explorer and an MCP server |

## Install

```bash
pip install bts-pivot
pip install "bts-pivot[plot,parquet,duckdb,cluster,mcp,jupyter]"   # everything
```

## Example 1: no data? use the built-in sample

```python
import bts_pivot as bp

demo = bp.sample.auth_logs(n=3000)
print(demo.columns.tolist())
# ['timestamp', 'user', 'host', 'event', 'method', 'src_ip', 'latency_ms', 'mfa']
bp.fit(demo).describe()
```

## Example 2: let it fit

```python
v = bp.fit(logs)
print(v.describe(), "| confidence:", v.confidence)
# sum(bytes) by host x timestamp (6 h) | confidence: medium
```

It chose the rows, the columns, the measure and the time bucket.

## Example 3: ask for alternatives

```python
for i, layout in enumerate(v.suggest(5), 1):
    print(i, layout.describe())
```

```text
1 sum(bytes) by host x timestamp (6 h)
2 sum(bytes) by host x action > timestamp (week)
3 sum(bytes) by host x action
4 sum(bytes) by host x event
5 sum(bytes) by user (top 39) x timestamp (6 h)
```

## Example 4: flip between pivot and histogram

```python
h = v.toggle()
print(h.describe(), "| is_hist:", h.is_hist)
# sum(bytes) by host x timestamp (6 h) | is_hist: True
```

Same layout, same data, same filters. Only the rendering changes, and
`h.toggle()` takes you back.

## Example 5: stack filters

```python
v401 = v.slice(action="login").slice(status=401)
print(v401.title())
# pivot · sum(bytes) by host x timestamp (6 h) · 4,415 rows of 49,167 · slices: action=login & status=401
```

Slices take equality, lists, ranges, `">= p95"`, `"last 24h"`, regex and
query strings.

## Example 6: fix part of the layout yourself

```python
ips = bp.fit(logs, rows=["src_ip"], cols=["action"], agg="count")
print(ips.describe())
# count by src_ip (top 39) x action
ips.slice(status=401).style(heat="row")
```

## Example 7: ask why a cell looks like that

```python
e = ips.explain("185.220.101.47", "login")
print(e)
```

```text
src_ip=185.220.101.47 × action=login: count = 2,500 · ×3.5 what independence of the axes
predicts · 100% of its row, 18% of its column, 5.1% of the table · rank 7 of 240 cells
What sets these rows apart: `country` is 'RU' for 100% of these rows vs 0% elsewhere (×201);
`event` is 'login_fail' for 100% of these rows vs 4% elsewhere (×22); `status` is '401' for
100% of these rows vs 9% elsewhere (×10)
```

One call, and the brute-force source is described in plain words. `rows()`
returns the raw records behind the same cell.

## Example 8: what changed, and when

```python
ips.spikes("timestamp").head(4)
```

```text
              row            bucket   kind  observed  expected   score
0  185.220.101.47  2026-10-31 00:00  spike    2500.0       0.0  2500.00
1      10.1.26.12  2026-11-01 00:00  spike     903.0       6.0   366.20
2         (other)  2026-11-02 06:00   drop     788.0    4564.0   -55.89
3      10.3.9.233  2026-11-01 18:00  spike     158.0      14.0    38.49
```

![Bar chart: 185.220.101.47 had 2,500 rows against 0 expected, 10.1.26.12 had 903 against 6, and 10.3.9.233 had 158 against 14](../../img/bts-pivot-spikes.svg)

Each row's time series is compared with a robust baseline of its own other
buckets. Both planted bursts come out on top. The `drop` in the last bucket is
a partial bucket, not an incident. That is the first thing to check whenever
the final bucket drops.

## Example 9: what appeared

```python
v.novel("src_ip", "host", since="2026-10-31", n=400)
v.novel("country", "user", since="24h")
v.novel("user_agent", "user")
```

`novel` splits the rows at a point in time and checks everything seen after
it against the history before. It returns four kinds of finding: new entity,
new pair, new value and fan-out. Here it surfaces a country that first
appeared in the last 24 hours and a `python-requests` user agent nobody had
used before.

## Example 10: drill and re-bucket

```python
v.coarser("src_ip")                       # roll IPs up to /24 subnets
v.level("timestamp", "hour_of_day")       # fold time into hour of day
v.histogram("bytes", by="source", bins="auto")
```

## Example 11: sequences of events

```python
bp.chains(logs, "event", by="user", time="timestamp")    # Markov transition matrix as a pivot
bp.regimes(logs, "event", by="user", time="timestamp")   # HMM-decoded behavioural regimes
```

## Example 12: findings and LLM context, without calling a model

```python
v.insights(sensitivity=0.5)     # ranked local findings
v.llm_context()                 # markdown context
v.prompt("Which host should I look at first?")   # a self-contained prompt packet
```

## Example 13: the command line

```bash
bts-pivot weekend.parquet --rows source --cols event --count
bts-pivot weekend.parquet --slice status=401 --hist --on bytes --by source
bts-pivot weekend.parquet --chains event --by user --time timestamp
python -m bts_pivot --demo auth --layout
```

```text
pivot · count by source x event · 49,167 rows
event     allow login_ok download logout login_fail   deny upload
source
auth      5,548    3,490    2,437  1,603      3,253  1,206  1,132
firewall  6,163    3,836    2,726  1,755        731  1,448  1,252
proxy     4,122    2,366    2,818  1,154        431    898    798
```

## Example 14: files bigger than memory, and DuckDB

```python
bp.survey("big.parquet")                           # survey and plan first
bp.fit("big.parquet", memory_budget_mb=512)        # paged aggregation past the budget
bp.fit("duckdb://events.db?table=logs")            # SQL pushdown for the table build
```

## Quick reference

| Call | What it does |
|---|---|
| `bp.fit(df)` | Auto-fit a pivot; `rows=`, `cols=`, `values=`, `agg=` fix any part |
| `v.suggest(n)`, `v.confidence` | Ranked alternative layouts; how clear the winner was |
| `v.toggle()` | Pivot to histogram and back |
| `v.slice(...)` | Stack filters |
| `v.explain(row, col)`, `v.rows(row, col)` | Why a cell looks like that; the rows behind it |
| `v.spikes("timestamp")` | Spikes, drops and shifts against a seasonal baseline |
| `v.novel(entity, attr, since=)` | New entities, pairs, values and fan-outs |
| `v.anomalies(n)`, `v.compare(...)` | Surprising cells; one side against the rest |
| `v.style(...).html()`, `v.svg()` | Self-contained markup, no JavaScript |
| `bp.explore(df)` | The Jupyter explorer |
| `bts-pivot-mcp` | An MCP server, so an agent can ask while the log stays on disk |

The notebook walks through the full case: a slow credential-stuffing run on
Sunday at 03:00 that a dashboard's totals never showed.
