from datetime import date
from decimal import Decimal

from jelly_wind_down.rules import categorize, rule_category
from jelly_wind_down.sources import Txn


def t(desc, company="JWL", amount="-100", account="CPB Admin x9909"):
    return Txn(date(2026, 3, 1), company, account, desc, Decimal(amount))


def test_transfers_follow_the_account_owner():
    assert rule_category(t("DDA ELECTRONIC DEBIT CPB TFR TO ********9887 030126")) == "Internal transfer"
    assert rule_category(t("DDA ELECTRONIC DEBIT CPB TFR TO ********4573 030126")) == "Intercompany transfer (JWK/JWL)"
    assert rule_category(t("DDA ELECTRONIC DEBIT CPB TFR TO ********4840 030126")) == "Coffee Jelly (related company)"
    assert rule_category(t("DDA ELECTRONIC DEBIT CPB TFR TO ********5626 030126")) == "Jelly Studio (related company)"
    assert rule_category(t("DDA ELECTRONIC DEBIT CPB TFR TO ********3076 RECHUNG PAY 030126")) == "Owner/manager pay to Rechung"


def test_returned_item_beats_payee():
    assert rule_category(t("RETURNED ITEM CHASE CREDIT CRD EPAY RECHUNG FUJIHIRA", amount="941")) == \
        "Returned payment (reverses a failed debit)"


def test_unknown_is_never_guessed():
    [x] = categorize([t("CHECK WITHDRAWAL")], {})
    assert x.category == "To confirm" and x.source == "unmatched"


def test_answer_overrides_rule():
    x = t("CHECK WITHDRAWAL")
    [x] = categorize([x], {x.key: ("Owner/manager pay to Rechung", "confirmed by Rechung")})
    assert (x.category, x.source, x.note) == ("Owner/manager pay to Rechung", "answer", "confirmed by Rechung")
