import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

import duckdb

from prepare import batches, blocks, project

HEADER = b"OID_,AddNo_Full,StNam_Full,County,Inc_Muni,Post_City,Urbnztn_PR,State,Zip_Code,Longitude,Latitude,Placement,NAD_Source,Lifecycle\n"
ROW = b"1,1600,Pennsylvania Ave NW,,Washington,Washington,,DC,20500,-77.0365,38.8977,Building,Fixture,Current\n"


class Delivery(unittest.TestCase):
    def test_boundaries(self):
        text = b'a,b\n1,"line\ntwo"\n2,test'
        self.assertEqual(
            list(batches([text[:4], text[4:11], text[11:]], 8)),
            [b'a,b\n1,"line\ntwo"\n', b"a,b\n2,test"],
        )

    def test_chunk_independence(self):
        text = b"a,b\n1,abc\n2,def\n3,ghi\n4,jkl\n"
        expected = [b"a,b\n1,abc\n2,def\n", b"a,b\n3,ghi\n4,jkl\n"]
        for cut in range(len(text)):
            self.assertEqual(list(batches([text[:cut], text[cut:]], 8)), expected)

    def test_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.zip"
            # An uncompressed DEFLATE block works with both DEFLATE and Deflate64.
            with zipfile.ZipFile(
                path, "w", zipfile.ZIP_DEFLATED, compresslevel=0
            ) as archive:
                archive.writestr("fixture.txt", HEADER + ROW)
            data = bytearray(path.read_bytes())
            for offset in (8, data.index(b"PK\x01\x02") + 10):
                struct.pack_into("<H", data, offset, 9)
            path.write_bytes(data)
            self.assertEqual(b"".join(blocks(path)), HEADER + ROW)
            data[data.index(b"1600")] = ord("9")
            path.write_bytes(data)
            with self.assertRaises(ValueError):
                list(blocks(path))

    def test_counts(self):
        with (
            tempfile.TemporaryDirectory(dir=".") as tmp,
            duckdb.connect() as db,
            self.assertRaises(ValueError),
        ):
            project(db, [HEADER + ROW], Path(tmp), {"DC": 2})


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=".") as tmp, duckdb.connect() as db:
        dest = Path("data/nad")
        dest.parent.mkdir(exist_ok=True)
        out = project(
            db,
            [
                HEADER + ROW + ROW.replace(b"38.8977", b"999"),
                HEADER + ROW.replace(b"1,1600", b"2,1600"),
            ],
            Path(tmp),
            {"DC": 2},
        )
        out.rename(dest)
