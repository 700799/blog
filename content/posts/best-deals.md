---
title: "Best Deals: a coupon directory that is honest about its data"
date: 2026-12-04
tags: ["sites", "deals", "static-sites"]
summary: "A zero-build static site with hundreds of hand-picked deals, each scored, ranked and linked to its source. The interesting part is how it labels what it does and does not know."
---

**Live site:** [700799.github.io/best-deals](https://700799.github.io/best-deals/) ·
**Code:** [github.com/700799/best-deals](https://github.com/700799/best-deals)

Best Deals is a curated directory of deals on popular brands and products:
596 hand-picked deals across 36 categories at the time of writing.

## Two pages

| Page | What it shows |
|---|---|
| **Overview** | Today's Top 10, a Top Deals rail, then a stats dashboard: totals by category, reliability mix, offer types, top stores and freshness |
| **Browse** | The deal grid, a category drawer, a filters drawer (search, sort, reliability) and a detail drawer per deal with the code and terms |

## Being honest about coupon codes

A coupon code cannot be truly tested without going through a real checkout,
and codes on aggregator sites go stale quickly. So the site is built for
transparency:

- **"Confirmed active at" a given time** means the code was listed as active on its
  linked source at that time. It does not mean it was tested at a checkout.
- **Every deal has a source link**, so you can check it yourself.
- **Every deal has a reliability tier.** Only High and Medium are kept. High
  means an official brand sale page or a strongly corroborated deal. Medium
  means a reputable deal site.
- **Every deal has a score** from 0 to 100. The top 30 or so are featured as
  Top Deals, and the top 10 form Today's Top 10.

Always confirm the discount applies before you pay. The site has no
affiliation with the brands listed and earns no commission.

## How it is built

A standalone static web app with no build step.
