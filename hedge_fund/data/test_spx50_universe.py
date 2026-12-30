from pathlib import Path

import yaml

_REPO = Path(__file__).resolve().parents[2]
_SPX50 = _REPO / "docs/rsi/universes/spx50.yaml"
_US20 = _REPO / "docs/rsi/universes/us20.yaml"


def test_spx50_universe_invariants():
    assert _SPX50.is_file()
    tickers = yaml.safe_load(_SPX50.read_text())["tickers"]
    us20 = yaml.safe_load(_US20.read_text())["tickers"]
    assert 45 <= len(tickers) <= 55
    assert len(tickers) == len(set(tickers))
    assert "GOOGL" in tickers and "GOOG" not in tickers
    assert "BRK.B" in tickers
    assert set(us20).issubset(set(tickers))
    assert all(isinstance(t, str) for t in tickers)