{% if target.name != 'local' %}
{{ config(materialized='regional', regional_glob='data/nad/*.parquet', write_group=1, partitioned_by='state_code') }}
{% endif %}
select * from {{ ref('stg_nad_points') }}
