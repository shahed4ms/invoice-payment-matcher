# Invoice Payment Matcher

A billing team needs to spot outstanding balances, overpayments, and payments with an unknown invoice reference. This Python CLI reconciles two CSV exports and prints a report without modifying either input.

## Skills demonstrated

Python CLI design and CSV data validation. The program aggregates split payments using integer minor units and rejects duplicate payment IDs before printing a report.

## Run locally

Use Python 3.10 or newer. No packages or credentials are required.

```sh
python3 reconcile.py invoices.csv payments.csv
python3 -B -m unittest -v
```

The included CSVs are synthetic. For example, invoice `INV-101` is billed for 12500 minor units and has payments of 5000 and 7500.

```text
Invoice balances (minor units)
INV-101: paid, paid 12500, due 0
INV-102: partial, paid 2000, due 7000
INV-103: unpaid, paid 0, due 3000
INV-104: overpaid, paid 1200, due -200
Unmatched P-5: invoice INV-999, amount 800
```

## Limitations

Inputs use one currency, positive integer amounts of up to 15 digits, and exact invoice IDs with surrounding whitespace removed. A negative balance represents an overpayment. Refunds, fuzzy matching, and bank integration are outside the scope of this demo.

## Resume bullet

Built a Python CSV reconciliation CLI that aggregates split payments, flags unmatched references, and rejects duplicate payment IDs, verified with an end-to-end smoke test and a duplicate-ID regression test.
