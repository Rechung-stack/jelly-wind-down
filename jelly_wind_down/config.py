"""Fixed figures that do not come from the 2026 bank records.

Each one names where it comes from. Change a figure here, never in a report.
"""
from datetime import date
from decimal import Decimal as D

# Periods
JAN_JUN = (date(2026, 1, 1), date(2026, 6, 30))
WIND_DOWN_START = date(2026, 7, 1)
BALANCE_DATES = [date(2025, 12, 31), date(2026, 6, 30), date(2026, 10, 31)]

# Opening cash at 31 Dec 2025, per account (Jeremy's restated statements; agrees to bank).
OPENING_CASH = {
    "CPB Kakaako x4573": D("21.66"),
    "Ramp JWK Checking x8198": D("1730.80"),
    "Ramp Jelly Events x6104": D("0"),
    "CPB Admin x9909": D("1408.35"),
    "CPB Payroll x9887": D("0"),
    "CPB Sandbox x9895": D("0"),
    "Ramp JWL Checking x1173": D("29.00"),
}
CASH_ACCOUNT_ORDER = list(OPENING_CASH)
ACCOUNT_COMPANY = {
    "CPB Kakaako x4573": "JWK", "Ramp JWK Checking x8198": "JWK", "Ramp Jelly Events x6104": "JWK",
    "CPB Admin x9909": "JWL", "CPB Payroll x9887": "JWL", "CPB Sandbox x9895": "JWL",
    "Ramp JWL Checking x1173": "JWL",
}

# Landlord arrears at 31 Dec 2025, already expensed in 2025 (Jeremy's restated BS).
# 2026 Ward payments first clear this payable; only the rest is 2026 rent.
RENT_ARREARS_2025 = D("33987.87")
# Chinatown lease deposit and first rent, paid March 2025.
CHINATOWN_PAID = D("55897.04")
# Ready to Fund: Jan 2026 payoff of loan 3291 included weekly deferral fees.
# These reduce cash but not the loan balance. (Not expensed in the Nov 20 P&L — see README.)
READY_TO_FUND_FEES_2026 = D("428.00")

# Balance sheet at 31 Dec 2025 (restated, plus Ready to Fund which was missing).
# key -> (label, opening, basis, note)
ASSETS = {
    "cash": ("Cash and bank accounts (7 accounts)", None, "Bank",
             "See Cash balances tab. The restated 2025 balance sheet shows 6,935.16 of cash at 31 Dec 2025; the 3,745.35 difference is being reconciled"),
    "ward_deposit": ("Ward Village security deposit", D("72251.28"), "Bank",
                     "Refunded by check, deposited 31 Jul 2026"),
    "chinatown": ("Chinatown lease deposit and first rent (1121 Bethel St)", CHINATOWN_PAID, "Bank",
                  "Lease terminated by agreement effective 17 Apr 2026; 39,030.04 refunded 5 May 2026; 16,867.00 retained by the landlord"),
    "due_from_cj": ("Due from Coffee Jelly Co LLC", D("147777.46"), "Books",
                    "Net {cj_net} received in 2026. No allowance made in these figures; recoverability under review"),
    "due_from_js": ("Due from Jelly Studio", D("10210.23"), "Books",
                    "Includes 3,012.00 paid in Aug 2026 for a Jelly Studio event"),
    "crypto": ("Crypto investment (book value at cost)", D("70000"), "Under review",
               "Carried at cost in the books. Most of the value was lost in 2022; the remaining holdings were sold in September 2024 for about 6,200, recorded as a distribution to the managing member. Write-down pending the CPA's advice"),
    "art": ("Art and other assets", D("1000"), "Under review", None),
}
LIABILITIES = {
    "noteholders": ("2019 noteholders (book balance, all notes)", D("781059.09"), "Books",
                    "No payments in 2026; per-holder reconciliation to follow"),
    "eidl": ("SBA EIDL loan (principal)", D("500000"), "Books",
             "Treasury's collection agent stated 669,729.53 at 9 Mar 2026, including interest and collection costs"),
    "partner_note": ("Loan from a partner (promissory note)", D("150000"), "Books", "No payments in 2026"),
    "cj_sba_line": ("Coffee Jelly's SBA Express line, drawn for Jelly Works payroll", D("0"), "Bank",
                    "Drawn Feb 2026; owed to Coffee Jelly"),
    "specialty": ("Specialty Capital (merchant cash advance)", D("0"), "Bank",
                  "33,301.00 advanced 10 Apr 2026; 11,309.43 repaid to 30 Jun; settled in full for 32,000.00 on 31 Aug 2026. Total financing cost 10,008.43"),
    "ready_to_fund": ("Ready to Fund LLC (payroll advances)", D("8480.69"), "Books",
                      "31 Dec: loan of Nov 2025 (principal 8,076.90 plus fees 403.79), paid off 16 Jan 2026. New 15,000 advance 17 Jun 2026; 2,693.76 repaid; in default since Aug 2026. Amount shown is advance less repayments; the lender's claim may include fees"),
    "cards": ("Chase, Amex, Best Buy and Amazon cards", D("66258.90"), "Books",
              "31 Dec balances less 2026 payments. 2026 charges on these cards are not yet on file, so the 2026 balances are before any new charges"),
    "ramp_cards": ("Ramp cards (both companies)", D("1716.29"), "Bank", None),
    "fhb_card": ("First Hawaiian Bank Firstline card", D("103.82"), "Under review", None),
    "trade_payables": ("Victoria Ward (landlord) and other trade payables", D("37667.87"), "Books",
                       "Landlord arrears of 33,987.87 at 31 Dec 2025 were paid under a Jan 2026 payment plan (the Ward deposit was later refunded in full). Remaining 3,680.00 is other trade payables"),
    "member_deposits": ("Member security deposits, credits and deferred revenue", D("82994.94"), "Under review",
                        "Book balances at 31 Dec 2025; whether these are still owed after the 30 Jun closure is being reviewed"),
    "moo_refund": ("Rent paid after closure, due back to a tenant (Mutual of Omaha)", D("0"), "Bank",
                   "Payments of 1,308.90 a month continued after the space closed on 30 Jun 2026"),
    "get": ("Hawaii general excise tax", D("17575.67"), "Books", "2026 returns being completed"),
    "due_to_js": ("Due to Jelly Studio", D("22976.03"), "Books", None),
    "due_to_partner": ("Due to a partner", D("2000"), "Books", None),
    "fhb_loan": ("First Hawaiian Bank term loan", D("9344.71"), "Books", "No payments in 2026"),
    "payroll_funding": ("Payroll Funding Company loan", D("7220.90"), "Books", "No payments in 2026"),
    "novo": ("Novo (merchant cash advance)", D("4324.11"), "Under review", "Account closed; final statement not on file"),
}
RESTATED_LIABILITIES_2025 = D("1683242.33")
