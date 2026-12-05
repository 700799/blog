---
title: "lintex: a linter for Python written by coding agents"
date: 2026-11-18
tags: ["python", "pypi", "linting", "ai-agents"]
summary: "lintex catches the mistakes LLM coding agents actually make: hallucinated imports, removed APIs, SQL built with f-strings, swallowed exceptions and elided code. Examples of every part of it."
---

Coding agents make a particular set of mistakes. They import names that do
not exist, call APIs that were removed two versions ago, build SQL with
f-strings, and replace half a file with `# ... rest of the code unchanged`.
[lintex](https://pypi.org/project/lintex/) is a fast linter aimed at exactly
those, and every finding comes with an explanation an agent can act on.

- PyPI: [pypi.org/project/lintex](https://pypi.org/project/lintex/)
- Code: [github.com/700799/lintex](https://github.com/700799/lintex)
- Notebook: [01-lintex.ipynb](https://github.com/700799/notebooks/blob/main/01-lintex.ipynb)

![Diagram: an agent edits a file, lintex checks it from a hook, the finding carries a why and a fix, the agent applies the fix, and the check comes back clean](../../img/lintex-loop.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install lintex` |
| **Command** | `lintex check` |
| **Reads** | Python source files |
| **Reports** | Findings with a `why` and a `fix` |
| **Output formats** | pretty, concise, full, JSON, GitHub annotations |
| **Exit codes** | `0` clean · `1` violations · `2` usage error |

## Install

```bash
pip install lintex            # or: uv tool install lintex / pipx install lintex
pip install "lintex[yaml]"    # if you want .lintex.yaml configuration
```

## Example 1: one minute to a working setup

```bash
pip install lintex
cd your-project
lintex init --hooks   # config + Claude Code hook, status line, git hook
lintex doctor         # confirms each piece, with the command to run for anything missing
lintex check          # lint the project
```

`lintex init` adds a commented `[tool.lintex]` block to `pyproject.toml` and
refuses to touch a configuration that already exists.

## Example 2: what a finding looks like

```text
app/db.py  2 errors
  7:21    ✖ error   LX201  SQL statement built with an f-string; interpolated values are not escaped.
         7 │ cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
           │             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
         why Interpolating values into SQL text allows SQL injection whenever any value is
             influenced by user input, and breaks on quotes in ordinary data.
         fix Use bound parameters and pass values separately, e.g. `cur.execute("SELECT * FROM
             users WHERE id = %s", (user_id,))`

  13:9    ✖ error   LX401  Placeholder comment '... rest of the implementation unchanged' stands
                           in for code that is not there.
        13 │ # ... rest of the implementation unchanged
           │ ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
         why This looks like an elided edit: an LLM summarised existing code with a comment
             instead of reproducing it, so saving the file deletes that code.
         fix Restore the omitted code from the previous version of the file, then make only
             the intended change.

✖ Found 2 errors in 1 file  · checked 1 file in 4 ms
```

Findings are grouped by file with the exact span underlined. Each has a `why`
and a `fix`.

## Example 3: everyday commands

```bash
lintex                          # lint the current directory
lintex check src/ app.py        # lint specific paths
lintex check --staged           # lint what is staged in git
lintex check --changed          # only files changed since the base branch, only changed lines
lintex check --changed=HEAD~3   # ...since a specific ref
lintex check --json             # machine-readable output
lintex check --format concise   # one `path:line:col: CODE message` per finding
lintex check --format github    # GitHub Actions annotations on the PR diff
lintex check -v                 # repeat the rationale for every finding
lintex check --select LX1,LX2   # only hallucination + banned-pattern rules
lintex check --fail-on warning  # non-zero exit on warnings too
lintex rules                    # list rules and whether they are enabled
lintex explain LX101            # documentation for one rule
```

Exit status is `0` for clean, `1` for violations and `2` for a usage or
configuration error.

## Example 4: adopt it on a codebase that already has findings

`--changed` compares the working tree with the merge base of the default
branch, lints only the Python files that differ, and reports only findings
that touch a changed line. Old code stays quiet and new code is held to the
standard.

```bash
lintex check --changed
lintex check --changed=main
```

## Example 5: automatic fixes

```bash
lintex check --fix
```

`--fix` applies only the rewrites that cannot be wrong:

| Before | After |
|---|---|
| `from collections import Mapping` | `from collections.abc import Mapping` |
| `d.iteritems()` | `d.items()` |
| `sys.maxint` | `sys.maxsize` |
| `np.float(x)` | `float(x)` |
| `self.assertEquals(a, b)` | `self.assertEqual(a, b)` |

Anything that needs a new import or a judgement call, such as
`datetime.utcnow()`, stays a text-only `fix` for you or the agent.

## The rules

![Four rule families: LX1xx hallucination guard, LX2xx banned patterns, LX3xx agent bloat, LX4xx agent artifacts](../../img/lintex-rules.svg)

| Code | Name | What it catches |
|---|---|---|
| LX001 | syntax-error | The file does not parse (often a truncated edit) |
| LX101 | hallucinated-api | Removed or renamed APIs: `collections.Mapping`, `distutils`, `numpy.float`, `openai.ChatCompletion`, `pydantic.BaseSettings` |
| LX102 | nonexistent-stdlib-name | Names that don't exist in a stdlib module (`os.path.joinpath`, `from typing import Json`), with "did you mean" |
| LX103 | unresolvable-import | Imports that aren't installed, stdlib or local (opt-in) |
| LX201 | sql-string-interpolation | SQL built with f-strings, `.format()`, `%` or `+` |
| LX202 | raw-sql | Any raw SQL, for ORM-only projects (opt-in) |
| LX203 | dangerous-call | `eval`/`exec`, `pickle.loads`, `yaml.load`, `os.system`, `shell=True`, `verify=False` |
| LX204 | insecure-file-operation | `tempfile.mktemp`, world-writable modes, `extractall()` without `filter=` |
| LX205 | banned-api | Your own banned modules and functions, with your own message |
| LX301–305 | agent bloat | Functions over 50 lines, complexity over 10, more than 7 parameters, nesting over 4, files over 600 lines |
| LX401 | placeholder-code | `# ... existing code ...` and other elided edits |
| LX402 | swallowed-exception | `except Exception: pass` |
| LX403 | bare-except | `except:` |

## Example 6: suppress one line on purpose

```python
value = eval(expr)  # lintex: ignore[LX203]
value = eval(expr)  # lintex: ignore            (every rule on this line)
# lintex: skip-file                             (anywhere in the file, on its own line)
```

Only real comments count. The same text inside a string or docstring
suppresses nothing.

## Example 7: configuration

```toml
[tool.lintex]
exclude = ["migrations", "scripts/legacy/*.py"]
ignore = ["LX305"]
enable = ["LX103", "raw-sql"]                     # turn on opt-in rules
fail-on = "error"                                 # or "warning"
severity = { LX301 = "error" }
per-file-ignores = { "tests/**" = ["LX203", "LX301"] }
package-versions = { pydantic = "1.10", openai = "<1" }

[tool.lintex.rules.function-too-long]
max-lines = 40
```

## Example 8: ban an API with your own message

This is the rule I use most. The agent gets told what to use instead.

```toml
[tool.lintex.rules.banned-api]
apis = { "requests" = "Use app.http.client (it adds retries, timeouts and tracing).", "print" = "Use `log = structlog.get_logger()`." }

[tool.lintex.rules.raw-sql]
hint = "Use the repository classes in app/db/repos.py instead of hand-written SQL."
```

The same settings work in `.lintex.yaml`:

```yaml
ignore: [LX305]
enable: [LX103]
rules:
  banned-api:
    apis:
      requests: Use app.http.client.
```

## Example 9: use it from Python

```python
from lintex import Linter, lint_source, load_config

violations = lint_source(code, path="generated.py")
for v in violations:
    print(v.code, v.line, v.message, v.fix)

linter = Linter(load_config("."))  # reuse for many files
result = linter.lint_paths(["src"])
result.to_dict()  # same shape as --json
```

`lint_source` is the piece to call when you want to check generated code
before it is ever written to disk.

## Where it fits

lintex sits next to ruff and mypy; it does not replace them. Ruff handles
style and general correctness, mypy handles types, and lintex handles the
agent-specific failures the other two were not designed for.
