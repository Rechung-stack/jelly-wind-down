"""bs2026: balance sheets at 31 Dec 2025, 30 Jun 2026 and 31 Oct 2026.

Starts from the restated 31 Dec 2025 balances (config) and applies only the 2026
movements found in the bank and card records.
"""
from datetime import date
from decimal import Decimal as D

from . import config as C

Y0 = date(2026, 1, 1)


def cash_balances(L, dates):
    """account -> [balance at each date]. CPB from the bank's running balance, Ramp from opening + activity."""
    out = {}
    for acct in C.CASH_ACCOUNT_ORDER:
        vals = []
        for d in dates:
            if d < Y0:
                vals.append(C.OPENING_CASH[acct]); continue
            computed = C.OPENING_CASH[acct] + L.sum(Y0, d, account=acct)
            bank = L.cpb_balances.get(acct)
            if bank:
                days = [x for x in bank if x <= d]
                if days:
                    stated = bank[max(days)]
                    if stated != computed:
                        raise ValueError(f"{acct} at {d}: bank says {stated}, ledger gives {computed}")
            vals.append(computed)
        out[acct] = vals
    return out


def balances(L, d):
    """key -> balance at date d (positive numbers; liabilities shown as positive)."""
    if d < Y0:
        b = {k: v[1] for k, v in {**C.ASSETS, **C.LIABILITIES}.items() if v[1] is not None}
        b["cash"] = sum(C.OPENING_CASH.values())
        return b
    s = lambda *cats, **kw: L.sum(Y0, d, category=cats, **kw)
    b = {}
    b["cash"] = sum(v[-1] for v in cash_balances(L, [d]).values())
    b["ward_deposit"] = C.ASSETS["ward_deposit"][1] - s("Ward Village security deposit refund")
    refund = s("Chinatown lease deposit refund")
    b["chinatown"] = D(0) if refund else C.CHINATOWN_PAID
    b["due_from_cj"] = C.ASSETS["due_from_cj"][1] - s("Coffee Jelly (related company)")
    b["due_from_js"] = C.ASSETS["due_from_js"][1] - s("Paid for Jelly Studio: IPA Gala (Taylor Kondo)")
    b["crypto"] = C.ASSETS["crypto"][1]
    b["art"] = C.ASSETS["art"][1]

    L_ = {k: v[1] for k, v in C.LIABILITIES.items()}
    for k in ("noteholders", "eidl", "partner_note", "fhb_card", "member_deposits", "due_to_partner",
              "fhb_loan", "payroll_funding", "novo"):
        b[k] = L_[k]
    b["cj_sba_line"] = s("Loan from Coffee Jelly (its SBA Express line)")
    # Specialty: advance less repayments; at settlement the remaining difference is financing cost -> nil.
    sp = s("Specialty Capital advance received") + s("Specialty Capital (MCA) payments") \
        + s("Returned payment (reverses a failed debit)", account="CPB Kakaako x4573")
    settled = s("Specialty Capital settlement (wires)")
    b["specialty"] = D(0) if settled else sp
    fees = C.READY_TO_FUND_FEES_2026 if d >= date(2026, 1, 16) else D(0)
    b["ready_to_fund"] = L_["ready_to_fund"] + s("Ready to Fund advance received") + s("Ready to Fund repayments") + fees
    b["cards"] = L_["cards"] + s("Amex card payments", "Chase card payments", "Amazon store card payments", "Best Buy card payments")
    b["ramp_cards"] = L_["ramp_cards"] + L.card_spend(Y0, d) + s("Ramp card payments (card spend shown separately)")
    rent_paid = -s("Rent - Ward Village")
    b["trade_payables"] = L_["trade_payables"] - min(rent_paid, C.RENT_ARREARS_2025)
    b["moo_refund"] = L.sum(C.WIND_DOWN_START, d, category="Member payments (Mutual of Omaha)") if d >= C.WIND_DOWN_START else D(0)
    b["get"] = L_["get"] + s("Hawaii GET paid")
    b["due_to_js"] = L_["due_to_js"] + s("Jelly Studio (related company)")
    return b


def balance_sheet(L, dates=None):
    dates = dates or C.BALANCE_DATES
    cols = [balances(L, d) for d in dates]
    cj_net = -(cols[-1]["due_from_cj"] - C.ASSETS["due_from_cj"][1])
    assets = []
    for k, (label, _, basis, note) in C.ASSETS.items():
        if note and "{cj_net}" in note:
            note = note.format(cj_net=f"{cj_net:,.0f}")
        assets.append((label, [c[k] for c in cols], basis, note))
    liabs = [(label, [c[k] for c in cols], basis, note) for k, (label, _, basis, note) in C.LIABILITIES.items()]
    ta = [sum(a[1][i] for a in assets) for i in range(len(dates))]
    tl = [sum(l[1][i] for l in liabs) for i in range(len(dates))]
    return dict(dates=dates, assets=assets, liabilities=liabs, total_assets=ta, total_liabilities=tl,
                net=[ta[i] - tl[i] for i in range(len(dates))])
