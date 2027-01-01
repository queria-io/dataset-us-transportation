"""Verify the USDOT archive, then stream the single Deflate64 text member."""

import hashlib
import json
import os
import shutil
import struct
import tempfile
import zipfile
import zlib
from pathlib import Path

import duckdb
import inflate64

PIN = Path(__file__).with_name("nad.json")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def blocks(path):
    with zipfile.ZipFile(path) as archive, path.open("rb") as f:
        (member,) = [
            m for m in archive.infolist() if m.filename.lower().endswith(".txt")
        ]
        if member.compress_type != 9:
            raise ValueError("Review the new archive format")
        f.seek(member.header_offset + 26)
        f.seek(sum(struct.unpack("<HH", f.read(4))), 1)
        decoder = inflate64.Inflater()
        left = member.compress_size
        crc = size = 0
        while left:
            chunk = f.read(min(left, 2**20))
            if not chunk:
                raise EOFError("Truncated NAD archive")
            left -= len(chunk)
            data = decoder.inflate(chunk)
            crc = zlib.crc32(data, crc)
            size += len(data)
            yield data
        if crc != member.CRC or size != member.file_size:
            raise ValueError("Invalid NAD text member")


def batches(chunks, limit=128 * 2**20):
    buf = bytearray()
    header = None
    for chunk in chunks:
        buf.extend(chunk)
        if header is None and b"\n" in buf:
            end = buf.index(b"\n") + 1
            header = bytes(buf[:end])
            del buf[:end]
        if header is None:
            continue
        # Match the reviewed loader's fixed read followed by readline().
        # Deflate block boundaries must not affect CSV dialect detection.
        while len(buf) > limit:
            end = buf.find(b"\n", limit) + 1
            while end and buf.count(b'"', 0, end) % 2:
                end = buf.find(b"\n", end) + 1
            if not end:
                if len(buf) > 2 * limit:
                    raise ValueError("No complete CSV record boundary")
                break
            yield header + buf[:end]
            del buf[:end]
    if not header or buf.count(b'"') % 2:
        raise ValueError("Incomplete CSV")
    if buf:
        yield header + buf


def project(db, chunks, work, expected):
    block = work / "block.csv"
    parts = work / "parts"
    parts.mkdir()
    out = work / "nad"
    out.mkdir()
    rejected = 0
    for i, data in enumerate(chunks):
        block.write_bytes(data)
        db.execute(
            """
        copy (select OID_ as id, AddNo_Full as house, StNam_Full as street,
          County, Inc_Muni as city, Post_City as postal, Urbnztn_PR as urb,
          State as st, Zip_Code as zip, try_cast(Longitude as double) as lng,
          try_cast(Latitude as double) as lat, Placement, NAD_Source as provider, Lifecycle
          from read_csv(?,header=true,all_varchar=true,delim=',',quote='"',escape='"',strict_mode=false,
            store_rejects=true,parallel=false)
          where AddNo_Full is not null and StNam_Full is not null
            and try_cast(Longitude as double) between -180 and 180
            and try_cast(Latitude as double) between -90 and 90)
          to ? (format parquet,partition_by(st),compression zstd)
        """,
            [str(block), str(parts / str(i))],
        )
        rejected += db.execute(
            "select count(distinct line) from reject_errors"
        ).fetchone()[0]
        db.execute("delete from reject_errors")
        if (i + 1) % 50 == 0:
            print(f"Read {i + 1} batches, {rejected} rejected records", flush=True)
    print(f"Total rejected records: {rejected}", flush=True)
    if {p.name[3:] for p in parts.glob("*/st=*")} != set(expected):
        raise ValueError("Unexpected region coverage")
    for code, count in expected.items():
        dest = out / f"{code}.parquet"
        db.execute(
            "copy (select * from read_parquet(?, hive_partitioning=true)) to ? (format parquet,compression zstd)",
            [str(parts / f"*/st={code}/*.parquet"), str(dest)],
        )
        actual = db.execute(
            "select count(*) from read_parquet(?)", [str(dest)]
        ).fetchone()[0]
        if actual != count:
            raise ValueError(
                f"Unexpected row count for {code}: expected {count}, got {actual}"
            )
    return out


def validate():
    pin = json.loads(PIN.read_text())
    paths = {p.stem: p for p in Path("data/nad").glob("*.parquet")}
    manifest = json.loads(Path("data/receipt.json").read_text())
    if (
        manifest["pin"] != digest(PIN)
        or paths.keys() != pin["rows"].keys()
        or manifest["files"] != {k: digest(v) for k, v in paths.items()}
    ):
        raise ValueError("Incomplete, stale or changed NAD inputs")


def prepare():
    pin = json.loads(PIN.read_text())
    target = Path("data/nad")
    target.parent.mkdir(exist_ok=True)
    if target.exists():
        raise ValueError("Use a fresh staging directory")
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        work = Path(tmp)
        archive = work / "TXT.zip"
        if os.getenv("NAD_ARCHIVE"):
            archive = Path(os.environ["NAD_ARCHIVE"])
        else:
            from shared.fetch import download

            if shutil.disk_usage(work).free < 25_000_000_000:
                raise ValueError("Insufficient scratch space for the national build")
            download(
                pin["source"]["url"],
                archive,
                user_agent="dataset-us-transportation",
                timeout=300,
                retries=0,
            )
        if (
            archive.stat().st_size != pin["source"]["bytes"]
            or digest(archive) != pin["source"]["sha256"]
        ):
            raise ValueError("Review changed USDOT archive")
        with duckdb.connect(config={"threads": 2, "memory_limit": "4GB"}) as db:
            out = project(db, batches(blocks(archive)), work, pin["rows"])
        receipt = {
            "pin": digest(PIN),
            "files": {p.stem: digest(p) for p in out.glob("*.parquet")},
        }
        out.rename(target)
        Path("data/receipt.json").write_text(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    prepare()
