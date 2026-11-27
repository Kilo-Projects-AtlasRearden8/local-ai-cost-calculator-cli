# AI Cost Calculator CLI

Compare the cost of running an LLM on local hardware versus calling a cloud API,
per token. It helps you decide where to run models based on your GPU, electricity
rate, and expected token volume. Built and published by Asdale Dynamics, LLC.

Local-first by design: no API keys, no accounts, no network calls, and results are
stored in a local JSON file on your machine.

## Usage

Install from this folder:

```bash
pip install .
```

Or install in editable mode for development:

```bash
pip install -e .
```

Show the hourly and per-token cost of running a model locally:

```bash
costcalc local --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50
```

Show the cost of a cloud API price:

```bash
costcalc cloud --price-per-1m 0.75 --tokens 1000000
```

Compare local against cloud for a specific token count (saved to local JSON storage):

```bash
costcalc compare --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50 --price-per-1m 0.75 --tokens 1000000
```

Compare without saving:

```bash
costcalc compare --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50 --price-per-1m 0.75 --tokens 1000000 --no-save
```

View saved comparison runs:

```bash
costcalc history --limit 10
```

Run the automated tests:

```bash
python -m unittest discover
```

## What the numbers mean

- **Local cost per token** = (GPU price amortized hourly + electricity per hour) ÷ tokens per second × 3600.
- **Cloud cost per token** = price per 1M tokens ÷ 1,000,000.
- The `compare` command totals both for your token count and prints which is cheaper
  and by how much.

## Example result

```
Local vs cloud cost comparison (1,000,000 tokens)
  GPU:                    RTX 3060
  Local cost per token:   $0.00000015
  Cloud cost per token:   $0.00000075
  Local cost per hour:    $0.026562
  Local total:            $0.1476
  Cloud total:            $1.0000
  Savings with local:     $0.8524
  Verdict:                RUN LOCALLY
  Saved run to:           /home/you/.local/share/ai-cost-calculator/runs.json
```

## Where data lives

Comparison runs are appended to a local JSON file under XDG data home, by default
`~/.local/share/ai-cost-calculator/runs.json`. Nothing is ever sent over the network.

## About

Created by Asdale Dynamics, LLC (Indiana, formed October 2026) — beginner-friendly AI
education, books, and practical local-first tools. Part of the same plain-English,
step-by-step approach found in *The Massive AI Manual* and at dylanasdale.github.io.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.
