---
title: "tunepac: fine-tune an open model from a settings file"
date: 2026-10-12
tags: ["python", "pypi", "fine-tuning", "llm"]
summary: "Tunepac turns a short YAML file into a LoRA, QLoRA or full fine-tune, and checks the config in a second on a laptop before you spend any GPU time. Examples from install to export."
---

[Tunepac](https://pypi.org/project/tunepac/) teaches an open-source model your
task from a short settings file instead of training code. It also validates
that file in about a second, with no GPU and no model download, so a typo does
not cost you a nine-hour run.

- PyPI: [pypi.org/project/tunepac](https://pypi.org/project/tunepac/)
- Code: [github.com/700799/tunepac](https://github.com/700799/tunepac)
- Notebook: [05-tunepac.ipynb](https://github.com/700799/notebooks/blob/main/05-tunepac.ipynb)

![Diagram: one YAML file goes through tunepac validate, tunepac train and tunepac export to become a standalone model](../../img/tunepac-flow.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install tunepac` · `pip install "tunepac[train]"` to train |
| **You write** | One YAML file |
| **Commands** | `validate` · `train` · `export` |
| **Methods** | LoRA, QLoRA, full fine-tune |
| **Dataset formats** | alpaca, sharegpt, openai, completion |
| **Output** | An adapter, or a merged standalone model |

## Install

```bash
pip install tunepac            # CLI + config validation, no CUDA, no torch
pip install "tunepac[train]"   # + torch, TRL, PEFT, Accelerate, bitsandbytes
```

The base install is tiny. Add `[train]` when you actually want to train.

## Example 1: a complete config

Save this as `my_model.yaml`:

```yaml
base_model:
  name: meta-llama/Meta-Llama-3-8B

dataset:
  path: yahma/alpaca-cleaned     # a Hub dataset, or your own .jsonl file
  format: alpaca
  chat_template: llama3

training:
  learning_rate: 2.0e-4
  epochs: 3
  batch_size: 2
  gradient_accumulation_steps: 8

peft:
  adapter: qlora                 # 4-bit base + trainable adapter
  r: 32

hardware:
  bf16: true
  gradient_checkpointing: true
```

## Example 2: check it before spending GPU time

```console
$ tunepac validate --config my_model.yaml
Config OK — schema validation passed.
                   Tunepac run summary
┌───────────────────┬──────────────────────────────────────┐
│ Base model        │ meta-llama/Meta-Llama-3-8B           │
│ Dataset           │ yahma/alpaca-cleaned (alpaca)        │
│ Chat template     │ llama3                               │
│ Adapter           │ qlora (r=32, alpha=32)               │
│ Precision         │ bfloat16                             │
│ Batch             │ 2 x 8 accumulation = 16 effective    │
│ Sequence length   │ 2048                                 │
│ Output dir        │ outputs                              │
└───────────────────┴──────────────────────────────────────┘
```

With local dataset files, `validate` also opens them and checks the first
records against the declared format.

## Example 3: a bad config reads like a lint report

```console
$ tunepac validate --config bad.yaml
Invalid configuration (3 error(s)):
  training.learning_rate: Input should be less than or equal to 1
  peft.lora_droput: Extra inputs are not permitted
  hardware: Value error, hardware.bf16 and hardware.fp16 are mutually exclusive
```

Every problem is listed with its `section.field` path, and the exit code is 1.
You never get a Python traceback for a bad config. Note the second line: a
misspelled key is an error, not something silently ignored.

## Example 4: train, then ship a standalone model

```bash
tunepac train  --config my_model.yaml   # writes an adapter
tunepac export --config my_model.yaml   # merges it into the base model
```

The merged model in `outputs/merged/` loads with a plain
`AutoModelForCausalLM.from_pretrained`. Nothing from Tunepac or PEFT is needed
at inference time.

## Example 5: try it in 30 seconds on a CPU

`configs/test_smollm2.yaml` fine-tunes a 135M-parameter model on five dummy
rows:

```bash
python scripts/run_test.py
# PASS: LoRA adapter saved to output_test_adapter (34 KiB) in 6.8s
```

## Example 6: four dataset formats

| Format | Shape | Required keys |
|---|---|---|
| `alpaca` | `{"instruction": …, "input": …, "output": …}` | `instruction`, `output` |
| `sharegpt` | `{"conversations": [{"from": …, "value": …}]}` | `conversations` |
| `openai` | `{"messages": [{"role": …, "content": …}]}` | `messages` |
| `completion` | `{"text": "raw text"}` | the `text_field` column |

One line of each conversational format:

```json
{"instruction": "Translate to German.", "input": "Good morning!", "output": "Guten Morgen!"}
{"conversations": [{"from": "human", "value": "Hi!"}, {"from": "gpt", "value": "Hello!"}]}
{"messages": [{"role": "user", "content": "Hi!"}, {"role": "assistant", "content": "Hello!"}]}
```

A `path` ending in `.jsonl`, `.json`, `.csv` or `.parquet` is a local file.
Anything else is treated as a Hub dataset id.

## Example 7: pick a chat template

| Value | Effect |
|---|---|
| `tokenizer_default` | Keep whatever template the tokenizer ships. Fails fast if it has none |
| `chatml` / `llama3` / `mistral` / `zephyr` | Overwrite with a known template, so the rendered text is the same across base models |

Match the template to the model family when you fine-tune an instruct model.

## Example 8: full fine-tune

Delete the `peft` section from the config. Expect about an order of magnitude
more memory. `export` refuses these runs, correctly, because there is no
adapter to merge.

## Example 9: multiple GPUs

```bash
accelerate config          # once, to describe your machine
accelerate launch -m tunepac.cli train --config my_model.yaml
```

`batch_size` is per device. Multiply by the number of devices for the global
batch.

## Exit codes

| Command | 0 | 1 |
|---|---|---|
| `tunepac validate` | valid | schema or dataset problems, each listed |
| `tunepac train` | success | config, dataset or template error, out of memory, or missing training extras |
| `tunepac export` | merged | no `peft` section, missing adapter, or missing training extras |

One note on QLoRA: even when the config says `adapter: qlora`, the base model
is loaded unquantized for the merge. Merging LoRA weights into 4-bit weights
loses precision.
