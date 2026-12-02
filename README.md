# jelly-wind-down

Rebuilds the Jelly Works LLC and Jelly Works Kakaʻako LLC 2026 books from the raw bank and Ramp exports, and writes the provisional accounts sent to Yuta Oka (Staple) during the wind-down.

Rebuilt Dec 1, 2026. The original scripts (`books2026 → statements2026 → bs2026 → yuta2026`) lived in a session workspace and were lost. This version reproduces the accounts sent on Nov 20, 2026 **to the cent** (see `tests/`).

## Run

```bash
pip install openpyxl pytest
python run.py --data "<bank exports folder>" --end 2026-11-20 --out out/
```

The raw exports stay in the vault (`Projects/BoxJelly/Staple Package_2026-10-28/2 2026 and wind-down/Bank exports …/`). They are **not** in this repo.

## Test

```bash
JWD_DATA="<Nov 20 bank exports folder>" pytest
```

Without `JWD_DATA` only the rule tests run.

## How it works

| Step | Module | Old script |
|---|---|---|
| Read the 7 bank/Ramp accounts and 2 card exports | `sources.py` | books2026 |
| Categorize: **answers first, then rules**, else "To confirm" | `rules.py`, `answers.csv` | books2026 |
| P&L Jan–Jun and wind-down cash Jul–Nov | `statements.py` | statements2026 |
| Balance sheets 31 Dec / 30 Jun / 31 Oct; cash agreed to the CPB running balance | `balance_sheet.py` | bs2026 |
| Write the workbook for Yuta and the full books | `report.py` | yuta2026 |

- **Rules** (`rules.py`) categorize what repeats: payees, card payments, and transfers by the owner of the account number on the other side. On the Nov 20 data they settle 592 of 642 transactions (92%).
- **Answers** (`answers.csv`) are facts a person confirmed about one transaction, with the reason in `note` — mostly checks and branch deposits. 50 transactions.
- Anything neither covers is **"To confirm"** and listed, never guessed.
- **Fixed figures** that don't come from 2026 bank records (opening balances, the 2025 rent arrears, the Chinatown deposit) live in `config.py`, each with its source. Change them there, never in a report.

## For the next update (Dec 4)

1. Download fresh exports into a new dated folder in the vault.
2. `python run.py --data <new folder> --end <date>`.
3. Anything in the "To confirm" tab gets an answer in `answers.csv` (with a note), or a new rule.
4. Re-run until "To confirm" is empty. Commit `answers.csv` with the run.

## Changes since the Nov 20 accounts

- **1 Dec 2026:** the $5,105.37 Mar 12 branch deposit was a Talent HR Solutions check (#9559, 25 Feb 2026) — the **Q1 2021 Employee Retention Credit** ($5,205.37 per Talent HR's ERC calculation, ~$100 less). Moved from uncategorized income to other income. Jan–Jun net result unchanged ($30,641.95 loss). Tests carry this as an explicit change from the Nov 20 figures. 2021 tax treatment → CPA.

## Known issues in the Nov 20 numbers (left as sent; for the CPA)

- **Ready to Fund fees, $428.00** (Jan 2026 payoff) reduce cash but are neither expensed nor applied to the loan (`config.READY_TO_FUND_FEES_2026`). The Jan–Jun loss is likely $428 too small.
- **Chase $941 returned payment** (Jan 2026): the card balance counts both the failed payment and its retry, so the cards line may be $941 too low.
