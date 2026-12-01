"""books2026: raw exports -> categorized ledger."""
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from .rules import categorize, load_answers
from .sources import read_bank, read_cards, read_closing_balances

ZERO = Decimal("0")


class Ledger:
    def __init__(self, data_dir, end, answers_path):
        self.end = end
        self.txns = categorize(read_bank(data_dir, end), load_answers(answers_path))
        self.cards = read_cards(data_dir, end)
        self.cpb_balances = read_closing_balances(data_dir)

    def sum(self, start=None, end=None, category=None, group=None, company=None, account=None):
        s = ZERO
        for t in self.txns:
            if start and t.date < start: continue
            if end and t.date > end: continue
            if category and t.category not in ((category,) if isinstance(category, str) else category): continue
            if group and t.group != group: continue
            if company and t.company != company: continue
            if account and t.account != account: continue
            s += t.amount
        return s

    def card_spend(self, start=None, end=None, company=None, category=None):
        s = ZERO
        for c in self.cards:
            if start and c.date < start: continue
            if end and c.date > end: continue
            if company and c.company != company: continue
            if category and c.category != category: continue
            s += c.amount
        return s

    def summary(self, start, end):
        """(group, category) -> {company: total}"""
        out = defaultdict(lambda: defaultdict(Decimal))
        for t in self.txns:
            if start <= t.date <= end:
                out[(t.group, t.category)][t.company] += t.amount
        return out

    def card_summary(self, start, end):
        out = defaultdict(lambda: defaultdict(Decimal))
        for c in self.cards:
            if start <= c.date <= end:
                out[c.category][c.company] += c.amount
        return out

    def to_confirm(self):
        return [t for t in self.txns if t.category == "To confirm"]
