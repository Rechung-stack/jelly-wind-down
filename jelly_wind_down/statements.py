"""statements2026: P&L Jan-Jun and wind-down cash Jul-Nov."""
from decimal import Decimal as D

from . import config as C


def _both(fn):
    jwl, jwk = fn("JWL"), fn("JWK")
    return [jwl, jwk, jwl + jwk]


def pnl(L):
    s, e = C.JAN_JUN
    cat = lambda name: (lambda co: L.sum(s, e, category=name, company=co))
    rows = [("Revenue", None)]
    rev = [
        ("Member payments (Stripe, net of refunds)",
         _both(lambda co: L.sum(s, e, category=("Member payments (Stripe)", "Stripe refunds / adjustments"), company=co))),
        ("Member payments (SWCA)", _both(cat("Member payments (SWCA)"))),
        ("Member payments (Mutual of Omaha)", _both(cat("Member payments (Mutual of Omaha)"))),
        ("Card refunds received", _both(cat("Card refunds received"))),
        ("Uncategorized income (12 Mar branch deposit; source being confirmed)",
         _both(cat("Uncategorized income (branch deposit, source being confirmed with CPB)"))),
    ]
    rev = [r for r in rev if any(r[1]) or not r[0].startswith("Uncategorized")]
    rows += rev
    rows.append(("Total revenue", [sum(r[1][i] for r in rev) for i in range(3)]))
    rows.append(("Operating expenses", None))

    def rent(co):
        paid = L.sum(s, e, category="Rent - Ward Village", company=co)
        return paid + C.RENT_ARREARS_2025 if paid else paid
    opex = [
        ("Rent - Ward Village (2026 rent; arrears at 31 Dec 2025 excluded)", _both(rent)),
        ("Payroll", _both(lambda co: L.sum(s, e, category=("Payroll (Talent HR)", "Payroll refund (Talent HR)"), company=co))),
        ("Owner/manager pay (Rechung)", _both(cat("Owner/manager pay to Rechung"))),
        ("Contractors and janitorial", _both(lambda co: L.sum(s, e, company=co, category=(
            "Contractor - Abax LLC", "Contractor - HCM Island Contr", "Contractor - Mar Mizunaka",
            "Contractor - Ji Eun Yang", "Janitorial - Maybelle C. Baldovi")))),
        ("Bookkeeping and professional services", _both(lambda co: L.sum(s, e, company=co, category=(
            "Bookkeeping - Odoffin Capital", "Professional coaching - MoreFit")))),
        ("Utilities - HECO", _both(cat("Utilities - HECO (paid via Western Union)"))),
        ("Supplies and purchases", _both(cat("Supplies and purchases"))),
        ("Bank and Ramp fees", _both(cat("Bank and Ramp fees"))),
        ("Card spend (Ramp cards: software, services, other)", _both(lambda co: -L.card_spend(s, e, company=co))),
    ]
    rows += opex
    tot_opex = [sum(r[1][i] for r in opex) for i in range(3)]
    rows.append(("Total operating expenses", tot_opex))
    rows.append(("Operating result", None))
    other = _both(lambda co: L.sum(s, e, group="Other income", company=co))
    refund = _both(lambda co: L.sum(s, e, category="Chinatown lease deposit refund", company=co))
    chinatown = [(r - C.CHINATOWN_PAID) if r else D(0) for r in refund[:2]]
    chinatown.append(sum(chinatown))
    rows.append(("Other income (interest, card rewards)", other))
    rows.append(("Chinatown lease: deposit and first rent forfeited", chinatown))
    tot_rev = rows[len(rev) + 1][1]
    net = [tot_rev[i] + tot_opex[i] + other[i] + chinatown[i] for i in range(3)]
    rows.append(("Net result", net))
    return rows


def wind_down(L):
    s, e = C.WIND_DOWN_START, L.end
    c = lambda *names: L.sum(s, e, category=names)
    received = [
        ("Ward Village security deposit refund (31 Jul)", c("Ward Village security deposit refund")),
        ("OurSpace payments to Jelly Works", c("OurSpace payments to Jelly Works")),
        ("Member payments (Mutual of Omaha, Stripe)",
         c("Member payments (Mutual of Omaha)", "Member payments (Stripe)", "Stripe refunds / adjustments")),
        ("Received from Coffee Jelly", c("Coffee Jelly (related company)")),
        ("Health insurance reimbursed by Rechung", c("Health insurance reimbursed by Rechung")),
        ("Interest", c("Interest income", "Card rewards")),
    ]
    paid = [
        ("Specialty Capital settlement (2 wires, 31 Aug; includes 10,008.43 financing cost)",
         c("Specialty Capital settlement (wires)", "Specialty Capital (MCA) payments", "Returned payment (reverses a failed debit)")
         - L.sum(s, e, category="Returned payment (reverses a failed debit)", account="CPB Admin x9909")),
        ("Owner/manager pay to Rechung", c("Owner/manager pay to Rechung")),
        ("Payroll and Talent HR", c("Payroll (Talent HR)", "Payroll refund (Talent HR)")),
        ("Contractors", c("Contractor - Abax LLC", "Contractor - Ji Eun Yang", "Contractor - HCM Island Contr",
                          "Contractor - Mar Mizunaka", "Janitorial - Maybelle C. Baldovi")),
        ("Office space (check 1021)", c("Office space (check 1021)")),
        ("Card payments (Amex, Chase, Amazon)",
         c("Amex card payments", "Chase card payments", "Amazon store card payments", "Best Buy card payments")
         + L.sum(s, e, category="Returned payment (reverses a failed debit)", account="CPB Admin x9909")),
        ("Ready to Fund repayment", c("Ready to Fund repayments")),
        ("Hawaii GET", c("Hawaii GET paid")),
        ("Legal (David Fogel P.C.)", c("Legal - David Fogel P.C.")),
        ("Bank and Ramp fees, supplies", c("Bank and Ramp fees", "Supplies and purchases")),
        ("Paid on behalf of Jelly Studio (IPA Gala event; repayable by Jelly Studio)",
         c("Paid for Jelly Studio: IPA Gala (Taylor Kondo)", "Jelly Studio (related company)")),
        ("Phone and internet (AT&T)", c("Phone and internet - AT&T")),
        ("Ramp card charges (software and services)", -L.card_spend(s, e)),
    ]
    # Anything in the period not on a line above is reported, so nothing disappears silently.
    used = {"Ward Village security deposit refund", "OurSpace payments to Jelly Works", "Member payments (Mutual of Omaha)",
            "Member payments (Stripe)", "Stripe refunds / adjustments", "Coffee Jelly (related company)",
            "Health insurance reimbursed by Rechung", "Interest income", "Card rewards",
            "Specialty Capital settlement (wires)", "Specialty Capital (MCA) payments", "Returned payment (reverses a failed debit)",
            "Owner/manager pay to Rechung", "Payroll (Talent HR)", "Payroll refund (Talent HR)", "Contractor - Abax LLC", "Contractor - Ji Eun Yang",
            "Contractor - HCM Island Contr", "Contractor - Mar Mizunaka", "Janitorial - Maybelle C. Baldovi",
            "Office space (check 1021)", "Amex card payments", "Chase card payments", "Amazon store card payments",
            "Best Buy card payments", "Ready to Fund repayments", "Hawaii GET paid", "Legal - David Fogel P.C.",
            "Bank and Ramp fees", "Supplies and purchases", "Paid for Jelly Studio: IPA Gala (Taylor Kondo)",
            "Jelly Studio (related company)", "Phone and internet - AT&T",
            "Internal transfer", "Intercompany transfer (JWK/JWL)", "Ramp card payments (card spend shown separately)"}
    leftover = {}
    for t in L.txns:
        if s <= t.date <= e and t.category not in used:
            leftover[t.category] = leftover.get(t.category, D(0)) + t.amount
    for cat, amt in sorted(leftover.items()):
        (received if amt > 0 else paid).append((f"Other: {cat}", amt))
    received = [r for r in received if r[1]]
    paid = [p for p in paid if p[1]]
    card_payments = L.sum(s, e, category="Ramp card payments (card spend shown separately)")
    return received, paid, card_payments
