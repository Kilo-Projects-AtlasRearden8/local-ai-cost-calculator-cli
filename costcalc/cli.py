"""Command-line interface for the AI cost calculator."""

from __future__ import annotations

import argparse
import sys
from typing import Any, Sequence

from . import __version__
from . import math as cost_math
from . import storage


def _money(value: float) -> str:
    return f"${value:,.6f}"


def _tokens_per_second_help() -> str:
    return "Model throughput in tokens per second (measure with your local inference engine)"


def add_common_local_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--gpu", required=True, help="GPU model name, e.g. RTX 3060")
    parser.add_argument("--gpu-cost", type=float, required=True,
                        help="GPU purchase price in USD")
    parser.add_argument("--lifetime-years", type=float, default=4.0,
                        help="Amortization lifetime in years (default: 4)")
    parser.add_argument("--watts", type=float, required=True,
                        help="Average GPU power draw in watts")
    parser.add_argument("--electricity", type=float, required=True,
                        help="Electricity price in USD per kWh")
    parser.add_argument("--tps", type=float, required=True,
                        help=_tokens_per_second_help())


def cmd_local(args: argparse.Namespace) -> int:
    per_hour = cost_math.local_hourly_cost(args.gpu_cost, args.lifetime_years,
                                           args.watts, args.electricity)
    per_token = cost_math.local_cost_per_token(args.gpu_cost, args.lifetime_years,
                                               args.watts, args.electricity, args.tps)
    print(f"Local AI cost breakdown for {args.gpu}")
    print(f"  Hardware amortization: ${args.gpu_cost / cost_math.HOURS_PER_YEAR / args.lifetime_years:.6f}/hour")
    print(f"  Electricity:           ${(args.watts / 1000.0) * args.electricity:.6f}/hour")
    print(f"  Total per hour:        ${per_hour:.6f}")
    print(f"  Throughput:            {args.tps:,.1f} tokens/second")
    print(f"  Cost per token:        {_money(per_token)}")
    print(f"  Cost per 1M tokens:    ${per_token * cost_math.TOKENS_PER_MILLION:,.4f}")
    return 0


def cmd_cloud(args: argparse.Namespace) -> int:
    per_token = cost_math.cloud_cost_per_token(args.price_per_1m)
    print(f"Cloud API cost at {_money(args.price_per_1m)} per 1M tokens")
    print(f"  Cost per token:   {_money(per_token)}")
    print(f"  Cost per 1M tokens: ${args.price_per_1m:,.4f}")
    if args.tokens is not None:
        total = cost_math.cloud_cost_for_tokens(args.price_per_1m, args.tokens)
        print(f"  Cost for {args.tokens:,} tokens: ${total:,.4f}")
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    result = cost_math.compare(args.gpu_cost, args.lifetime_years, args.watts,
                               args.electricity, args.tps, args.price_per_1m,
                               args.tokens)
    print(f"Local vs cloud cost comparison ({args.tokens:,} tokens)")
    print(f"  GPU:                    {args.gpu}")
    print(f"  Local cost per token:   {_money(result['local_cost_per_token'])}")
    print(f"  Cloud cost per token:   {_money(result['cloud_cost_per_token'])}")
    print(f"  Local cost per hour:    ${result['local_hourly_cost_usd']:.6f}")
    print(f"  Local total:            ${result['local_cost_usd']:,.4f}")
    print(f"  Cloud total:            ${result['cloud_cost_usd']:,.4f}")
    print(f"  Savings with {result['cheaper']}: ${abs(result['savings_usd']):,.4f}")
    verdict = ("RUN LOCALLY" if result["cheaper"] == "local" else "USE CLOUD API")
    print(f"  Verdict:                {verdict}")

    if not args.no_save:
        inputs = {
            "gpu": args.gpu,
            "gpu_cost_usd": args.gpu_cost,
            "lifetime_years": args.lifetime_years,
            "watts": args.watts,
            "electricity_usd_per_kwh": args.electricity,
            "tokens_per_second": args.tps,
            "price_usd_per_1m_tokens": args.price_per_1m,
            "token_count": args.tokens,
        }
        path = storage.save_run(result, inputs)
        print(f"  Saved run to:           {path}")
    return 0


def cmd_history(args: argparse.Namespace) -> int:
    runs = storage.load_runs()
    if not runs:
        print("No saved runs yet. Run 'costcalc compare' to save one.")
        return 0
    print(f"Saved runs ({len(runs)} total, most recent last):")
    for idx, run in enumerate(runs[-args.limit:], start=1):
        result = run["result"]
        inputs = run["inputs"]
        print(f"  {idx}. {run['timestamp']} | {inputs['gpu']} | "
              f"{result['token_count']:,} tokens | "
              f"local ${result['local_cost_usd']:.4f} vs cloud "
              f"${result['cloud_cost_usd']:.4f} | "
              f"{result['cheaper']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="costcalc",
        description="Compare local AI hardware cost vs cloud API cost per token.",
    )
    parser.add_argument("--version", action="version",
                        version=f"costcalc {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_local = sub.add_parser("local", help="Show local hardware cost per token")
    add_common_local_args(p_local)
    p_local.set_defaults(func=cmd_local)

    p_cloud = sub.add_parser("cloud", help="Show cloud API cost per token")
    p_cloud.add_argument("--price-per-1m", type=float, required=True,
                         help="Cloud price in USD per 1M tokens")
    p_cloud.add_argument("--tokens", type=int, default=None,
                         help="Optional token count for a total")
    p_cloud.set_defaults(func=cmd_cloud)

    p_compare = sub.add_parser("compare", help="Compare local vs cloud and save result")
    add_common_local_args(p_compare)
    p_compare.add_argument("--price-per-1m", type=float, required=True,
                           help="Cloud price in USD per 1M tokens")
    p_compare.add_argument("--tokens", type=int, required=True,
                           help="Token count to compare")
    p_compare.add_argument("--no-save", action="store_true",
                           help="Do not save the run to local JSON storage")
    p_compare.set_defaults(func=cmd_compare)

    p_history = sub.add_parser("history", help="Show saved comparison runs")
    p_history.add_argument("--limit", type=int, default=10,
                           help="Maximum number of runs to show (default: 10)")
    p_history.set_defaults(func=cmd_history)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
