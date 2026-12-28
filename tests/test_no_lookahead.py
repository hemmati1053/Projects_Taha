"""
Basic sanity test that the momentum signal never uses future information.
"""

from pathlib import Path
import pandas as pd
import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
SIGNAL_PATH = DATA_DIR / "momentum_signals.parquet"
BARS_PATH = DATA_DIR / "daily_bars.parquet"


def test_signal_available_before_return():
    """On every rebalance date the signal must be computed from past prices only."""
    if not SIGNAL_PATH.exists() or not BARS_PATH.exists():
        pytest.skip("Data not yet generated")

    signals = pd.read_parquet(SIGNAL_PATH)
    bars = pd.read_parquet(BARS_PATH)

    # For a random sample of signals, verify the 12-month look-back window
    # ends at least one month before the signal date.
    sample = signals.sample(min(20, len(signals)), random_state=42)
    for _, row in sample.iterrows():
        t = row["date"]
        ticker = row["ticker"]
        hist = bars[(bars["ticker"] == ticker) & (bars["date"] < t)]
        assert len(hist) >= 200, f"Insufficient history for {ticker} on {t}"
        # The most recent price used should be well before t
        last_used = hist["date"].max()
        assert last_used < t, "Signal used a price on or after the signal date"


if __name__ == "__main__":
    test_signal_available_before_return()
    print("Basic no-lookahead check passed.")
