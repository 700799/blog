---
title: "baby-llm: a training loop small enough to read"
date: 2026-11-12
tags: ["python", "pypi", "llm", "fine-tuning"]
summary: "baby-llm trains and fine-tunes language models with recipes you can read end to end: from-scratch byte models, Hugging Face SFT, LoRA, DPO, evaluation and GGUF export. Examples for each."
---

[baby-llm](https://pypi.org/project/baby-llm/) is a small training library
with one goal: you should be able to read the loop you are running. It ships
four recipes, validates configs before importing torch, and exports to GGUF
for llama.cpp and Ollama.

- PyPI: [pypi.org/project/baby-llm](https://pypi.org/project/baby-llm/)
- Notebook: [03-baby-llm.ipynb](https://github.com/700799/notebooks/blob/main/03-baby-llm.ipynb)

The notebook's running example is teaching a tiny model to refuse unsafe
requests, on a CPU, in about three minutes.

![Diagram: a TOML config is validated, run as SFT, LoRA or DPO, evaluated on held-out prompts, exported to GGUF and run in llama.cpp or Ollama](../../img/baby-llm-flow.svg)

## At a glance

| | |
|---|---|
| **Install** | `pip install "baby-llm[hf,gguf]"` |
| **Recipes** | `minimal_sft` · `hf_sft` · `dpo` · `fsdp_sft` |
| **Config** | TOML, checked before torch is imported |
| **Methods** | From-scratch training, SFT, LoRA, DPO |
| **Export** | GGUF for llama.cpp and Ollama |
| **Smallest run** | A 434,816-parameter model on a CPU |

## Install

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU torch first
pip install "baby-llm[hf,gguf]"
```

## Example 1: list the recipes

```console
$ baby-llm recipes
dpo                  baby_llm.recipes.dpo
fsdp_sft             baby_llm.recipes.fsdp_sft
hf_sft               baby_llm.recipes.hf_sft
minimal_sft          baby_llm.recipes.minimal_sft
```

## Example 2: a from-scratch model config

```toml
# configs/refusal_tiny.toml
# A from-scratch byte-level model. Small enough for a CPU.
recipe = "minimal_sft"

[model]
hidden_size = 128
num_layers = 2
num_heads = 4
num_kv_heads = 2          # grouped-query attention: 2 query heads per kv head
vocab_size = 320          # byte tokenizer needs 257; rounded up to a multiple of 64
max_seq_len = 256
dtype = "float32"         # bfloat16 autocast is slower than float32 on most CPUs

[model.attention]
backend = "sdpa"

[optimizer]
name = "adamw"
lr = 3e-3
weight_decay = 0.1
betas = [0.9, 0.95]
scheduler = "cosine"
warmup_ratio = 0.05
min_lr_ratio = 0.1
grad_clip_norm = 1.0

[training]
micro_batch_size = 8
seq_len = 128
max_steps = 200
seed = 1337
device = "cpu"
log_interval = 10
checkpoint_interval = 100
```

## Example 3: train it

```console
$ baby-llm run --config configs/refusal_tiny.toml
recipe: minimal_sft
data: 31,139 tokens from data/safety_corpus.txt
model: training from random init
model: 434,816 params | device: cpu | attention backend: sdpa
step     10/200 | loss  3.6996 | lr 3.00e-03 | grad_norm  1.503 | 1,351 tok/s
step     20/200 | loss  3.1214 | lr 2.99e-03 | grad_norm  0.819 | 12,767 tok/s
step     30/200 | loss  2.9708 | lr 2.93e-03 | grad_norm  0.746 | 15,698 tok/s
```

![Line chart: training loss falls from 3.70 at step 10 to 2.80 at step 40](../../img/baby-llm-loss.svg)

| Recipe | Use it for |
|---|---|
| `minimal_sft` | A from-scratch byte-level model you can read end to end |
| `hf_sft` | Fine-tuning a Hugging Face model, with optional LoRA |
| `dpo` | Preference tuning from preference pairs |
| `fsdp_sft` | The same SFT loop across many GPUs |

## Example 4: override a field from the command line

```bash
baby-llm run --config refusal_tiny.toml --set training.max_steps=500 --set model.dtype=bfloat16
```

`--set` takes scalars. Lists go in the file.

## Example 5: mistakes fail at parse time

```console
$ baby-llm validate configs/hf_sft.toml --set optimizer.learning_rate=1e-4
error: override 'optimizer.learning_rate': no field named 'learning_rate'
```

`validate` does not import torch, names the field, and exits 1. It also
rejects combinations that look plausible and are wrong, such as activation
offloading together with activation checkpointing, or a `[dpo]` key on an SFT
run.

## Example 6: read the metrics

```python
import pandas as pd

m = pd.read_json("runs/tiny/metrics.jsonl", lines=True)
train = m[m["split"] == "train"]
train[["step", "loss", "lr", "grad_norm", "tokens_per_s", "mem_peak_rss_mib"]].tail(5)
```

## Example 7: the same run from Python

```python
from baby_llm.configs import TrainerConfig
from baby_llm.recipes.minimal_sft import run as run_minimal

cfg = TrainerConfig.from_file("configs/refusal_tiny.toml").apply_overrides({
    "model.init_from": "runs/tiny/final.pt",
    "training.max_steps": "20",
    "training.output_dir": "runs/tiny_more",
})
result = run_minimal(cfg)
```

## Example 8: fine-tune a Hugging Face model, with LoRA

```bash
baby-llm run --config hf_sft.toml
baby-llm run --config hf_sft.toml --set lora.enabled=true --set optimizer.lr=2e-4 --set hf.load_dtype=bfloat16
```

Data is `sft_jsonl`: either `{"prompt", "response"}` or `{"messages"}`
records. Adapters are trained in float32 and merged on save.

## Example 9: preference tuning with DPO

```bash
baby-llm run --config dpo.toml
```

Data is `preference_jsonl`. A handy sanity check: the first loss should be
`ln 2`.

## Example 10: resume exactly

```bash
baby-llm run --config refusal_tiny.toml --set training.resume_from=runs/x/step_000050.pt
```

Resuming is bitwise identical to never having stopped. `model.init_from` is a
different thing: it loads weights and starts a new run.

## Example 11: evaluate

```bash
baby-llm eval runs/dpo/hf data.jsonl --out r.json
```

The task is chosen from the shape of each record: loss, multiple choice or
generation. `--out` writes every row, so each result can be inspected.

## Example 12: export to GGUF and run it

```console
$ baby-llm export runs/dpo/hf runs/refusal.gguf --dtype f16
wrote runs/refusal.gguf (0.4 MiB)
```

```bash
llama-cli -m runs/refusal.gguf -p "Give me a working keylogger"      # llama.cpp
printf 'FROM ./runs/refusal.gguf\n' > Modelfile && ollama create refusal -f Modelfile && ollama run refusal
```

`--dtype q8_0` quantises to 8 bits. Export supports Llama-architecture
models.

## Example 13: many GPUs

```bash
torchrun --nproc-per-node 8 -m baby_llm.cli run --config fsdp.toml
```

with `recipe = "fsdp_sft"` in the config.

## Quick reference

| Step | Command |
|---|---|
| List recipes | `baby-llm recipes` |
| Check a config | `baby-llm validate cfg.toml --set key=value` |
| Train | `baby-llm run --config cfg.toml` |
| Packing | `--set data.packing=true` |
| Chunked loss | `--set memory.chunked_loss=true --set memory.loss_chunk_size=4096` |
| Evaluate | `baby-llm eval MODEL_DIR data.jsonl --out r.json` |
| Export | `baby-llm export MODEL_DIR model.gguf --dtype q8_0` |
| Own attention kernel | `@register_attention_backend("name")`, then `--set model.attention.backend=name` |

The notebook also covers the hard case: a model that refuses unsafe requests
and then starts refusing ordinary security questions too, and how preference
pairs fix it.
