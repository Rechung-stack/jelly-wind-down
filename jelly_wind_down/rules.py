"""Categorize transactions: owner answers first, then rules.

Answers (answers.csv) are facts confirmed by a person for one specific transaction,
with the reason in `note`. Rules cover everything that repeats. Anything neither
covers is left as "To confirm" and listed, never guessed.
"""
import csv
import re
from pathlib import Path

# Account numbers seen in transfer descriptions -> who owns them.
ACCOUNT_OWNERS = {
    "4573": "JWK", "8198": "JWK", "6104": "JWK",
    "9887": "JWL", "9895": "JWL", "9909": "JWL", "1173": "JWL",
    "4611": "COFFEE_JELLY", "4840": "COFFEE_JELLY",
    "8774": "COFFEE_JELLY_SBA_LINE",
    "5626": "JELLY_STUDIO",
    "3076": "RECHUNG",
}

GROUPS = {
    "Chinatown lease deposit refund": "Asset recovery",
    "Ward Village security deposit refund": "Asset recovery",
    "Ramp card payments (card spend shown separately)": "Card settlement",
    "Amazon store card payments": "Debt service",
    "Amex card payments": "Debt service",
    "Best Buy card payments": "Debt service",
    "Chase card payments": "Debt service",
    "Ready to Fund repayments": "Debt service",
    "Returned payment (reverses a failed debit)": "Debt service",
    "Specialty Capital (MCA) payments": "Debt service",
    "Specialty Capital settlement (wires)": "Debt service",
    "Bank and Ramp fees": "Expense",
    "Bookkeeping - Odoffin Capital": "Expense",
    "Contractor - Abax LLC": "Expense",
    "Contractor - HCM Island Contr": "Expense",
    "Contractor - Ji Eun Yang": "Expense",
    "Contractor - Mar Mizunaka": "Expense",
    "Janitorial - Maybelle C. Baldovi": "Expense",
    "Legal - David Fogel P.C.": "Expense",
    "Office space (check 1021)": "Expense",
    "Payroll (Talent HR)": "Expense",
    "Phone and internet - AT&T": "Expense",
    "Professional coaching - MoreFit": "Expense",
    "Rent - Ward Village": "Expense",
    "Supplies and purchases": "Expense",
    "Utilities - HECO (paid via Western Union)": "Expense",
    "Ready to Fund advance received": "Financing",
    "Specialty Capital advance received": "Financing",
    "Health insurance reimbursed by Rechung": "Insider",
    "Owner/manager pay to Rechung": "Insider",
    "Intercompany transfer (JWK/JWL)": "Intercompany",
    "Internal transfer": "Internal",
    "Card rewards": "Other income",
    "Interest income": "Other income",
    "Employee Retention Credit refund (Q1 2021)": "Other income",
    "Coffee Jelly (related company)": "Related company",
    "Jelly Studio (related company)": "Related company",
    "Loan from Coffee Jelly (its SBA Express line)": "Related company",
    "Paid for Jelly Studio: IPA Gala (Taylor Kondo)": "Related company",
    "Card refunds received": "Revenue",
    "Member payments (Mutual of Omaha)": "Revenue",
    "Member payments (SWCA)": "Revenue",
    "Member payments (Stripe)": "Revenue",
    "OurSpace payments to Jelly Works": "Revenue",
    "Stripe refunds / adjustments": "Revenue",
    "Uncategorized income (branch deposit, source being confirmed with CPB)": "Revenue",
    "Hawaii GET paid": "Tax",
    "To confirm": "To confirm",
}

# (pattern on description, category). First match wins. Order matters.
PATTERNS = [
    (r"^RETURNED ITEM", "Returned payment (reverses a failed debit)"),
    (r"CHASE CREDIT CRD", "Chase card payments"),
    (r"AMAZON CORP|AMZ_STORECRD_PMT", "Amazon store card payments"),
    (r"BEST BUY", "Best Buy card payments"),
    (r"AMEX EPAYMENT", "Amex card payments"),
    (r"NSF/OD|ATM TRANSACTION FEE|RAMP FEES|WIRE TRANSFER FEE", "Bank and Ramp fees"),
    (r"MNY RTN", "Card refunds received"),
    (r"SAFEWAY|OFFICEMAX", "Supplies and purchases"),
    (r"WESTERN UN", "Utilities - HECO (paid via Western Union)"),
    (r"Mutual Of Omaha", "Member payments (Mutual of Omaha)"),
    (r"SWCA VENDOR PAY", "Member payments (SWCA)"),
    (r"Ourspace", "OurSpace payments to Jelly Works"),
    (r"HAWAII DEPT TAX", "Hawaii GET paid"),
    (r"SPECIALTY CAP", "Specialty Capital (MCA) payments"),
    (r"TALENT HR|^DEBIT MEMO$", "Payroll (Talent HR)"),
    (r"Victoria Ward", "Rent - Ward Village"),
    (r"Check deposit: Check Deposit", "Ward Village security deposit refund"),
    (r"READY TO FUND LLC -> Checking", "Ready to Fund advance received"),
    (r"Ready to Fund", "Ready to Fund repayments"),
    (r"^Deposit: STRIPE", "Member payments (Stripe)"),
    (r"-> STRIPE$", "Stripe refunds / adjustments"),
    (r"^Monthly (earnings|interest) payment", "Interest income"),
    (r"^Rewards Redemption", "Card rewards"),
    (r"Bill Pay: Abax LLC", "Contractor - Abax LLC"),
    (r"Bill Pay: David Fogel", "Legal - David Fogel P.C."),
    (r"Bill Pay: Ji Eun Yang", "Contractor - Ji Eun Yang"),
    (r"Bill Pay: Maybelle C. Baldovi", "Janitorial - Maybelle C. Baldovi"),
    (r"Bill Pay: Odoffin Capital", "Bookkeeping - Odoffin Capital"),
    (r"Bill Pay: Rechung Fujihira", "Owner/manager pay to Rechung"),
    (r"HCM\*Island Contr", "Contractor - HCM Island Contr"),
    (r"mar mizunaka", "Contractor - Mar Mizunaka"),
    (r"-> Ramp Card$", "Ramp card payments (card spend shown separately)"),
    (r"^Transfer: Jelly Works Kakaako LLC -> Jelly Works Kakaako LLC", "Internal transfer"),
    (r"RAMP ACH WITHDR|RAMP DEPOSIT", "Internal transfer"),          # CPB <-> Ramp, same company
    (r"^Deposit: RAMP -> Checking", "Intercompany transfer (JWK/JWL)"),
    (r"FIRST INTERNET BANK OF INDIANA", "Intercompany transfer (JWK/JWL)"),  # Ramp JWK <-> Ramp JWL
]

TRANSFER = re.compile(r"(?:\*{8}|···· )(\d{4})")


def _transfer_category(company, desc):
    m = TRANSFER.search(desc)
    if not m:
        return None
    owner = ACCOUNT_OWNERS.get(m.group(1))
    if owner is None:
        return None
    if owner == company:
        return "Internal transfer"
    if owner in ("JWK", "JWL"):
        return "Intercompany transfer (JWK/JWL)"
    if owner == "COFFEE_JELLY":
        return "Coffee Jelly (related company)"
    if owner == "COFFEE_JELLY_SBA_LINE":
        return "Loan from Coffee Jelly (its SBA Express line)"
    if owner == "JELLY_STUDIO":
        return "Jelly Studio (related company)"
    if owner == "RECHUNG":
        return "Owner/manager pay to Rechung"
    return None


def rule_category(txn):
    for pat, cat in PATTERNS:
        if re.search(pat, txn.description):
            return cat
    return _transfer_category(txn.company, txn.description)


ANSWER_FIELDS = ["date", "account", "description", "amount", "seq", "category", "note"]


def load_answers(path):
    out = {}
    if not Path(path).exists():
        return out
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            key = (r["date"], r["account"], r["description"], r["amount"], int(r["seq"] or 0))
            out[key] = (r["category"], r["note"])
    return out


def categorize(txns, answers):
    for t in txns:
        ans = answers.get(t.key)
        rule = rule_category(t)
        if ans:
            t.category, t.note = ans
            t.category = t.category or rule or "To confirm"
            t.source = "answer"
        elif rule:
            t.category, t.source = rule, "rule"
        else:
            t.category, t.source = "To confirm", "unmatched"
        if t.category not in GROUPS:
            raise ValueError(f"Unknown category {t.category!r} for {t.key}")
        t.group = GROUPS[t.category]
    return txns
