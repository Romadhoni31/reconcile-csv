from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import reconcile_files
from .report import render_markdown


def cmd_diff(args: argparse.Namespace) -> int:
    keys = [x.strip() for x in args.keys.split(",") if x.strip()]
    cols = [x.strip() for x in args.cols.split(",") if x.strip()] if args.cols else None
    res = reconcile_files(
        left_path=Path(args.left),
        right_path=Path(args.right),
        keys=keys,
        cols=cols,
        tolerance=args.tol,
    )
    md = render_markdown(res)

    if args.report_json:
        rj = Path(args.report_json)
        rj.parent.mkdir(parents=True, exist_ok=True)
        rj.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.report_md:
        rm = Path(args.report_md)
        rm.parent.mkdir(parents=True, exist_ok=True)
        rm.write_text(md, encoding="utf-8")

    print(md)
    return int(res["exit_code"])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="reconcile-csv")
    sub = p.add_subparsers(dest="command", required=True)
    df = sub.add_parser("diff", help="Rekonsiliasi dua CSV/TSV berdasarkan kunci")
    df.add_argument("left")
    df.add_argument("right")
    df.add_argument("--keys", required=True, help="Daftar kolom kunci dipisah koma")
    df.add_argument("--cols", help="Kolom yang dicek (default: semua kolom non-kunci)")
    df.add_argument("--tol", type=float, default=0.0, help="Toleransi selisih numerik")
    df.add_argument("--report-json")
    df.add_argument("--report-md")
    df.set_defaults(func=cmd_diff)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
