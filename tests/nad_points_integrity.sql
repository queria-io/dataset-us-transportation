select 1 from {{ ref('nad_points') }} where geometry is null or source_url is null or retrieved_at is null or source_sha256 is null or state_code is null or source_id is null
union all
select 1 where not exists (select 1 from {{ ref('nad_points') }})
union all
select 1 from {{ ref('nad_points') }} where state_code not in ('AK', 'AL', 'AR', 'AZ', 'CA', 'CO', 'CT', 'DC', 'DE', 'FL', 'GA', 'IA', 'ID', 'IL', 'IN', 'KS', 'KY', 'LA', 'MA', 'MD', 'ME', 'MN', 'MO', 'MT', 'NC', 'ND', 'NE', 'NJ', 'NM', 'NY', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC', 'SD', 'TN', 'TX', 'UT', 'VA', 'VI', 'VT', 'WA', 'WI', 'WV', 'WY')
union all
select 1 from {{ ref('nad_points') }} where state_code = 'AK' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'AL' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'AR' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'AZ' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'CA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'CO' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'CT' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'DC' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'DE' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'FL' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'GA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'IA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'ID' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'IL' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'IN' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'KS' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'KY' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'LA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'MA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'MD' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'ME' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'MN' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'MO' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'MT' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'NC' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'ND' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'NE' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'NJ' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'NM' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'NY' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'OH' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'OK' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'OR' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'PA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'RI' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'SC' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'SD' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'TN' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'TX' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'UT' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'VA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'VI' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'VT' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'WA' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'WI' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'WV' group by state_code,source_id having count(*) > 1
union all
select 1 from {{ ref('nad_points') }} where state_code = 'WY' group by state_code,source_id having count(*) > 1
