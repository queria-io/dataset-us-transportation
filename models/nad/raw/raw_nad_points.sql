{{ config(materialized='ephemeral') }}
select p.*, m.source.sha256 as source_sha256, m.source.url as source_url,
       m.source.date::timestamptz as retrieved_at
from read_parquet('data/nad/*.parquet') p
cross join read_json_auto('nad.json') m
