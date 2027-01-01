import unittest

from destination import check_metadata


class Destination(unittest.TestCase):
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
