"""Command line: python -m job_dedup.cli postings.csv [--out unique.csv]"""
import argparse
import csv
import sys

from .core import dedupe, read_rows


def main(argv=None):
    p = argparse.ArgumentParser(description="Find duplicate job postings (company + role/req id).")
    p.add_argument("csv", help="CSV with at least 'company' and 'role' columns (optional 'link')")
    p.add_argument("--out", help="write de-duplicated rows to this CSV")
    a = p.parse_args(argv)
    rows = read_rows(a.csv)
    unique, dups = dedupe(rows)
    print(f"{len(rows)} rows -> {len(unique)} unique, {sum(len(v) for v in dups.values())} duplicates")
    for (company, role), extra in dups.items():
        print(f"  DUP  {company} | {role} x{len(extra) + 1}")
    if a.out and unique:
        with open(a.out, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(unique[0].keys()))
            w.writeheader()
            w.writerows(unique)
    return 0


if __name__ == "__main__":
    sys.exit(main())
