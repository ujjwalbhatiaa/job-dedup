# job-dedup

Small Python tool that finds duplicate job postings across CSV exports before you apply twice.

It normalises company names (drops Inc/Ltd/Corp, punctuation, case) and matches postings by
requisition ID when one is present (R-0000194150, JR2030447, Req #123), otherwise by the role
title with term words removed (Summer/Winter, 2027, co-op, intern).

## Usage

    python -m job_dedup.cli postings.csv --out unique.csv

CSV needs `company` and `role` columns; `link` is optional.

## Tests

    python -m unittest discover -s tests -v

No dependencies beyond the Python 3 standard library.
