# dbt Blockchain Data Warehouse

A small dbt project for blockchain transaction analytics. It runs
**credential-free on DuckDB** from a synthetic seed fixture so the models and
data tests can be executed locally and in CI; point the profile at a real
warehouse (e.g. BigQuery) for production data.

> The data in `seeds/raw_transactions.csv` is a small **synthetic fixture**
> (dummy `0x…` addresses, 8 transactions over 3 days). It is not mainnet data.

## Models

| Layer | Model | Description |
|-------|-------|-------------|
| Staging | `stg_transactions` (`models/stg/`) | Typed, cleaned transaction rows from the seed |
| Mart | `fact_daily_tx_volume` (`models/mart/`) | Daily tx count, unique senders, total/avg ETH value |
| Mart | `dim_addresses` (`models/mart/`) | One row per address with first/last seen date and appearance count |

## Getting Started

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt          # dbt-core + dbt-duckdb + pytest

# Profile: profiles.yml (local DuckDB, no credentials)
dbt build --profiles-dir . --project-dir .   # seeds + models + 14 schema tests + 1 singular test
pytest -q                                     # runs dbt build and asserts the mart values
```

`dbt build` writes `target/blockchain_data.duckdb` (gitignored). To use a
real warehouse, replace the `profiles.yml` output with your adapter and load
real data into the seed/source tables.

## Tests

- 14 dbt schema tests (unique / not_null on ids, dates, counts and amounts)
- 1 singular test (`tests/assert_positive_daily_volume.sql`)
- `tests/test_dbt_models.py` runs `dbt build` and checks the built mart values

## Notes / Limits

- Scope is intentionally small and honest: a 3-day synthetic fixture, not a
  warehouse deployment.
- The "incremental + partition keys" notes from earlier drafts are not
  implemented here; all models are view/table materialisations.

## License

Apache-2.0 — see [LICENSE](LICENSE). Copyright notice in [NOTICE](NOTICE).
