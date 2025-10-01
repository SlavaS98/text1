# src/cli.py
from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

from src.rules import classify_row  # твоя обёртка, возвращает Pred(label, score)


# -------- команда: classify --------
def cmd_classify(args: argparse.Namespace) -> None:
    in_path = Path(args.input)
    out_path = Path(args.out)

    with in_path.open("r", encoding="utf-8-sig", newline="") as f_in, \
         out_path.open("w", encoding="utf-8", newline="") as f_out:

        r = csv.DictReader(f_in)
        fieldnames = list(r.fieldnames or [])
        # добавим столбцы, если их нет
        for extra in ("pred_label", "score"):
            if extra not in fieldnames:
                fieldnames.append(extra)

        w = csv.DictWriter(f_out, fieldnames=fieldnames)
        w.writeheader()

        for row in r:
            pred = classify_row(row.get("merchant") or "", row.get("note") or "")
            row["pred_label"] = pred.label
            row["score"] = f"{pred.score:.1f}"
            w.writerow(row)

    if args.debug:
        print(f"[classify] wrote -> {out_path}")


# -------- команда: report --------
def cmd_report(args: argparse.Namespace) -> None:
    in_path = Path(args.input)
    by = args.by  # "category" | "merchant"
    monthly = bool(args.monthly)

    totals = defaultdict(Decimal)  # ключ -> сумма
    totals_monthly = defaultdict(lambda: defaultdict(Decimal))  # ключ -> месяц -> сумма

    with in_path.open("r", encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        for row in r:
            key = (row.get("pred_label") or "").strip() if by == "category" else (row.get("merchant") or "").strip()
            if not key:
                key = "unknown"

            # сумма
            amt_raw = (row.get("amount") or "").replace(",", ".").strip()
            try:
                amt = Decimal(amt_raw)
            except InvalidOperation:
                continue  # пропустим кривую сумму

            totals[key] += amt

            if monthly:
                date = (row.get("date") or "").strip()
                month = date[:7] if len(date) >= 7 else "unknown"  # YYYY-MM
                totals_monthly[key][month] += amt

    # вывод
    print(f"=== Report by {by} ===")
    for k, s in sorted(totals.items(), key=lambda kv: kv[0].lower()):
        print(f"{k:20} {s:10}")

        if monthly:
            for m, sm in sorted(totals_monthly[k].items()):
                print(f"  {m:10} {sm:10}")
    print("=== end ===")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tx", description="Simple tx classifier")
    sub = p.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("classify", help="classify CSV and write out CSV")
    p1.add_argument("input", help="input CSV (e.g. data/sample.csv)")
    p1.add_argument("--out", required=True, help="output CSV path")
    p1.add_argument("--debug", action="store_true")
    p1.set_defaults(func=cmd_classify)

    p2 = sub.add_parser("report", help="aggregate sums from CSV")
    p2.add_argument("input", help="CSV with columns amount, merchant, pred_label (+ date for monthly)")
    p2.add_argument("--by", choices=["category", "merchant"], default="category")
    p2.add_argument("--monthly", action="store_true")
    p2.set_defaults(func=cmd_report)

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
