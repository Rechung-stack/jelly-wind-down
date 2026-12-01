"""Rebuild the Jelly Works 2026 books and the accounts for Yuta.

    python run.py --data "<vault>/Projects/BoxJelly/Staple Package_2026-10-28/2 2026 and wind-down/Bank exports 2026-11-20" \
                  --end 2026-11-20 --out out/

Pipeline (same as the original scripts): books2026 -> statements2026 -> bs2026 -> yuta2026.
"""
import argparse
from datetime import date
from pathlib import Path

from jelly_wind_down.ledger import Ledger
from jelly_wind_down.report import write_accounts, write_books


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", required=True, help="folder with the raw CPB and Ramp CSV exports")
    p.add_argument("--end", required=True, help="last date covered, YYYY-MM-DD")
    p.add_argument("--answers", default=str(Path(__file__).with_name("answers.csv")))
    p.add_argument("--out", default="out")
    a = p.parse_args()
    end = date.fromisoformat(a.end)
    L = Ledger(a.data, end, a.answers)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    books = out / f"Jelly Works — 2026 Books_{end}.xlsx"
    accounts = out / f"Jelly Works — 2026 Accounts to {end:%-d %b} (provisional)_{end}.xlsx"
    write_books(L, books)
    write_accounts(L, accounts)
    n = len(L.txns); r = sum(t.source == "rule" for t in L.txns); q = len(L.to_confirm())
    print(f"{n} bank transactions, {len(L.cards)} card transactions")
    print(f"categorized by rule: {r} ({r/n:.0%}); by answer: {n-r-q}; to confirm: {q}")
    print(f"wrote {books}\nwrote {accounts}")


if __name__ == "__main__":
    main()
