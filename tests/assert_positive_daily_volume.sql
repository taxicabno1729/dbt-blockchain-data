-- Singular test: daily volume totals must be non-negative.
select *
from {{ ref('fact_daily_tx_volume') }}
where tx_count <= 0 or total_value_eth < 0
