"""Check the allocation join and the planner as delivered to a reader."""
import csv
import json
import re
import tempfile
import unittest
from pathlib import Path

from powerbi.refresh import SOURCE, embedded_rows, refresh

ROOT = SOURCE.parents[1]


class PublicationTests(unittest.TestCase):
    def test_power_bi_release(self):
        refresh(check=True)

    def test_match_by_code_and_reject_inconsistent_providers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "eligibility.csv"
            header, *rows = SOURCE.with_name(path.name).read_text(encoding="utf-8").splitlines()
            path.write_text("\n".join([header, *reversed(rows)]), encoding="utf-8")
            self.assertEqual(embedded_rows(path), embedded_rows())
            path.write_text("\n".join([header, *rows, rows[0]]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate provider"):
                embedded_rows(path)
            rows[0] = rows[0].rsplit(",", 1)[0] + ",999"
            path.write_text("\n".join([header, *rows]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Inconsistent screened plan"):
                embedded_rows(path)

    def test_offline_planner_matches_all_scenarios(self):
        html = (ROOT / "dashboard.html").read_text(encoding="utf-8")
        self.assertNotRegex(html, r"(?i)<script[^>]+src=|https?://|fetch\(")
        plans = json.loads(re.search(r"const data = (.*);", html).group(1))["plans"]
        self.assertEqual(len(plans), 9)
        with SOURCE.with_name("scenarios.csv").open(encoding="utf-8", newline="") as source:
            controls = list(csv.DictReader(source))
        self.assertEqual(len(controls), 27)
        for result in controls:
            plan = plans[result["budget"] + "-" + result["cap_pct"]]
            policy = result["policy"]
            field = "targeted" if policy == "long" else policy
            rows = plan["rows"]
            self.assertEqual(len(rows), 15)
            self.assertEqual(sum(r[field] for r in rows), int(result["assigned"]))
            matched = sum(min(r[field], r["ceiling"], r["waits"]) for r in rows)
            self.assertEqual(matched, int(result["possible_matches"]))
            self.assertEqual(plan[policy + "Count"], matched)
