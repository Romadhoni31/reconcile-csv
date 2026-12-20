import tempfile
import unittest
from pathlib import Path

from reconcile_csv.engine import reconcile_files


class ReconcileCsvTests(unittest.TestCase):
    def test_tolerance_and_mismatch(self):
        with tempfile.TemporaryDirectory() as td:
            left = Path(td) / "a.csv"
            right = Path(td) / "b.csv"
            left.write_text("id,qty\n1,10\n2,5\n", encoding="utf-8")
            right.write_text("id,qty\n1,10\n2,5.04\n", encoding="utf-8")

            res_ok = reconcile_files(left, right, keys=["id"], cols=["qty"], tolerance=0.05)
            self.assertEqual(res_ok["exit_code"], 0)

            res_fail = reconcile_files(left, right, keys=["id"], cols=["qty"], tolerance=0.01)
            self.assertEqual(res_fail["exit_code"], 2)
            self.assertEqual(res_fail["counts"]["mismatches"], 1)


if __name__ == "__main__":
    unittest.main()
