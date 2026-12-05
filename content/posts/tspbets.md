---
title: "TSPBets: one decision a day for your TSP"
date: 2026-12-03
tags: ["finance", "tsp", "backtesting", "cloudflare"]
summary: "TSPBets asks one question each day: should your Thrift Savings Plan be in stock funds or in the G Fund? Ten mechanical strategies vote, inside the real TSP transfer rules. How it works and where it can be wrong."
---

**Live site:** [tspbets.com](https://tspbets.com)

TSPBets is for Thrift Savings Plan participants. It reduces the TSP to one
decision a day: **be in the market (the C, S and I funds) or be in G.** The
call comes from a vote among mechanical strategies, and every one of them is
simulated under the transfer rules TSP actually gives you.

Nothing in this post or on the site is investment advice. Backtested
performance does not predict returns.

![TSPBets at a glance: 5 TSP funds tracked, 10 strategies vote each day, 2 transfers allowed per month, 12:00 noon Eastern cutoff](../../img/tsp-numbers.svg)

## At a glance

| | |
|---|---|
| **Site** | [tspbets.com](https://tspbets.com) |
| **The question** | In stock (C, S, I) or in cash (G), today |
| **Who decides** | The top ten strategies, by vote |
| **Rules built in** | Two interfund transfers a month, noon Eastern cutoff |
| **Data** | Daily TSP share prices from tsp.gov, macro series from FRED |
| **Refresh** | Every weekday evening after the close |
| **Stack** | Next.js on Cloudflare Workers, with D1 and KV |

## Two states, not five funds

| State | Funds | What it means |
|---|---|---|
| In the market | C, S, I | Your money is in stock |
| In G | G | Your money is in cash, and the G Fund never falls |

The F Fund is deliberately ignored. There are no allocations to mix and no
discretion. It is one binary call.

## How the call is made

![Diagram of six steps: start from real prices, search trading calendars, run them through the real TSP rules, penalise luck, take the vote, and show the countdown](../../img/tsp-steps.svg)

| Step | What happens | In plain terms |
|---|---|---|
| 1. Start from real prices | Daily closing share prices for all five TSP funds, from tsp.gov, plus macro series from the St. Louis Fed | The prices are the same ones your TSP statement uses |
| 2. Search trading calendars | A search finds the best-performing yearly calendars for every holding period, from six months to twenty years | The computer tries thousands of "move on this day every year" plans and keeps the ones that worked |
| 3. Apply the real TSP rules | Every strategy is simulated under the two-transfer limit and the noon cutoff | If a plan needed a third trade you are not allowed to make, it does not get one here either |
| 4. Penalise luck | Each strategy is re-measured with its single best month removed | It checks whether the whole record was really just one good month |
| 5. Take the vote | The top ten strategies each hold something today | Whatever most of them are doing right now is the site's call |
| 6. Show the countdown | Time left before the cutoff, and which close your transfer executes at | A heads-up is not useful if you see it a day late |

## The TSP rules, as the site encodes them

These are the highest-consequence logic in the app, and the backtester and
the countdown share one module for them.

| Rule | Detail |
|---|---|
| Transfer limit | Two unrestricted interfund transfers per calendar month |
| After both are used | The only transfer accepted is one moving your entire balance into the G Fund |
| Reset | The allowance resets on the 1st |
| Cutoff | Requests received before 12:00 noon Eastern on a business day execute at that day's closing share prices |
| After the cutoff | The request rolls to the next business day |
| Non-trading days | Weekends and market holidays are skipped |

![Diagram: a request before noon Eastern executes at that day's close, and your money is in the new fund the next morning](../../img/tsp-cutoff.svg)

This matters for backtests. A strategy that wants to trade daily gets pinned
by the same two-moves-a-month budget you have. Always verify the rules and
deadlines at tsp.gov before acting.

## The luck penalty

Strip a strategy's single best month and see how much of its record
evaporates. A strategy whose whole edge lived in one month is marked down.

| Record with the best month removed | What it suggests |
|---|---|
| Barely changes | The result came from many months, not one |
| Mostly disappears | A one-hot-month hero, discounted in the rankings |

## Where an edge could come from

The site is specific about this instead of mystical.

| Source | The idea |
|---|---|
| Sitting out the worst stretches | Most of buy-and-hold's pain comes from a few long drawdowns. A calendar parked in G during those keeps a similar return with a smaller worst drop |
| Stubborn seasonality | Some calendar-month patterns have persisted for decades. They are weak, noisy and not guaranteed, but they are measurable |
| Being mechanical | A fixed calendar removes the decision from the person having the worst week of their year |

The [seasonal trading post]({{< relref "seasonal-trading.md" >}}) goes into
the calendars themselves.

## The honest part

The strategies are chosen because they did well in the past. That is the
definition of curve-fitting, and it means the top of the table always looks
better than the future is likely to be.

The site does three things about that:

| Safeguard | What it does |
|---|---|
| Real transfer limits | Nothing on the board is untradeable |
| Luck penalty | You can dial it up and watch one-month heroes sink |
| Plain benchmarks | Every number sits next to the plain C Fund and G Fund results, so you can see what doing nothing would have got you |

If a strategy cannot beat "all C, never touch it" on your holding period, the
table says so.

## What else is on the site

| Feature | What it is |
|---|---|
| Top 10 strategies | The ranked list behind the vote |
| Build your own | Pick your own council of strategies |
| Weekly brief | Published after Friday's close |
| Countdown | Time left before the noon Eastern cutoff |
| How it works | The method, in plain terms |

## How it is built

| Piece | Role |
|---|---|
| Next.js on Cloudflare Workers | The app |
| D1 and KV | Storage, including the precomputed signal matrix |
| Nightly cron (weekdays, about 18:45 Eastern) | Refetches prices, rebakes the matrix, snapshots forward-only returns, publishes the weekly brief on Fridays |
| Vitest | Tests for the TSP rules, the market calendar, the backtester and no-lookahead |
| Clerk (optional) | Sign-in and leaderboards |

The "no-lookahead" tests are worth a mention. A backtest that peeks at
tomorrow's price is the easiest way to fool yourself, so the test suite
checks for it directly.

## Not advice

TSPBets backtests mechanical rules on published share prices. Backtested
performance does not predict returns. Nobody behind the site knows your
situation. Verify the two-transfer limit and the noon Eastern cutoff at
tsp.gov before acting on anything it shows.
