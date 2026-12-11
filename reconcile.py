"""Reconcile invoice balances against recorded payments in one currency."""

import argparse
import csv
import re


def read_rows(path, id_field, fields):
    with open(path, encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or not set(fields).issubset(headers):
            raise ValueError(f"{path}: expected unique columns including {', '.join(fields)}")
        seen = set()
        for row in reader:
            location = f"{path}:{reader.line_num}"
            if None in row or any(row[field] is None for field in headers):
                raise ValueError(f"{location}: incorrect number of columns")
            record_id = row[id_field].strip()
            invoice_id = row["invoice_id"].strip()
            amount = row["amount_minor"].strip()
            if not record_id or not invoice_id or not re.fullmatch(r"[0-9]{1,15}", amount):
                raise ValueError(f"{location}: required IDs and positive integer amount expected")
            if int(amount) == 0:
                raise ValueError(f"{location}: amount must be positive")
            if record_id in seen:
                raise ValueError(f"{location}: duplicate {id_field} {record_id!r}")
            seen.add(record_id)
            yield record_id, invoice_id, int(amount)


def reconcile(invoices_path, payments_path):
    invoices = {
        invoice_id: amount
        for _, invoice_id, amount in read_rows(
            invoices_path, "invoice_id", ("invoice_id", "amount_minor")
        )
    }
    totals = dict.fromkeys(invoices, 0)
    unmatched = []
    for payment_id, invoice_id, amount in read_rows(
        payments_path, "payment_id", ("payment_id", "invoice_id", "amount_minor")
    ):
        if invoice_id in totals:
            totals[invoice_id] += amount
        else:
            unmatched.append((payment_id, invoice_id, amount))

    lines = ["Invoice balances (minor units)"]
    for invoice_id, expected in sorted(invoices.items()):
        paid = totals[invoice_id]
        if paid == 0:
            status = "unpaid"
        elif paid < expected:
            status = "partial"
        elif paid == expected:
            status = "paid"
        else:
            status = "overpaid"
        lines.append(f"{invoice_id}: {status}, paid {paid}, due {expected - paid}")
    for payment_id, invoice_id, amount in sorted(unmatched):
        lines.append(f"Unmatched {payment_id}: invoice {invoice_id}, amount {amount}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("invoices")
    parser.add_argument("payments")
    args = parser.parse_args()
    try:
        print(reconcile(args.invoices, args.payments))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(2, f"Error: {error}\n")


if __name__ == "__main__":
    main()
