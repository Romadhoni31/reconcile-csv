# reconcile-csv

Alat rekonsiliasi dua file CSV/TSV berbasis kunci komposit untuk Termux menggunakan Python standard library.

## Aturan & Exit Code
- FAIL (exit=2): kunci hanya ada di kiri/kanan, atau ada selisih nilai di luar toleransi (--tol).
- WARN (exit=1): duplikat kunci di salah satu/kedua file tanpa mismatch fatal.
- OK (exit=0): data sinkron.

## Contoh
PYTHONPATH=src python -m reconcile_csv.cli diff data/a.csv data/b.csv --keys id --cols qty --tol 0.05 --report-json reports/latest.json --report-md reports/latest.md
