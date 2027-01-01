import json
import unittest
from pathlib import Path
from uuid import UUID

from destination import check_metadata


class Destination(unittest.TestCase):
    def test_permanent_dataset_id(self):
        # FDL derives table identifiers from this UUID. Never regenerate it.
        package = json.loads(Path("datapackage.json").read_text())
        self.assertEqual(
            UUID(package["fdl:id"]), UUID("01a2d32f-aaa3-700a-b7ad-2f1e8211153b")
        )

    def test_private_review_terms(self):
        # Queria requires explicit flags even when FDL accepts omission.
        package = json.loads(Path("datapackage.json").read_text())
        self.assertTrue(package["licenses"])
        for license_info in package["licenses"]:
            self.assertIs(license_info["commercial_use"], False)
            for key in ("share_alike", "attribution_required"):
                self.assertIsInstance(license_info[key], bool)

    def test_visibility(self):
        private = {
            "handle": "queria",
            "name": "us_transportation",
            "visibility": "private",
        }
        check_metadata(private)
        for field, value in [
            ("visibility", "public"),
            ("visibility", None),
            ("handle", "other"),
            ("name", "other"),
        ]:
            with self.assertRaises(RuntimeError):
                check_metadata({**private, field: value})
