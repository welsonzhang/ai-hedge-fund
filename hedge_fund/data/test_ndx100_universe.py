from pathlib import Path

import yaml

_REPO = Path(__file__).resolve().parents[2]
_PATH = _REPO / "docs" / "rsi" / "universes" / "ndx100.yaml"

_FORBIDDEN = {"GOOG", "ANT", "SPCX", "HONA", "MDLN"}


def test_ndx100_universe_file_invariants():
    assert _PATH.is_file(), "ndx100.yaml missing"
    data = yaml.safe_load(_PATH.read_text())
    tickers = data["tickers"]
    assert isinstance(tickers, list)
    assert 90 <= len(tickers) <= 101
    assert len(tickers) == len(set(tickers))
    assert "GOOGL" in tickers
    assert "AAPL" in tickers and "MSFT" in tickers and "NVDA" in tickers
    assert not (_FORBIDDEN & set(tickers))
    assert all(isinstance(t, str) and t == t.upper() for t in tickers)