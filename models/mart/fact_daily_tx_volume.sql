-- Mart: daily transaction volume from staging transactions.
select
    block_date as transaction_date,
    count(*) as tx_count,
    count(distinct from_address) as unique_senders,
    round(sum(value_eth), 4) as total_value_eth,
    round(avg(value_eth), 4) as avg_value_eth
from {{ ref('stg_transactions') }}
group by block_date
