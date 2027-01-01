"""Verify two builds in one disposable DuckLake catalog, without FDL credentials."""

import argparse
import json
import os
import subprocess
import tempfile
import time
from pathlib import Path

import duckdb

from prepare import PIN, digest, validate


def snapshot(root, expected):
    lake = root / "lake"
    with duckdb.connect(config={"threads": 1, "memory_limit": "4GB"}) as db:
        db.execute("load sqlite_scanner; load ducklake; load spatial")
        catalog = str(root / "catalog.sqlite").replace("'", "''")
        path = str(lake).replace("'", "''")
        db.execute(
            f"attach 'ducklake:{catalog}' as dl (meta_type 'sqlite', data_path '{path}', read_only)"
        )
        counts = dict(
            db.execute("""
            select state_code, count(*) from dl.nad.points group by state_code
        """).fetchall()
        )
        if counts != expected:
            raise ValueError("Regional counts differ from the expected inventory")
    files = {p.relative_to(lake): digest(p) for p in lake.rglob("*.parquet")}
    if not files:
        raise ValueError("Expected physical DuckLake partitions")
    return files


def verify(fixture):
    if fixture:
        expected = {"DC": 2}
    else:
        validate()
        expected = json.loads(PIN.read_text())["rows"]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        env = dict(
            os.environ,
            NAD_CHECK_CATALOG=str(root / "catalog.sqlite"),
            NAD_CHECK_DATA=str(root / "lake"),
            DBT_SEND_ANONYMOUS_USAGE_STATS="false",
        )
        for run in ("initial", "unchanged"):
            start = time.monotonic()
            subprocess.run(
                ["dbt", "build", "--profiles-dir", "ci/national"], env=env, check=True
            )
            files = snapshot(root, expected)
            if run == "initial":
                initial = files
            elif files != initial:
                raise ValueError("Unchanged inputs produced different Parquet files")
            line = (
                f"{run} | {len(expected)} regions | {sum(expected.values()):,} rows | "
                f"{len(files)} files | {time.monotonic() - start:.1f} seconds"
            )
            print(line, flush=True)
            if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
                with Path(summary).open("a") as stream:
                    print(f"- {line}", file=stream)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixture", action="store_true")
    verify(parser.parse_args().fixture)
