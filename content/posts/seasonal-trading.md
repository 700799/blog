---
title: "Seasonal trading in the TSP: calendars, not predictions"
date: 2026-12-02
tags: ["finance", "tsp", "seasonality", "backtesting"]
summary: "A seasonal strategy is a fixed twelve-month schedule of fund moves. How TSPBets searches for these calendars, tests them under the real transfer rules, and guards against fooling itself."
---

**Live site:** [tspbets.com](https://tspbets.com)

A seasonal strategy does not predict anything. It is a fixed twelve-month
schedule: move into this fund on this trading day, every year. This post
explains how [TSPBets]({{< relref "tspbets.md" >}}) finds, tests and ranks
these calendars.

Nothing here is investment advice. Seasonal patterns are weak, noisy and not
guaranteed.

## What a seasonal strategy is

| | Seasonal calendar | Discretionary trading |
|---|---|---|
| **Decision made** | Once, in advance | Every time, in the moment |
| **Inputs** | The date | News, mood, forecasts |
| **Same next year?** | Yes | No |
| **Can be backtested?** | Yes, exactly | Not really |

A calendar is made of rules like these two, which the site uses as its own
examples:

| Example rule | Meaning |
|---|---|
| Into S on the 6th trading day of May | Count trading days from the start of the month, then move |
| Into C five days before month end | Count trading days back from the end of the month, then move |

Names on the site read the same way: "I in winter", "S in summer",
"S in May–Jul".

## From a calendar to a ranking

![Diagram: a fixed yearly schedule is simulated under the TSP rules, compared with holding all C and all G, re-measured without its best month, and then ranked](../../img/seasonal-pipeline.svg)

| Stage | What happens |
|---|---|
| 1. Write the schedule | A fixed twelve-month plan of fund moves |
| 2. Simulate it | Run it over the price history under the real TSP transfer rules |
| 3. Compare | Put it next to "all C, never touch it" and "all G" |
| 4. Remove the best month | See how much of the record survives |
| 5. Rank | Across holding periods from six months to twenty years |

## Why the TSP rules change everything

Most seasonal backtests assume you can trade whenever you like. TSP
participants cannot.

| TSP rule | Effect on a calendar |
|---|---|
| Two interfund transfers a month | A calendar that needs a third move in a month does not get it |
| After two, only a move into G | The third move, if any, can only be a retreat |
| Noon Eastern cutoff | A move executes at that day's close only if requested before noon |
| Trading days only | "The 6th trading day" skips weekends and market holidays |

Every calendar on the site is simulated under these exact constraints, so
nothing on the board is untradeable.

## Three patterns the calendars lean on

| Pattern | The claim |
|---|---|
| The summer lull | Stocks have tended to do less in the summer months |
| The turn-of-month effect | Returns have tended to cluster around the end and start of a month |
| The small-cap January tendency | Small companies have tended to do well early in the year |

These have persisted for decades across many markets. They are also weak and
noisy. The site's "Which months pay" table shows the month-by-month averages
directly, so you can look at the evidence instead of taking the claim on
trust.

![Diagram of three sources of edge: sitting out the worst stretches, seasonality that is stubborn, and being mechanical](../../img/seasonal-edge.svg)

## The election-cycle lens

The site can also rank strategies by the presidential election cycle. The
return is computed from each strategy's own results in matching years, so the
list still grades the strategy and not the market.

| Cycle year | Name | Example |
|---|---|---|
| 1 | Post-election | 2025 |
| 2 | Midterm | 2026 |
| 3 | Pre-election | 2027 |
| 4 | Election | 2028 |

Each number shows how many completed years it rests on. A small count means a
big grain of salt. A ten-year "year digit" cycle was tried and retired: two or
three observations per digit is folklore, not evidence.

## How it guards against fooling itself

Calendars are chosen because they did well in the past. That is
curve-fitting, and the site says so. A calendar that beat the C Fund for a
decade may beat it by nothing at all for the next one.

| Guard | What it does |
|---|---|
| Real transfer limits | Removes calendars you could not have traded |
| Luck penalty | Discounts a record that lived in one great month |
| Plain benchmarks | Shows all-C and all-G next to every result |
| Frozen calendars | Chosen calendars are saved, then judged on months they were never fitted to |
| Walk-forward curve | Measures the out-of-sample record on purpose |
| No-lookahead tests | The code is tested so a rule cannot see tomorrow's price |

### Why freezing matters

If the best calendars are rediscovered every night on a price series that has
grown by one day, every return shown is in-sample by construction. Freezing a
calendar changes that.

| Approach | What the record means |
|---|---|
| Re-search every night | Always fitted to the data it is shown against |
| Freeze, then score | A calendar frozen in March is, by June, judged on months it never saw |

That second case is the honest test.

## How to read a seasonal result

| Question to ask | Why |
|---|---|
| Does it beat all-C on my holding period? | If not, doing nothing was better |
| How bad was its worst drop? | A similar return with a smaller drop is the real appeal |
| What happens without its best month? | One month should not carry the record |
| How many years is this based on? | Few years means weak evidence |
| Could I have made these trades? | Only if it fits two transfers a month |

## Not advice

Seasonality is a tendency in past prices, not a promise. Backtested
performance does not predict returns. Verify the TSP transfer rules and
deadlines at tsp.gov, and make your own decision.
