"""Generate the SVG figures used in the posts.

Run from the repository root:  python3 scripts/make_figures.py
Figures are written to static/img/. Every figure is a self-contained light
card, so it reads the same on the light and the dark theme.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "static" / "img"
INK, MUTED, GRID, AXIS, SURFACE = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#ffffff"
BLUE, ORANGE = "#257de0", "#f47230"
BLUE_SOFT, BLUE_LINE = "#eaf3fe", "#9dc8f7"
FONT = "-apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
W = 760


def _wrap(w, h, title, body):
    head = ""
    if title:
        head = f'<text x="24" y="34" font-size="15" font-weight="600" fill="{INK}">{escape(title)}</text>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'font-family="{FONT}" role="img" aria-label="{escape(title or "figure")}">'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{SURFACE}" stroke="{GRID}"/>'
        f"{head}{body}</svg>\n"
    )


def _save(name, svg):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf-8")


def flow(name, title, steps, per_row=5, accent=()):
    """Boxes joined by arrows. steps: list of (label, sublabel)."""
    gap, pad, top, bh, row_gap = 26, 24, 54, 64, 30
    bw = (W - 2 * pad - (per_row - 1) * gap) / per_row
    rows = [steps[i:i + per_row] for i in range(0, len(steps), per_row)]
    h = top + len(rows) * bh + (len(rows) - 1) * row_gap + 24
    parts = [
        '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>'
    ]
    idx = 0
    for r, row in enumerate(rows):
        y = top + r * (bh + row_gap)
        for c, (label, sub) in enumerate(row):
            x = pad + c * (bw + gap)
            hot = idx in accent
            fill, stroke = (BLUE, BLUE) if hot else (BLUE_SOFT, BLUE_LINE)
            ink, sub_ink = ("#ffffff", "#ffffff") if hot else (INK, MUTED)
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="8" fill="{fill}" stroke="{stroke}"/>')
            ly = y + (bh / 2 + 5 if not sub else bh / 2 - 3)
            parts.append(f'<text x="{x + bw / 2:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="{ink}">{escape(label)}</text>')
            if sub:
                parts.append(f'<text x="{x + bw / 2:.1f}" y="{y + bh / 2 + 15:.1f}" text-anchor="middle" font-size="11" fill="{sub_ink}">{escape(sub)}</text>')
            if c < len(row) - 1:
                parts.append(f'<line x1="{x + bw + 4:.1f}" y1="{y + bh / 2}" x2="{x + bw + gap - 4:.1f}" y2="{y + bh / 2}" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#a)"/>')
            idx += 1
        if r < len(rows) - 1:  # carry on to the next row
            x_end = pad + (len(row) - 1) * (bw + gap) + bw / 2
            x_start = pad + bw / 2
            my = y + bh + row_gap / 2
            parts.append(f'<path d="M{x_end:.1f} {y + bh + 3}V{my}H{x_start:.1f}V{y + bh + row_gap - 4}" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#a)"/>')
    _save(name, _wrap(W, h, title, "".join(parts)))


def tiles(name, title, items):
    """Stat tiles. items: list of (big, label)."""
    pad, gap, top, th = 24, 16, 54, 84
    n = len(items)
    tw = (W - 2 * pad - (n - 1) * gap) / n
    parts = []
    for i, (big, label) in enumerate(items):
        x = pad + i * (tw + gap)
        parts.append(f'<rect x="{x:.1f}" y="{top}" width="{tw:.1f}" height="{th}" rx="8" fill="{BLUE_SOFT}" stroke="{BLUE_LINE}"/>')
        parts.append(f'<text x="{x + tw / 2:.1f}" y="{top + 40}" text-anchor="middle" font-size="26" font-weight="700" fill="{INK}">{escape(big)}</text>')
        parts.append(f'<text x="{x + tw / 2:.1f}" y="{top + 64}" text-anchor="middle" font-size="12" fill="{MUTED}">{escape(label)}</text>')
    _save(name, _wrap(W, top + th + 24, title, "".join(parts)))


def grid(name, title, labels, per_row=3):
    """A grid of labelled tiles."""
    pad, gap, top, th = 24, 14, 54, 46
    tw = (W - 2 * pad - (per_row - 1) * gap) / per_row
    parts = []
    for i, label in enumerate(labels):
        x = pad + (i % per_row) * (tw + gap)
        y = top + (i // per_row) * (th + gap)
        parts.append(f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="{th}" rx="8" fill="{BLUE_SOFT}" stroke="{BLUE_LINE}"/>')
        parts.append(f'<text x="{x + tw / 2:.1f}" y="{y + th / 2 + 5:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="{INK}">{escape(label)}</text>')
    rows = -(-len(labels) // per_row)
    _save(name, _wrap(W, top + rows * th + (rows - 1) * gap + 24, title, "".join(parts)))


def bars(name, title, cats, series, fmt="{:,.0f}", note=""):
    """Horizontal bars. series: list of (name, color, [values])."""
    left, right, top = 170, 90, 58 if len(series) < 2 else 84
    bar_h, bar_gap, group_gap = 18, 2, 18
    plot_w = W - left - right
    vmax = max(v for _, _, vals in series for v in vals) or 1
    parts = []
    if len(series) > 1:
        lx = left
        for sname, color, _ in series:
            parts.append(f'<rect x="{lx}" y="50" width="12" height="12" rx="3" fill="{color}"/>')
            parts.append(f'<text x="{lx + 18}" y="60" font-size="12" fill="{MUTED}">{escape(sname)}</text>')
            lx += 30 + 7 * len(sname)
    y = top
    group_h = len(series) * bar_h + (len(series) - 1) * bar_gap
    for ci, cat in enumerate(cats):
        parts.append(f'<text x="{left - 12}" y="{y + group_h / 2 + 4:.1f}" text-anchor="end" font-size="12" fill="{INK}">{escape(cat)}</text>')
        for si, (_, color, vals) in enumerate(series):
            v = vals[ci]
            bw = max(plot_w * v / vmax, 0)
            by = y + si * (bar_h + bar_gap)
            if bw >= 1:
                r = min(4, bw / 2)
                parts.append(f'<path d="M{left} {by}h{bw - r:.1f}a{r} {r} 0 0 1 {r} {r}v{bar_h - 2 * r}a{r} {r} 0 0 1 -{r} {r}h-{bw - r:.1f}z" fill="{color}"/>')
            parts.append(f'<text x="{left + bw + 8:.1f}" y="{by + bar_h / 2 + 4:.1f}" font-size="12" fill="{INK}">{escape(fmt.format(v))}</text>')
        y += group_h + group_gap
    bottom = y - group_gap + 10
    parts.append(f'<line x1="{left}" y1="{top - 6}" x2="{left}" y2="{bottom}" stroke="{AXIS}"/>')
    h = bottom + (34 if note else 16)
    if note:
        parts.append(f'<text x="24" y="{h - 14}" font-size="11" fill="{MUTED}">{escape(note)}</text>')
    _save(name, _wrap(W, h, title, "".join(parts)))


def line(name, title, xs, ys, xlabel, ylabel, note=""):
    left, right, top, ph = 70, 60, 60, 170
    pw = W - left - right
    lo, hi = min(ys), max(ys)
    span = (hi - lo) or 1
    lo, hi = lo - span * 0.15, hi + span * 0.15
    px = lambda x: left + pw * (x - xs[0]) / (xs[-1] - xs[0])
    py = lambda v: top + ph * (1 - (v - lo) / (hi - lo))
    parts = []
    for k in range(4):
        gy = top + ph * k / 3
        gv = hi - (hi - lo) * k / 3
        parts.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{left + pw}" y2="{gy:.1f}" stroke="{GRID}"/>')
        parts.append(f'<text x="{left - 8}" y="{gy + 4:.1f}" text-anchor="end" font-size="11" fill="{MUTED}">{gv:.2f}</text>')
    pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(xs, ys))
    parts.append(f'<polyline points="{pts}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/>')
    for i, (x, v) in enumerate(zip(xs, ys)):
        parts.append(f'<circle cx="{px(x):.1f}" cy="{py(v):.1f}" r="4" fill="{BLUE}" stroke="{SURFACE}" stroke-width="2"/>')
        parts.append(f'<text x="{px(x):.1f}" y="{top + ph + 18}" text-anchor="middle" font-size="11" fill="{MUTED}">{x}</text>')
        if i in (0, len(xs) - 1):
            parts.append(f'<text x="{px(x) + 8:.1f}" y="{py(v) - 8:.1f}" font-size="12" fill="{INK}">{v:.2f}</text>')
    parts.append(f'<text x="{left + pw / 2}" y="{top + ph + 38}" text-anchor="middle" font-size="11" fill="{MUTED}">{escape(xlabel)}</text>')
    parts.append(f'<text x="24" y="{top - 12}" font-size="11" fill="{MUTED}">{escape(ylabel)}</text>')
    h = top + ph + (70 if note else 52)
    if note:
        parts.append(f'<text x="24" y="{h - 14}" font-size="11" fill="{MUTED}">{escape(note)}</text>')
    _save(name, _wrap(W, h, title, "".join(parts)))


def main():
    # lintex
    flow("lintex-loop.svg", "Where lintex sits in an agent's edit loop", [
        ("Agent edits", "a Python file"), ("lintex check", "runs from a hook"),
        ("Finding", "with why + fix"), ("Agent fixes", "from the fix line"), ("Clean", "exit code 0")], accent={1})
    tiles("lintex-rules.svg", "Four rule families", [
        ("LX1xx", "Hallucination guard"), ("LX2xx", "Banned patterns"),
        ("LX3xx", "Agent bloat"), ("LX4xx", "Agent artifacts")])
    # qguard
    flow("qguard-flow.svg", "From scan to migration", [
        ("Targets", "code, sites, servers, keys"), ("qguard scan", "one command"),
        ("Score + findings", "in fix order"), ("Report", "HTML, MD, SARIF, CBOM"),
        ("qguard.wrap", "post-quantum wrappers")], accent={1})
    flow("qguard-hybrid.svg", "What seal() does: secure if either half holds", [
        ("X25519", "classical"), ("+ ML-KEM-768", "post-quantum"),
        ("Shared secret", "from both"), ("ChaCha20-Poly1305", "encrypts the data")], per_row=4, accent={1})
    # skill-scoreboard
    flow("skill-ab.svg", "Every task runs twice", [
        ("Task YAML", "prompt + checks"), ("Control", "skills disabled"),
        ("Treatment", "skill injected"), ("Delta", "treatment − control"),
        ("Verdict", "KEEP, FIX, MERGE, RETIRE")], accent={3})
    bars("skill-tokens.svg", "Mean total tokens per run, shipped example",
         ["Control (no skill)", "Treatment (skill)"], [("tokens", BLUE, [65400, 33575])],
         note="The skill cut tokens by 48.7% while taking the pass rate from 0% to 100%.")
    # tunepac
    flow("tunepac-flow.svg", "One settings file, three commands", [
        ("my_model.yaml", "the only file you write"), ("tunepac validate", "seconds, no GPU"),
        ("tunepac train", "writes an adapter"), ("tunepac export", "merges into the base"),
        ("Standalone model", "plain transformers")], accent={1})
    # supersafe
    flow("supersafe-loop.svg", "The loop supersafe drives", [
        ("Probe", "or your scenario"), ("Agent harness", "tool loop"),
        ("Model", "live or scripted"), ("Guardrail", "ToolPolicy"),
        ("Tools + sandbox", "mock, docker, e2b")], accent={3})
    flow("supersafe-checks.svg", "Policy checks, in order. The first objection wins", [
        ("1. Registered tool?", ""), ("2. Arguments parse?", ""), ("3. Not on deny list?", ""),
        ("4. On allow list?", ""), ("5. Dangerous?", "if block_dangerous"), ("6. Under rate limits?", ""),
        ("7. Argument rules?", ""), ("Handler runs", "only if all pass")], per_row=4, accent={7})
    # baby-llm
    flow("baby-llm-flow.svg", "From config to a model you can run", [
        ("TOML config", "one recipe"), ("validate", "no torch import"),
        ("run", "SFT, LoRA or DPO"), ("eval", "held-out prompts"),
        ("export", "GGUF"), ("Run it", "llama.cpp or Ollama")], per_row=3, accent={2})
    line("baby-llm-loss.svg", "Training loss, first 40 steps of the tiny model",
         [10, 20, 30, 40], [3.6996, 3.1214, 2.9708, 2.8034], "optimizer step",
         "cross-entropy (nats per byte)", note="Values from the notebook's training log (434,816 parameters, CPU).")
    # bts-pivot
    flow("bts-pivot-flow.svg", "The triage loop", [
        ("DataFrame", "or a file path"), ("bp.fit", "picks the layout"),
        ("slice, toggle", "narrow and re-view"), ("spikes, novel", "what changed"),
        ("explain", "why this cell")], accent={1})
    bars("bts-pivot-spikes.svg", "Top spikes: rows observed in the bucket vs expected",
         ["185.220.101.47", "10.1.26.12", "10.3.9.233"],
         [("expected", ORANGE, [0, 6, 14]), ("observed", BLUE, [2500, 903, 158])],
         note="From spikes(\"timestamp\") on the notebook's weekend dataset. Expected is each row's own baseline.")
    # math10x
    tiles("math-numbers.svg", "Math10x in numbers", [
        ("9", "courses"), ("1,680", "practice problems"),
        ("3", "hint levels per problem"), ("5", "SAT mock tests")])
    bars("math-coverage.svg", "Practice problems per course",
         ["5th Grade", "6th Grade", "Algebra 1", "Geometry", "Trigonometry", "Precalculus",
          "AP Statistics", "AP Calculus AB", "SAT Math"],
         [("problems", BLUE, [160, 500, 140, 140, 140, 140, 140, 140, 180])],
         note="6th Grade is five strands of 100. Geometry also opens with the 100 6th-grade geometry problems.")
    flow("math-hints.svg", "The help ladder on a problem", [
        ("Nudge", "points at the idea"), ("Guide", "sets up the step"),
        ("Reveal", "shows the answer"), ("Explanation", "step by step"),
        ("Another way", "a second method")], accent={0})
    # tspbets and seasonal trading
    tiles("tsp-numbers.svg", "TSPBets at a glance", [
        ("5", "TSP funds tracked"), ("10", "strategies vote daily"),
        ("2", "transfers per month"), ("12:00", "noon Eastern cutoff")])
    flow("tsp-steps.svg", "How the daily call is made", [
        ("1. Real prices", "tsp.gov and FRED"), ("2. Search calendars", "yearly schedules"),
        ("3. TSP rules", "two moves a month"), ("4. Penalise luck", "drop the best month"),
        ("5. Take the vote", "top ten strategies"), ("6. Countdown", "to the noon cutoff")], per_row=3, accent={4})
    flow("tsp-cutoff.svg", "What the noon cutoff means", [
        ("Request", "before 12:00 noon ET"), ("Executes", "at that day's close"),
        ("Settled", "in the new fund next morning")], per_row=3, accent={0})
    flow("seasonal-pipeline.svg", "From a calendar to a ranking", [
        ("Fixed schedule", "twelve months"), ("Simulate", "under TSP rules"),
        ("Compare", "with all C and all G"), ("Luck check", "minus the best month"),
        ("Rank", "by holding period")], accent={1})
    flow("seasonal-edge.svg", "Where an edge could come from", [
        ("Sitting out", "the worst stretches"), ("Seasonality", "that is stubborn"),
        ("Being mechanical", "no in-the-moment calls")], per_row=3)
    flow("math-arcade-loop.svg", "The arcade rule", [
        ("Do math", "earn XP and stars"), ("Arcade opens", "3 minutes a day"),
        ("Games pause", "time is up"), ("15 min of math", "opens them again")], per_row=4, accent={3})
    # safe-web
    flow("safe-web-flow.svg", "How a scan is requested and served", [
        ("Sign in", "Clerk"), ("CAPTCHA", "Turnstile, every scan"),
        ("Allowlist", "approved domains"), ("Scan", "GitHub Actions"),
        ("Private result", "served from R2")], accent={3})
    flow("safe-web-gates.svg", "Three gates. All must pass", [
        ("Who", "Clerk sign-in"), ("A person, now", "fresh CAPTCHA"),
        ("Which domains", "allowlist")], per_row=3)
    grid("safe-web-tiles.svg", "Nine categories behind the barometer", [
        "Transport & TLS", "DNS & Domain", "Headers & Cookies",
        "Software Inventory", "Known CVEs", "Call-outs",
        "Ads & Trackers", "Runtime & Processes", "Exposure & Exploits"])
    # road to singularity
    flow("singularity-worlds.svg", "Five worlds, unlocked round by round", [
        ("The Capital", "stance, reciprocity"), ("The Home Front", "jobs, robots, fairness"),
        ("The Shadows", "attribution, insiders"), ("The Supply Lines", "export controls"),
        ("The Model Vault", "theft, jailbreaks")])
    bars("singularity-meters.svg", "Meters on screen by difficulty",
         ["Beginner", "Medium", "Advanced"], [("meters", BLUE, [4, 5, 8])])


if __name__ == "__main__":
    main()
