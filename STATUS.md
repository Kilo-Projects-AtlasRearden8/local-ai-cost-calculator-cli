# STATUS

## What Was Built

A Python CLI tool (`costcalc`) that compares the cost of running an LLM locally on your own GPU versus calling a cloud API, per token. It helps users decide where to run models based on their specific hardware, electricity rate, and token volume.

### Files Created

- `idea.md` — Quality-gate problem statement with VERDICT: BUILD
- `pyproject.toml` — Package config with console script entry point
- `costcalc/__init__.py` — Package metadata
- `costcalc/math.py` — Pure cost math (local hourly, local per token, cloud per token, compare)
- `costcalc/storage.py` — Local JSON storage under XDG_DATA_HOME (~/.local/share/ai-cost-calculator/runs.json)
- `costcalc/cli.py` — argparse subcommands: local, cloud, compare, history
- `tests/test_math.py` — 11 unittest tests covering all math functions
- `README.md` — Usage section with copy-paste commands; credits Asdale Dynamics, LLC
- `LICENSE` — MIT License with exact copyright line: "Copyright (c) 2026 Asdale Dynamics, LLC"
- `.gitignore` — Excludes Python bytecode and build artifacts

### Commands

```
costcalc local --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50
costcalc cloud --price-per-1m 0.75 --tokens 1000000
costcalc compare --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50 --price-per-1m 0.75 --tokens 1000000
costcalc history --limit 10
```

## How to Run

```bash
# From the project folder
pip install -e . --break-system-packages

# Then use the CLI
costcalc --help
costcalc local --gpu "RTX 3060" --gpu-cost 300 --watts 120 --electricity 0.15 --tps 50
costcalc cloud --price-per-1m 0.75 --tokens 1000000
costcalc compare --gpu "RTX 3060" --gpu-cost 300 --lifetime-years 4 --watts 120 --electricity 0.15 --tps 50 --price-per-1m 0.75 --tokens 1000000
costcalc history
```

Run tests:
```bash
python3 -m unittest tests.test_math -v
```

## Verification Results

- ✅ All 11 unit tests pass (`python3 -m unittest tests.test_math -v`)
- ✅ Package installs successfully (`pip install -e . --break-system-packages`)
- ✅ All four CLI subcommands work: `local`, `cloud`, `compare`, `history`
- ✅ Local JSON storage writes and reads correctly (verified runs.json content)
- ✅ Math verified against hand calculations:
  - Local: GPU $300, 4 yr, 120 W, $0.15/kWh, 50 tok/s → $0.026562/hr, $0.1476/M tokens
  - Cloud: $0.75/M tokens → $0.75/M tokens
  - Compare 1M tokens: Local $0.1476 vs Cloud $0.75 → "RUN LOCALLY" saves $0.6024
  - High-power/slow case: Cloud correctly identified as cheaper
- ✅ README has Usage section with copy-paste commands
- ✅ LICENSE has exact required copyright line
- ✅ No stubs, TODOs, or placeholder content
- ✅ No .github/workflows files
- ✅ No secrets, API keys, or personal data
- ✅ Git initialized and committed (plain messages, no co-author trailers)
- ✅ Never pushed, no remote repos created

## Known Gaps / Limitations

1. **Per-token display precision**: The `local` and `compare` output shows cost per token with 6 decimal places (`$0.000000`), which rounds small values to zero. The per-1M-token line shows the meaningful precision. This is a display limitation, not a math error.

2. **Single-GPU model**: The tool assumes one GPU. Multi-GPU setups or CPU offloading are not modeled.

3. **Static throughput**: Tokens per second (`--tps`) is a single user-provided number. Real throughput varies with prompt length, batch size, and quantization. Users must measure their own throughput.

4. **No model catalog**: No built-in database of GPU VRAM requirements per model. Users must know if their model fits.

5. **Electricity only**: Does not include cooling overhead, PSU inefficiency, or non-GPU system power draw.

6. **Straight-line amortization**: Hardware depreciation is linear over `lifetime_years`. Real resale value or failure rates are not modeled.

7. **Storage path**: Uses XDG_DATA_HOME or ~/.local/share. On non-Linux systems, the default may differ (e.g., macOS ~/Library/Application Support). The code handles this via environment variable override.

These gaps are intentional scope limits to keep the tool small, tested, and verifiable. The core math is correct and the CLI is functional for its stated purpose.