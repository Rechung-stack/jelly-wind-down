"""yuta2026: write the accounts workbook sent to Yuta, plus the full books workbook."""
from decimal import Decimal

from openpyxl import Workbook
from openpyxl.styles import Font

from . import balance_sheet as B, config as C, statements as S

BOLD = Font(bold=True)
NUM = "#,##0.00;(#,##0.00);-"


def _f(x):
    return float(x) if isinstance(x, Decimal) else x


def _row(ws, values, bold=False):
    ws.append([_f(v) for v in values])
    r = ws.max_row
    for c in ws[r]:
        if isinstance(c.value, float) or isinstance(c.value, int):
            c.number_format = NUM
        if bold:
            c.font = BOLD


PNL_NOTES = [
    "1. Revenue is cash received. Stripe receipts ({stripe}) net are member payments collected through Stripe into the Kakaako Ramp account.",
    "2. Basis: modified cash, consistent with the 2023 to 2025 statements. Expenses are cash paid, plus Ramp card charges by date. Rent owed to the landlord at 31 Dec 2025 (33,987.87) was already expensed in 2025; the 2026 payments that cleared it reduce that payable and are not counted again as 2026 rent. Payments on the Chase, Amex, Best Buy and Amazon cards and on loans are shown as debt repayments, not expenses.",
    "3. Payroll is the Talent HR payroll invoices (wages, payroll taxes and health benefits). Most payroll was paid from the Jelly Works LLC account and rent and member revenue ran through Jelly Works Kakaako, so the split between the two companies reflects where cash moved, not a full cost allocation.",
    "4. No depreciation: the Ward Village improvements reached nil book value in 2025.",
    "5. The Chinatown lease (1121 Bethel Street) was terminated effective 17 April 2026; the landlord kept 16,867.00 of the 55,897.04 paid in March 2025 and refunded 39,030.04 on 5 May 2026.",
    "6. A 5,105.37 deposit made at a CPB branch on 12 March was a Talent HR Solutions check (#9559, 25 Feb 2026) to Jelly Works LLC, confirmed by the bank on 1 Dec 2026. It is the Employee Retention Credit for Q1 2021 (5,205.37 per Talent HR's ERC calculation, less about 100.00), claimed through the payroll provider and paid in 2026. Shown as other income. (The 20 Nov version showed it as uncategorized income; the net result is unchanged.) Its tax treatment for 2021 is a question for the CPA. The 33,301.00 wire on 10 April was Specialty Capital's advance (financing, not income).",
    "7. Financing: Specialty Capital and Ready to Fund advances and repayments are on the balance sheet, not here. Specialty cost 10,008.43 more than it advanced; that cost is recognised when it settled (31 Aug, wind-down period).",
    "8. Owner/manager pay is Rechung Fujihira's pay; he was not on the Talent HR payroll in 2026.",
]


def write_accounts(L, path):
    wb = Workbook()
    ws = wb.active
    ws.title = "P&L Jan-Jun 2026"
    ws.append(["Jelly Works LLC and Jelly Works Kakaako LLC — profit and loss, 1 January to 30 June 2026"])
    ws.append(["Unaudited, management-prepared from bank and card records on a modified cash basis (see note 2). Transfers between the two companies are excluded. Provisional."])
    _row(ws, [None, "Jelly Works LLC", "Jelly Works Kakaako LLC", "Consolidated"], bold=True)
    rows = S.pnl(L)
    for label, vals in rows:
        _row(ws, [label] + (vals or []), bold=vals is None or label.startswith(("Total", "Net")))
    stripe = rows[1][1][2]
    _row(ws, ["Notes"], bold=True)
    for n in PNL_NOTES:
        ws.append([n.format(stripe=f"{stripe:,.2f}")])
    ws.column_dimensions["A"].width = 58
    for c in "BCD":
        ws.column_dimensions[c].width = 20

    ws = wb.create_sheet("Balance sheets")
    bs = B.balance_sheet(L)
    ws.append(["Jelly Works LLC and Jelly Works Kakaako LLC (consolidated) — balance sheets at 31 Dec 2025, 30 Jun 2026 and 31 Oct 2026"])
    ws.append(["Unaudited and provisional. Starts from the restated 31 Dec 2025 balance sheet and applies the 2026 movements in the bank records. 'Bank' = agrees to bank records; 'Books' = 2026 activity applied, third-party statement not yet received; 'Under review' = carried at the 31 Dec 2025 book balance until confirmed."])
    _row(ws, ["Item"] + [d.strftime("%-d %b %Y") for d in bs["dates"]] + ["Basis", "Note"], bold=True)
    _row(ws, ["Assets"], bold=True)
    for label, vals, basis, note in bs["assets"]:
        _row(ws, [label] + vals + [basis, note])
    _row(ws, ["Liabilities"], bold=True)
    for label, vals, basis, note in bs["liabilities"]:
        _row(ws, [label] + vals + [basis, note])
    _row(ws, ["Total assets"] + bs["total_assets"], bold=True)
    _row(ws, ["Total liabilities"] + bs["total_liabilities"], bold=True)
    _row(ws, ["Net liabilities (deficit)"] + bs["net"], bold=True)
    ws.append([f"Total liabilities at 31 Dec 2025 agree to the restated 2025 balance sheet ({C.RESTATED_LIABILITIES_2025:,.2f}) plus the Ready to Fund advance of 8,480.69, which was missing from it."])
    ws.column_dimensions["A"].width = 58
    ws.column_dimensions["F"].width = 110

    ws = wb.create_sheet("Wind-down cash Jul-Nov")
    received, paid, card_payments = S.wind_down(L)
    ws.append([f"Wind-down: cash received and paid, 1 July to {L.end.strftime('%-d %B %Y')} (both companies)"])
    ws.append(["Unaudited, from bank and card records. Transfers between the companies' own accounts excluded. Provisional."])
    _row(ws, ["Received"], bold=True)
    for r in received:
        _row(ws, list(r))
    tr = sum(r[1] for r in received)
    _row(ws, ["Total received", tr], bold=True)
    _row(ws, ["Paid"], bold=True)
    for p in paid:
        _row(ws, list(p))
    tp = sum(p[1] for p in paid)
    _row(ws, ["Total paid", tp], bold=True)
    _row(ws, ["Net change in cash", tr + tp], bold=True)
    ws.append([f"(Ramp card payments of {-card_payments:,.2f} settled the card charges above; the difference is the change in the Ramp card balance.)"])
    ws.column_dimensions["A"].width = 62
    ws.column_dimensions["B"].width = 16

    ws = wb.create_sheet("Cash balances")
    dates = C.BALANCE_DATES + [L.end]
    cb = B.cash_balances(L, dates)
    ws.append(["Bank and Ramp account balances, agreed to bank records"])
    _row(ws, ["Account", "Company"] + [d.strftime("%-d %b %Y") for d in dates], bold=True)
    for acct, vals in cb.items():
        _row(ws, [acct, C.ACCOUNT_COMPANY[acct]] + vals)
    wb.save(path)


def write_books(L, path):
    """Every transaction with its category and where the category came from (rule or answer)."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Bank transactions"
    _row(ws, ["Date", "Company", "Account", "Description", "Amount", "Category", "Group", "Source", "Note"], bold=True)
    for t in L.txns:
        _row(ws, [t.date, t.company, t.account, t.description, t.amount, t.category, t.group, t.source, t.note])
    ws = wb.create_sheet("Card transactions")
    _row(ws, ["Date", "Company", "Merchant", "Ramp category", "Amount", "Cardholder"], bold=True)
    for c in L.cards:
        _row(ws, [c.date, c.company, c.merchant, c.category, c.amount, c.cardholder])
    ws = wb.create_sheet("To confirm")
    _row(ws, ["Date", "Account", "Description", "Amount"], bold=True)
    for t in L.to_confirm():
        _row(ws, [t.date, t.account, t.description, t.amount])
    wb.save(path)
