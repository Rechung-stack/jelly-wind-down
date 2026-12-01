"""Read the raw bank and Ramp exports into one list of normalized transactions.

The exports are never edited. Everything downstream starts here.
"""
import csv
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

START = date(2026, 1, 1)

# file-name prefix -> (account name, company)
BANK_ACCOUNTS = {
    "CPB x4573": ("CPB Kakaako x4573", "JWK"),
    "CPB x9887": ("CPB Payroll x9887", "JWL"),
    "CPB x9895": ("CPB Sandbox x9895", "JWL"),
    "CPB x9909": ("CPB Admin x9909", "JWL"),
    "Ramp JWK Checking x8198": ("Ramp JWK Checking x8198", "JWK"),
    "Ramp JWK Jelly Events x6104": ("Ramp Jelly Events x6104", "JWK"),
    "Ramp JWL Checking x1173": ("Ramp JWL Checking x1173", "JWL"),
}
CARD_FILES = {
    "Ramp JWK card transactions": "JWK",
    "Ramp JWL card transactions": "JWL",
}


@dataclass
class Txn:
    date: date
    company: str
    account: str
    description: str
    amount: Decimal
    seq: int = 0              # order within (account, date, description, amount) duplicates
    category: str = ""
    group: str = ""
    note: str = ""
    source: str = ""          # "rule", "answer" or "unmatched"

    @property
    def key(self):
        return (self.date.isoformat(), self.account, self.description, f"{self.amount:.2f}", self.seq)


@dataclass
class Card:
    date: date
    company: str
    merchant: str
    category: str
    amount: Decimal
    cardholder: str


def money(s):
    s = (s or "").strip().replace("$", "").replace(",", "")
    if s.startswith("(") and s.endswith(")"):
        s = "-" + s[1:-1]
    return Decimal(s or "0")


def _squash(s):
    return re.sub(r"\s+", " ", (s or "").strip())


def _find(folder, prefix):
    hits = sorted(Path(folder).glob(prefix + "*.csv"))
    if not hits:
        raise FileNotFoundError(f"No export starting with '{prefix}' in {folder}")
    return hits[-1]


def read_bank(folder, end):
    txns = []
    for prefix, (account, company) in BANK_ACCOUNTS.items():
        path = _find(folder, prefix)
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            if prefix.startswith("CPB"):
                d = datetime.strptime(r["Date"], "%m/%d/%Y").date()
                desc = _squash(r["Description"])
                amt = money(r["Amount"])
            else:
                if r["Status"].strip().upper() != "COMPLETED":
                    continue
                d = datetime.strptime(r["Date"], "%Y-%m-%d").date()
                desc = f'{_squash(r["Type"])}: {_squash(r["From"])} -> {_squash(r["To"])}'
                amt = money(r["Amount"])
            if amt == 0 or not (START <= d <= end):
                continue
            txns.append(Txn(d, company, account, desc, amt))
    return _number_duplicates(sorted(txns, key=lambda t: (t.date, t.account, t.description, t.amount)))


def _number_duplicates(txns):
    seen = {}
    for t in txns:
        k = (t.date, t.account, t.description, t.amount)
        t.seq = seen.get(k, 0)
        seen[k] = t.seq + 1
    return txns


def read_cards(folder, end):
    cards = []
    for prefix, company in CARD_FILES.items():
        path = _find(folder, prefix)
        with open(path, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                d = datetime.strptime(r["Transaction Date"], "%m/%d/%y").date()
                if not (START <= d <= end):
                    continue
                cards.append(Card(d, company, _squash(r["Merchant Name"]), _squash(r["Ramp Category"]),
                                  money(r["Amount"]), _squash(r["User"])))
    return sorted(cards, key=lambda c: (c.date, c.company, c.merchant, c.amount))


def read_closing_balances(folder):
    """CPB exports carry a running balance; return the balance after the last line of each day."""
    out = {}
    for prefix, (account, _) in BANK_ACCOUNTS.items():
        if not prefix.startswith("CPB"):
            continue
        path = _find(folder, prefix)
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        # Exports are newest first; the first row seen for a date is that day's closing balance.
        days = {}
        for r in rows:
            d = datetime.strptime(r["Date"], "%m/%d/%Y").date()
            days.setdefault(d, money(r["Balance"]))
        out[account] = days
    return out
