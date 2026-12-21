"""Validate the published role and predict its totals without a running DAX engine."""
import csv
import unittest

from powerbi.refresh import ROLE, demo_role, embedded_rows


class ProviderRoleTests(unittest.TestCase):
    def test_provider_and_aggregate_scope(self):
        code = demo_role(ROLE.read_text(encoding="utf-8"))
        # Read the same ten fields Power Query will load from the reviewed CSV join.
        records = list(csv.reader(
            (row.strip().strip("{},") for row in embedded_rows().splitlines()),
            skipinitialspace=True,
        ))
        self.assertEqual(len(records), 15)
        visible = [r for r in records if r[0] == code]
        self.assertEqual([r[1] for r in visible], ["Greater Glasgow and Clyde"])
        self.assertFalse(any(r[0] == "S08000024" for r in visible))  # Lothian
        waiting, six, long, _, capacity, activity, priority, screened = map(int, visible[0][2:])
        self.assertEqual((waiting, six, long, capacity), (7339, 1561, 569, 225))
        matches = [min(long, slots) for slots in (activity, screened, priority)]
        self.assertEqual(matches, [107, 154, 225])
        self.assertEqual((matches[1] - matches[0], max(0, priority - screened)), (47, 71))
        self.assertEqual(long - matches[2], 344)
        self.assertEqual(round(100 * matches[2] / long, 1), 39.5)

    def test_reject_changed_scope_permissions_and_members(self):
        original = ROLE.read_text(encoding="utf-8")
        for changed in (
            original.replace("S08000031", "S08000024"),
            original.strip() + " || TRUE()",
            original.replace("read", "administrator"),
            original + "\n\tmember 'example'\n",
            original.replace("Allocation[code]", "Allocation[Provider]"),
        ):
            with self.subTest(changed=changed):
                with self.assertRaisesRegex(ValueError, "Glasgow demo role"):
                    demo_role(changed)
