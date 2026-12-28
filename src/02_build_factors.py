"""
02_build_factors.py

Construct a classic 12-1 month cross-sectional momentum signal
with strict point-in-time lag.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import polars as pl

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
OUT_PATH = DATA_DIR / "momentum_signals.parquet"


def build_momentum() -> None:
    bars_path = DATA_DIR / "daily_bars.parquet"
    if not bars_path.exists():
        raise FileNotFoundError("Run 01_download_data.py first")

    print("Loading bars with DuckDB ...")
    con = duckdb.connect()
    df = con.execute(f"""
        SELECT date, ticker, close
        FROM read_parquet('{bars_path}')
        ORDER BY ticker, date
    """).fetchdf()

    pl_df = pl.from_pandas(df)

    # 12-1 momentum: return from 12 months ago to 1 month ago
    pl_df = pl_df.with_columns([
        pl.col("close").shift(21).over("ticker").alias("close_1m_ago"),
        pl.col("close").shift(252).over("ticker").alias("close_12m_ago"),
    ])

    pl_df = pl_df.with_columns(
        ((pl.col("close_1m_ago") / pl.col("close_12m_ago")) - 1.0).alias("mom_12_1")
    )

    # Month-end sampling
    pl_df = pl_df.with_columns(pl.col("date").dt.month_end().alias("month_end"))
    month_ends = (
        pl_df
        .group_by(["ticker", "month_end"])
        .agg(pl.col("date").max().alias("date"))
        .join(pl_df, on=["ticker", "date"], how="inner")
        .select(["date", "ticker", "close", "mom_12_1"])
        .drop_nulls(subset=["mom_12_1"])
    )

    # Cross-sectional rank
    month_ends = month_ends.with_columns(
        pl.col("mom_12_1").rank(method="average").over("date").alias("mom_rank")
    )
    month_ends = month_ends.with_columns(
        (pl.col("mom_rank") / pl.col("mom_rank").max().over("date")).alias("mom_rank_pct")
    )

    out = month_ends.to_pandas()
    print(f"Shape before write: {out.shape}")
    out.to_parquet(OUT_PATH, index=False, engine="pyarrow")
    print(f"Wrote {len(out):,} month-end signals → {OUT_PATH}")
    print(out.head())


if __name__ == "__main__":
    build_momentum()
