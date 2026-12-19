import os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from job_dedup.core import normalize, dedupe, req_id, read_rows
from job_dedup.cli import main


class TestCore(unittest.TestCase):
    def test_normalize_suffix_and_punct(self):
        self.assertEqual(normalize("Acme Corp., Inc."), "acme")
        self.assertEqual(normalize(None), "")

    def test_noise_dropped(self):
        self.assertEqual(normalize("Software Developer Co-op, Summer 2027", drop_noise=True), "software developer")

    def test_req_id(self):
        self.assertEqual(req_id("Data Analyst R-0000194150"), "r0000194150")
        self.assertEqual(req_id("no id here"), "")

    def test_dedupe_by_req_and_role(self):
        rows = [
            {"company": "RBC", "role": "Data Analyst Intern R-0000195050"},
            {"company": "RBC Inc.", "role": "2027 Data Analyst R-0000195050"},
            {"company": "Acme", "role": "Software Developer Co-op Summer 2027"},
            {"company": "ACME Ltd", "role": "Software Developer Intern Winter 2027"},
            {"company": "Acme", "role": "QA Analyst"},
        ]
        unique, dups = dedupe(rows)
        self.assertEqual(len(unique), 3)
        self.assertEqual(sum(len(v) for v in dups.values()), 2)

    def test_cli_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            src, out = os.path.join(d, "in.csv"), os.path.join(d, "out.csv")
            with open(src, "w") as fh:
                fh.write("Company,Role,Link\nA Inc,Dev Intern 2027,x\nA,Dev Co-op,y\nB,QA,z\n")
            self.assertEqual(main([src, "--out", out]), 0)
            self.assertEqual(len(read_rows(out)), 2)


if __name__ == "__main__":
    unittest.main()
