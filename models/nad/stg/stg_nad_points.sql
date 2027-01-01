{{ config(materialized='ephemeral') }}
select st as state_code, id as source_id, house as house_number, street as street_name,
       county as county_name, city as municipality, postal as postal_city, urb as urbanization,
       zip as postal_code, placement, provider, lifecycle, lng as longitude, lat as latitude,
       ('POINT(' || lng || ' ' || lat || ')')::geometry as geometry,
       source_sha256, source_url, retrieved_at
from {{ ref('raw_nad_points') }}
