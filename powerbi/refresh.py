"""Update the embedded October 2026 base case or check it without writing."""
import argparse
import csv
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "MRI.SemanticModel/definition/tables/Allocation.tmdl"
DEFINITION = TABLE.parents[1]
ROLE = DEFINITION / "roles/Glasgow provider demo.tmdl"
SOURCE = HERE.parent / "report/allocation.csv"
COLUMNS = "code board waiting over_6w over_13w median_tests cap_5pct activity_slots long_wait_slots".split()
PAD = "\t" * 4 + " " * 12


def literal(text):
    if not text.strip() or not text.isprintable() or "#(" in text:
        raise ValueError("Check provider name or code")
    return '"' + text.replace('"', '""') + '"'


def screened_rows(source):
    """Index by provider code because the extracts use different sort orders."""
    with source.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        expected = "code board long_waits activity_matches screened_activity_slots long_wait_slots reassigned"
        if reader.fieldnames != expected.split():
            raise ValueError("Unexpected eligibility file schema")
        rows = list(reader)
    by_code = {row["code"]: row for row in rows}
    if len(by_code) != len(rows):
        raise ValueError("Duplicate provider in eligibility file")
    return by_code


def embedded_rows(eligibility=SOURCE.with_name("eligibility.csv")):
    with SOURCE.open(encoding="utf-8", newline="") as file:
        data = csv.reader(file)
        if next(data) != COLUMNS:
            raise ValueError("Unexpected allocation file schema")
        rows = list(data)
    if len(rows) != 15 or len({row[0] for row in rows}) != 15:
        raise ValueError("Expected one row for each of the 15 providers")
    screened = screened_rows(eligibility)
    if set(screened) != {row[0] for row in rows}:
        raise ValueError("Provider lists differ")
    totals = [0] * 7
    lines = []
    for code, board, *values in rows:
        n = list(map(int, values))
        waiting, six, long, median, cap, activity, priority = n
        if not (waiting >= six >= long >= 0 and cap == median // 20
                and 0 <= activity <= cap and 0 <= priority <= min(long, cap)):
            raise ValueError(f"Invalid counts at {code}")
        comparison = screened[code]
        slots = int(comparison["screened_activity_slots"])
        shift = priority - slots
        if not (comparison["board"] == board and 0 <= slots <= min(long, cap)
                and int(comparison["long_waits"]) == long
                and int(comparison["long_wait_slots"]) == priority
                and int(comparison["activity_matches"]) == min(long, activity)
                and int(comparison["reassigned"]) == shift):
            raise ValueError(f"Inconsistent screened plan at {code}")
        n.append(slots)
        for i, value in enumerate([long, activity, priority, min(long, activity),
                                   min(long, priority), slots, max(shift, 0)]):
            totals[i] += value
        cells = [literal(code), literal(board), *map(str, n)]
        lines.append(PAD + "{" + ", ".join(cells) + "}")
    if totals != [945, 400, 400, 284, 400, 400, 73]:
        raise ValueError(f"Review the report date, assumptions and expected totals before release. Got {totals}")
    return ",\n".join(lines) + "\n"


def demo_role(source):
    """Accept only the reviewed one-table example, with no assigned identities."""
    pattern = (r"role 'Glasgow provider demo'\s+modelPermission:\s+read\s+"
               r'tablePermission Allocation\s*=\s*Allocation\[code\]\s*=\s*"([^"]+)"')
    match = re.fullmatch(pattern, source.strip())
    if not match or match[1] != "S08000031":
        raise ValueError("Review the Glasgow demo role scope, permissions and membership")
    return match[1]


def refresh(check):
    declarations = (DEFINITION / "model.tmdl").read_text(encoding="utf-8")
    if (re.findall(r"^ref role (.+)$", declarations, re.M) != ["'Glasgow provider demo'"]
            or set(DEFINITION.rglob("roles/*.tmdl")) != {ROLE}
            or set(DEFINITION.rglob("tables/*.tmdl")) != {TABLE}):
        raise ValueError("Revisit demo role coverage for a changed model")
    demo_role(ROLE.read_text(encoding="utf-8"))
    model = TABLE.read_text(encoding="utf-8")
    start = PAD + "// CSV rows begin\n"
    end = PAD + "// CSV rows end\n"
    if model.count(start) != 1 or model.count(end) != 1 or model.index(end) < model.index(start):
        raise ValueError("Missing or moved M query markers")
    updated = model.split(start)[0] + start + embedded_rows() + end + model.split(end)[1]

    # Ensure every report field still refers to a declared column or measure.
    names = {"Column": set(re.findall(r"\tcolumn (\w+)", updated)),
             "Measure": set(re.findall(r"\tmeasure '([^']+)'", updated))}
    files = list((HERE / "MRI.Report/definition/pages").rglob("visual.json"))
    if len(files) != 9:
        raise ValueError("Review report layout changes")
    cards = set()
    for file in files:
        visual = json.loads(file.read_text(encoding="utf-8"))["visual"]
        for role in visual.get("query", {}).get("queryState", {}).values():
            for projection in role["projections"]:
                [(kind, ref)] = projection["field"].items()
                if visual["visualType"] == "card":
                    cards.add(ref["Property"])
                if ref["Expression"]["SourceRef"]["Entity"] != "Allocation" or ref["Property"] not in names[kind]:
                    raise ValueError(f"Unresolved field in {file}")
    if cards != {"Long waits", "Activity matches", "Priority matches", "Screened matches", "Incoming slots"}:
        raise ValueError("Review the five KPI cards")
    if check and model != updated:
        raise ValueError("Stale Power Query rows. Run refresh.py without --check.")
    if not check:
        TABLE.write_text(updated, encoding="utf-8", newline="\n")
    print("Checked 15 providers, the Glasgow demo role and nine visuals. Expected matches are 284, 400 and 400.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare against the CSV without updating TMDL")
    refresh(parser.parse_args().check)
