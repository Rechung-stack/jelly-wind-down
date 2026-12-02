"""The rebuilt pipeline must reproduce the accounts sent to Yuta on 20 Nov 2026, to the cent.

Needs the raw exports (kept in the vault, not in this repo):
    JWD_DATA="<vault>/Projects/BoxJelly/Staple Package_2026-10-28/2 2026 and wind-down/Bank exports 2026-11-20" pytest
"""
import json
import os
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path

import openpyxl
import pytest

from jelly_wind_down.ledger import Ledger
from jelly_wind_down.report import write_accounts

ROOT = Path(__file__).resolve().parents[1]
DATA = os.environ.get("JWD_DATA")
EXPECTED = json.loads((ROOT / "tests" / "expected_2026-11-20.json").read_text())

# Deliberate changes since the Nov 20 accounts, each with its reason. Everything else must still match Nov 20.
# 1 Dec 2026: CPB confirmed the 5,105.37 branch deposit was a Talent HR check; Talent HR's emails show it was
#             the Q1 2021 Employee Retention Credit -> other income, not "uncategorized income". Net result unchanged.
_pnl = EXPECTED["P&L Jan-Jun 2026"]
del _pnl["Uncategorized income (12 Mar branch deposit; source being confirmed)"]
_pnl["Total revenue"] = [0, 248287.16, 248287.16]
_pnl["Other income (interest, card rewards, 2021 ERC refund)"] = [5112.2, 103.79, 5215.99]
del _pnl["Other income (interest, card rewards)"]
_s = EXPECTED["Summary Jan-Jun"]
del _s["Revenue|Uncategorized income (branch deposit, source being confirmed with CPB)"]
_s["Other income|Employee Retention Credit refund (Q1 2021)"] = [5105.37, 0, 5105.37]
pytestmark = pytest.mark.skipif(not DATA, reason="set JWD_DATA to the Nov 20 bank exports folder")


@pytest.fixture(scope="module")
def ledger():
    return Ledger(DATA, date(2026, 11, 20), ROOT / "answers.csv")


@pytest.fixture(scope="module")
def accounts(ledger, tmp_path_factory):
    path = tmp_path_factory.mktemp("out") / "accounts.xlsx"
    write_accounts(ledger, path)
    wb = openpyxl.load_workbook(path)
    got = {}
    for s in wb.sheetnames:
        d = {}
        for r in wb[s].iter_rows(values_only=True):
            if r and isinstance(r[0], str):
                vals = r[2:] if s == "Cash balances" else r[1:]
                nums = [round(v, 2) for v in vals if isinstance(v, (int, float))]
                if nums:
                    d[r[0]] = nums
        got[s] = d
    return got


@pytest.mark.parametrize("sheet", ["P&L Jan-Jun 2026", "Balance sheets", "Wind-down cash Jul-Nov", "Cash balances"])
def test_sheet_matches_nov_20(accounts, sheet):
    exp, got = EXPECTED[sheet], accounts[sheet]
    assert set(got) == set(exp), f"row labels differ: missing {set(exp)-set(got)}, extra {set(got)-set(exp)}"
    bad = {k: (got[k], exp[k]) for k in exp if got[k] != exp[k]}
    assert not bad, bad


def test_headline_numbers(accounts):
    assert accounts["P&L Jan-Jun 2026"]["Net result"][2] == -30641.95
    assert accounts["Balance sheets"]["Net liabilities (deficit)"] == [-1331397.2, -1361526.15, -1413125.29]


@pytest.mark.parametrize("sheet,start,end", [("Summary Jan-Jun", date(2026, 1, 1), date(2026, 6, 30)),
                                              ("Summary Jul-Nov 20", date(2026, 7, 1), date(2026, 11, 20))])
def test_category_totals_match_nov_20(ledger, sheet, start, end):
    summ = ledger.summary(start, end)
    for key, (jwl, jwk, both) in EXPECTED[sheet].items():
        if key.startswith("Card spend|"):
            cat = key.split("|", 1)[1]
            got = [float(ledger.card_spend(start, end, company=c, category=cat)) for c in ("JWL", "JWK")]
        else:
            g, cat = key.split("|", 1)
            got = [float(summ[(g, cat)].get(c, Decimal(0))) for c in ("JWL", "JWK")]
        assert [round(x, 2) for x in got] == [jwl, jwk], key


def test_nothing_left_to_confirm(ledger):
    assert ledger.to_confirm() == []


def test_every_transaction_counted_once(ledger):
    assert len(ledger.txns) == 642
    assert len(ledger.cards) == 264
