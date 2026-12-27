"""End-to-end test: run `dbt build` and check the built marts in DuckDB."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _dbt_executable() -> str:
    candidate = Path(sys.executable).parent / "dbt"
    if candidate.exists():
        return str(candidate)
    found = shutil.which("dbt")
    if not found:
        pytest.skip("dbt executable not installed")
    return found


@pytest.fixture(scope="module")
def built_db(tmp_path_factory):
    """Run dbt build (seeds, models and data tests) into the project target."""
    proc = subprocess.run(
        [
            _dbt_executable(),
            "build",
            "--profiles-dir",
            str(ROOT),
            "--project-dir",
            str(ROOT),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, (proc.stdout + proc.stderr)[-3000:]
    db_path = ROOT / "target" / "blockchain_data.duckdb"
    assert db_path.exists()
    return db_path


def test_dbt_build_creates_expected_rows(built_db):
    con = duckdb.connect(str(built_db), read_only=True)
    try:
        assert con.execute("select count(*) from main.stg_transactions").fetchone()[0] == 8
        assert con.execute("select count(*) from main.fact_daily_tx_volume").fetchone()[0] == 3
        assert con.execute("select count(*) from main.dim_addresses").fetchone()[0] == 8
    finally:
        con.close()


def test_daily_tx_volume_mart_values(built_db):
    con = duckdb.connect(str(built_db), read_only=True)
    try:
        rows = con.execute(
            "select cast(transaction_date as varchar), tx_count, total_value_eth "
            "from main.fact_daily_tx_volume order by transaction_date"
        ).fetchall()
    finally:
        con.close()
    assert rows[0] == ("2026-01-01", 4, 4.25)
    assert rows[1] == ("2026-01-02", 3, 3.85)
    assert rows[2] == ("2026-01-03", 1, 0.4)


def test_dbt_build_reports_passing_tests(built_db):
    # The fixture asserted exit code 0; also sanity check the run artifacts.
    manifest = ROOT / "target" / "manifest.json"
    run_results = ROOT / "target" / "run_results.json"
    assert manifest.exists() and run_results.exists()
