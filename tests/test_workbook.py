"""Reconcile saved Excel values to the public base case without opening Excel."""
import csv
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class ExcelReleaseTest(unittest.TestCase):
    def test_published_snapshot(self):
        # Check the last saved values only. Excel recalculates the editable model.
        with ZipFile(ROOT / "MRI.xlsx") as book:
            sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
            strings = ["".join(t.itertext()) for t in
                       ET.fromstring(book.read("xl/sharedStrings.xml"))]
        values = {}
        for cell in sheet.iterfind(".//{*}c"):
            v = cell.findtext("{*}v")
            self.assertNotEqual(cell.get("t"), "e", cell.get("r"))
            if v is not None:
                if cell.get("t") == "s":
                    v = strings[int(v)]
                elif cell.get("t", "n") == "n":
                    v = float(v)
                values[cell.get("r")] = v

        with (ROOT / "report/allocation.csv").open(newline="", encoding="utf-8") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 15)
        with (ROOT / "report/eligibility.csv").open(newline="", encoding="utf-8") as source:
            screened = {r["code"]: r for r in csv.DictReader(source)}
        self.assertEqual(set(screened), {r["code"] for r in rows})
        for i, row in enumerate(rows, start=13):
            comparison = screened[row["code"]]
            slots = int(comparison["screened_activity_slots"])
            self.assertEqual(values[f"J{i}"], slots)
            self.assertEqual(values[f"K{i}"], min(slots, int(row["over_13w"]), int(row["cap_5pct"])))
            self.assertEqual(values[f"L{i}"], int(comparison["reassigned"]))
            self.assertEqual(values[f"B{i}"], row["board"])
            for col, field in zip("CDEF", ["over_13w", "cap_5pct", "activity_slots", "long_wait_slots"]):
                self.assertEqual(values[f"{col}{i}"], int(row[field]))
            for col, field in (("G", "activity_slots"), ("H", "long_wait_slots")):
                self.assertEqual(values[f"{col}{i}"], min(int(row["over_13w"]), int(row[field])))
        self.assertEqual([values[c] for c in ["D6", "D7", "E7", "F7", "I28"]],
                         [284, 400, 360, 56000, 116])
        self.assertEqual([values[c] for c in ["D8", "E8", "F8", "J28", "K28", "L28"]],
                         [400, 360, 56000, 400, 400, 73])
