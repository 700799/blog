---
title: "A daily mortgage rates dashboard with no backend"
date: 2026-12-04
tags: ["sites", "finance", "dashboards", "github-actions"]
summary: "A single-page dashboard of daily U.S. mortgage rates from several sources, with the rates that drive them. GitHub Actions fetches the data; GitHub Pages serves it."
---

**Live site:** [700799.github.io/mortgage-rates](https://700799.github.io/mortgage-rates/) ·
**Code:** [github.com/700799/mortgage-rates](https://github.com/700799/mortgage-rates)

One page that answers "where are mortgage rates today, and why?"

## What is on the page

- **A multi-source rate table**: Freddie Mac PMMS, Optimal Blue OBMMI,
  Mortgage News Daily and Bankrate.
- **An interactive chart** built on TradingView Lightweight Charts, with a
  crosshair, zoom and pan, series toggles, area fill and a log scale.
- **A range toggle**: 1D, 1W, 1M, 3M, 6M, 1Y, 3Y, 5Y. It filters the chart
  and the trend sparklines together.
- **Driver rates**: 10-year and 30-year Treasury, Fed Funds, SOFR and the MBS
  spread.
- **Macro context**: S&P 500, CPI, Core PCE, unemployment, GDP, housing
  starts and sales.
- **Key indicators**: the yield curve, the dollar index, VIX, consumer
  sentiment and M2.
- **A daily news feed**, paginated, on a rolling 10-day window.

## How it works

```text
GitHub Actions (daily 11:00 UTC) → fetch_data.py → FRED API + RSS feeds
  → /data/*.json (committed) → GitHub Pages serves the page
```

The page itself is one `index.html`, one CSS file and one JavaScript module.
There is no build step and no server. A scheduled workflow fetches the data,
commits it as JSON, and the page reads those files.

A static site that a scheduled workflow keeps fresh needs no hosting beyond
GitHub Pages and has no server to maintain.

## Run your own copy

Get a free FRED API key and add it to the repository as a secret named
`FRED_API_KEY`. The workflow does the rest.
