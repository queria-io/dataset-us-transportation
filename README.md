# U.S. Department of Transportation

Build `us_transportation.nad.points` from the [National Address Database](https://www.transportation.gov/gis/national-address-database). Release 24 has 99,226,102 eligible records across parts of 45 states, D.C. and the U.S. Virgin Islands. HI, MI, MS, NH, NV and PR have no eligible rows. A point can represent a building, an entrance or another placement. Preserve the provider and placement when using coordinates.

The key is (state_code, source_id) within one release. Do not infer that an identifier persists between releases. Source URL, digest and original receipt date refer to the reviewed national ZIP. The projection omits resident names. It keeps records with a house number, street and coordinates within geographic bounds.

## Build locally

Use Python 3.13, uv and a clean checkout. Allow space for the 8.48 GB ZIP, temporary state partitions, the local table and spill files. The preparation command checks for 25 GB free before downloading. The full local build may require more.

```sh
git clone --depth=1 https://github.com/queria-io/dataset-shared.git shared
uv sync --locked
uv run python prepare.py
uv run dbt build --profiles-dir ci
```

Set NAD_ARCHIVE to an existing ZIP for offline acquisition. Both paths verify the pinned size and SHA-256 before streaming the Deflate64 text. The loader verifies the member CRC and size and checks counts per region. It retains only projected columns, then dbt reads the partitions, adds lineage and constructs points. CI uses a synthetic fixture and does not download the national archive.

## Review and updates

Review the [USDOT disclaimer](https://www.transportation.gov/mission/open/gis/national-address-database/national-address-database-nad-disclaimer) and state restrictions. Do not use this dataset for mailing or solicitation lists. Before distribution, review commercial reuse in NM, NC and IN, territorial conditions in VI, and procedures for suppressing protected addresses and updating historical releases. These are outstanding review items. Do not assume unrestricted use.

Update nad.json, the regional integrity checks and FDL descriptions together for a reviewed revision. Validate national counts and compare a clean build with a partition refresh. The Apply workflow requires manual confirmation on main and an existing authorized Queria dataset. Confirm visibility and removal procedures before running it. Merging does not publish any data.

## Verify the national build without publishing

After merge, choose **Actions → Verify national NAD build → Run workflow**
on main. The workflow needs read access to the repository. It does not use
the Apply workflow, request a catalog token, or upload any data artifacts.
On a disposable hosted runner with less than 25 GB free it first removes
unused Android, .NET and Haskell SDKs, then checks available space again.

The download and projection use the pin in `nad.json`. The verifier checks
the input receipts and runs dbt twice in a temporary local DuckLake catalog.
It compares every region count with the pin on both runs and requires the
same Parquet paths and SHA-256 digests after the unchanged run. See the job
summary for counts and elapsed times. This tests an unchanged refresh.
Changes to individual partitions still require a separate update test.

To run locally, follow the setup through `uv run python prepare.py`, then
run `uv run --locked python -m ci.verify_lake`. Regular PR checks use two
synthetic rows to exercise the same DuckLake code without fetching NAD.

## Private review destination

The manual Apply requests private creation of `queria/us_transportation` if
missing. Existing datasets retain their visibility. The build checks the
authenticated owner, name and visibility before writing any address rows.
An unknown or public destination stops the build. A repository merge or
the national verification job alone does not register a dataset.

Use this full snapshot for private review only. Before public distribution,
check both the address region and contributing provider. A provider may
supply points in neighboring states. Exclude unreviewed combinations and
apply protected-address removals before constructing a public snapshot.
Do not make the private dataset or its historical versions public.
