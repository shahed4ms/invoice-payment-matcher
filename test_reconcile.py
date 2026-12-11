from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class ReconcileCLI(unittest.TestCase):
    def run_cli(self, payments):
        return subprocess.run(
            [sys.executable, str(ROOT / "reconcile.py"), str(ROOT / "invoices.csv"), str(payments)],
            capture_output=True,
            text=True,
        )

    def test_demo(self):
        result = self.run_cli(ROOT / "payments.csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(), [
            "Invoice balances (minor units)",
            "INV-101: paid, paid 12500, due 0",
            "INV-102: partial, paid 2000, due 7000",
            "INV-103: unpaid, paid 0, due 3000",
            "INV-104: overpaid, paid 1200, due -200",
            "Unmatched P-5: invoice INV-999, amount 800",
        ])

    def test_duplicate_id_rejects_entire_report(self):
        with tempfile.TemporaryDirectory() as directory:
            payments = Path(directory) / "payments.csv"
            payments.write_text(
                "payment_id,invoice_id,amount_minor\nP-1,INV-101,5000\nP-1,INV-102,2000\n",
                encoding="utf-8",
            )
            result = self.run_cli(payments)
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate payment_id", result.stderr)
        self.assertEqual(result.stdout, "")
