"""CLI: python -m zorza_sim feed-report params/zorza-mk1.yaml [--out release/out]"""
from __future__ import annotations

import argparse
import sys

from .params import Params
from .report.xlsx import feed_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zorza_sim")
    sub = parser.add_subparsers(dest="cmd", required=True)
    fr = sub.add_parser("feed-report", help="raport ukladu zasilania (XLSX + MD)")
    fr.add_argument("params_path")
    fr.add_argument("--out", default="release/out")
    lj = sub.add_parser("landing-json", help="dane dla zakladki SIMULATION landinga")
    lj.add_argument("params_path")
    lj.add_argument("--repo", default=".")
    lj.add_argument("--out", default="public/data/sim")
    args = parser.parse_args(argv)

    if args.cmd == "feed-report":
        params = Params.load(args.params_path)
        xlsx, md = feed_report(params, args.out)
        print(f"zapisano: {xlsx}")
        print(f"zapisano: {md}")
        return 0
    if args.cmd == "landing-json":
        from .report.landing_json import write_dashboard

        params = Params.load(args.params_path)
        path = write_dashboard(params, args.repo, args.out)
        print(f"zapisano: {path}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
