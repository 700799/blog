---
title: "skill-scoreboard: do your Claude Code skills earn their keep?"
date: 2026-11-06
tags: ["python", "pypi", "claude-code", "evaluation"]
summary: "A skill is a Markdown file, so reading it tells you nothing about whether it works. skill-scoreboard runs every task twice, with and without the skill, and ranks a whole library on the difference."
---

A Claude Code skill is instructions in a Markdown file. That makes it easy to
write and impossible to evaluate by reading. A capable model often finishes
the task with or without the skill, so "the tests passed" proves nothing.

[skill-scoreboard](https://pypi.org/project/skill-scoreboard/) measures it.
Every task runs twice: **control** with skills disabled and **treatment** with
the skill injected. The difference is the skill's value.

- PyPI: [pypi.org/project/skill-scoreboard](https://pypi.org/project/skill-scoreboard/)
- Code: [github.com/700799/skill-scoreboard](https://github.com/700799/skill-scoreboard)
- Notebook: [04-skill-scoreboard.ipynb](https://github.com/700799/notebooks/blob/main/04-skill-scoreboard.ipynb)

![Diagram: a task runs once with skills disabled and once with the skill injected; the difference is the skill's value and leads to a verdict](../../img/skill-ab.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install skill-scoreboard` |
| **Python** | 3.11 or newer |
| **One skill, deeply** | `skill-scoreboard ab task.yaml` |
| **A whole library** | `skill-scoreboard audit ./skills`, then `rank` |
| **Runs offline** | Yes, with `--no-llm` and `--runner replay` |
| **Verdicts** | KEEP · FIX · MERGE · RETIRE |

## Install

```bash
pip install skill-scoreboard      # installs the `skill-scoreboard` command
```

Requires Python 3.11+. Live runs need the Claude Code CLI on `PATH`.
Everything else runs offline with `--no-llm` and `--runner replay`.

## Example 1: what an A/B result looks like

| metric | control | treatment | delta |
|---|---|---|---|
| pass rate | 0% | 100% | +100pp |
| mean total tokens | 65,400 | 33,575 | -48.7% |
| duplicate tool calls | 3.0 | 0.0 | -3.0 |
| file re-reads | 2.0 | 0.0 | -2.0 |
| skill activation | 0% | 100% | +100pp |

![Bar chart: mean total tokens per run were 65,400 without the skill and 33,575 with it](../../img/skill-tokens.svg)

This is real output from the shipped examples. The skill took the task from
failing to passing and halved the tokens.

## Example 2: the full pipeline, offline

```bash
skill-scoreboard validate examples/tasks/*.yaml examples/probes.yaml       # schema-check
skill-scoreboard --no-llm audit examples/skills --json runs/audit.json     # Tier 0: lint + overlap
skill-scoreboard mine ~/.claude/projects --skills-dir examples/skills --json runs/mine.json
skill-scoreboard --no-llm ab examples/tasks/pydev-fastapi-pydantic-01.yaml \
    --runner replay --trials 2 \
    --control-fixture tests/fixtures/ndjson/loopy_no_skill.ndjson \
    --treatment-fixture tests/fixtures/ndjson/success_with_skill.ndjson
skill-scoreboard rank examples/skills --audit runs/audit.json --runs runs \
    --mine runs/mine.json --md runs/leaderboard.md
```

Drop `--runner replay` and its fixtures to run against the real CLI.

## Example 3: write a task

```yaml
id: pydev-fastapi-pydantic-01
description: "Verify the fastapi-schema skill refactors raw dicts into Pydantic v2 models."
target_skill: "../skills/fastapi-schema/SKILL.md"

workspace:
  initial_files:
    app.py: |
      from fastapi import FastAPI
      app = FastAPI()

prompt: "Refactor app.py to return a Pydantic model."

run_limits:
  max_turns: 6            # -> claude --max-turns
  max_budget_usd: 0.15    # -> claude --max-budget-usd

evaluations:
  - type: skill_activation
    expected: "fastapi-schema"
  - type: pydev_static
    linters: [ruff, mypy]
    strict: true
  - type: pydev_tests
  - type: ast_assertions
    assertions:
      - {file: app.py, kind: decorator_used, value: field_validator}
      - {file: app.py, kind: forbidden_decorator, value: validator}
  - type: trajectory_efficiency
    max_duplicate_tool_calls: 1
    max_file_re_reads: 2
  - type: llm_judge
    rubric: "Did the code use Pydantic V2 `@field_validator` syntax?"
```

The schema is strict. Unknown fields and unknown evaluation types fail at
load time, not in the middle of a run.

## Example 4: check adherence with the AST

The `ast_assertions` block above turns "used Pydantic v2 `@field_validator`,
never the v1 `@validator`" into a test. The available kinds are
`decorator_used`, `call_used`, `import_used`, `class_inherits`,
`function_defined`, and a `forbidden_*` variant of each.

```yaml
- type: ast_assertions
  assertions:
    - {file: app.py, kind: decorator_used, value: field_validator}
    - {file: app.py, kind: forbidden_decorator, value: validator}
```

## Example 5: catch the bypass

A skill whose tasks pass while its activation rate stays low is not working.
The model is solving the problem from what it already knows, and the skill is
along for the ride. Three independent checks expose this:

1. `skill_activation`: did the `Skill` tool actually fire for the target skill?
2. `ast_assertions`: are the prescribed constructs present and the forbidden ones absent?
3. `llm_judge`: a rubric for what static analysis can't see.

That pattern gets flagged **FIX** instead of being counted as a success.

## Example 6: triage a whole library by cost

| Tier | Command | Cost | Produces |
|---|---|---|---|
| 0 · Static | `skill-scoreboard audit <dir>` | free | Lint findings + overlap clusters |
| 1 · Triggers | `skill-scoreboard audit <dir> --probes probes.yaml` | cheap | Precision/recall/F1 + confusion matrix |
| 2 · A/B | `skill-scoreboard ab <task.yaml>` | real runs | Measured value lift |
| Critic | `skill-scoreboard audit <dir> --critic` | one call/skill | Rewrite suggestions |
| Mining | `skill-scoreboard mine <transcripts>` | free | Real-world activation frequency and cost |

Tier 0 finds the free problems: vague descriptions, skills whose body costs
thousands of tokens per activation, dead file references and near-duplicates.

## Example 7: the ranked leaderboard

| rank | skill | score | confidence | recommendation | reasons |
|---|---|---|---|---|---|
| 1 | `fastapi-schema` | 1.00 | 55% | **KEEP** | clears every tier that has run |
| 3 | `helpful-helper` | 0.43 | 15% | **FIX** | blocking lint findings: dead-reference; composite 0.43 is mid-range |

Each skill gets one of four recommendations:

- **KEEP**: clears every tier that has run.
- **FIX**: blocking lint errors, weak triggering, a mid-range score, or the bypass signature.
- **MERGE**: overlaps a higher-scoring sibling.
- **RETIRE**: measured, with no pass-rate lift, no token savings and weak triggering.

## How the score works

```text
lint 0.15 · trigger 0.25 · ab 0.40 · critic 0.20      (override with --weights)

ab = 0.50 × pass-rate lift + 0.25 × token savings + 0.25 × adherence
```

Every score carries a confidence: the share of the weight that is backed by
evidence. Ranking shrinks the score toward a neutral 0.5 for whatever is
missing.

```text
ranked = composite × confidence + 0.5 × (1 − confidence)
```

So an unmeasured skill cannot outrank a measured one, and a skill is never
retired on static lint alone.

## One detail worth knowing

The control arm uses `claude -p --disable-slash-commands`, not `--bare`.
`--bare` still resolves skills, so a `--bare` baseline would quietly load the
skill under test and understate its value.
