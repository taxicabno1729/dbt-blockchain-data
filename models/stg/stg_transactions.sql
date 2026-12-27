-- Staging model: clean raw transaction rows.
select
    tx_hash,
    cast(block_number as integer) as block_number,
    cast(block_timestamp as timestamp) as block_timestamp,
    lower(from_address) as from_address,
    lower(to_address) as to_address,
    cast(value_eth as double) as value_eth,
    cast(gas_price_gwei as double) as gas_price_gwei,
    cast(block_timestamp as date) as block_date
from {{ ref('raw_transactions') }}
where tx_hash is not null
