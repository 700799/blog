---
title: "Kid Internet Safety Guide: ten measures, and how kids get around each"
date: 2026-05-29
tags: ["sites", "guides", "security", "parenting"]
summary: "A single-page parent's guide to locking down and monitoring children's internet access. Every measure comes with setup steps, an example config and the common bypass."
---

**Live site:** [700799.github.io/kid-safety](https://700799.github.io/kid-safety/) ·
**Code:** [github.com/700799/kid-safety](https://github.com/700799/kid-safety)

Most parental-control advice stops at "turn on the filter". This guide adds
the part that matters: how children commonly get around each control, so you
know what you are actually getting.

## Ten measures

The guide covers ten concrete measures, including:

- A Firewalla on the home network
- `/etc/hosts` blocking
- DNS filtering with OpenDNS, CleanBrowsing or NextDNS
- Net Nanny
- Router parental controls
- Apple Screen Time and Google Family Link
- A family VPN such as Circle or Bark

## What you get for each one

| Part | Why it is there |
|---|---|
| Why it matters | So you can decide whether it is worth your time |
| Step-by-step setup | So you can finish it in one sitting |
| A copyable example configuration | So you are not starting from a blank file |
| How children commonly bypass it | So you know the limits before you rely on it |

The page also lists ten peer-reviewed research citations on why monitoring
matters.

## The idea behind it

No single control holds up alone. DNS filtering is easy to set up and easy to
step around. Device controls are stronger and need more upkeep. Layering a
few of them, and knowing where each one leaks, works better than trusting any
one tool.
