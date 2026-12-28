"""Fixed-peer relative residual mean-reversion — prices only.

Each ticker maps to a peer (e.g. V↔MA). Overweight names that lagged their
peer over the lookback. Tickers without a peer abstain (value 0) so the
sleeve only expresses views on paired names; blend with an EW floor via
``tilt`` when desired.
"""

from __future__ import annotations

from datetime import date as date_cls
from datetime import timedelta

from hedge_fund.data.protocol import DataClient
from hedge_fund.models import Signal
from hedge_fund.signals.base import QuantModel
from hedge_fund.signals.residual_momentum import ResidualMomentumModel

# Liquid us20-friendly peers (symmetric where possible). Not cointegration.
# Prefer both legs inside docs/rsi/universes/us20.yaml so books stay dense.
_DEFAULT_PEERS: dict[str, str] = {
    "V": "MA",
    "MA": "V",
    "AMD": "NVDA",
    "NVDA": "AMD",
    "GOOGL": "META",
    "META": "GOOGL",
    "JNJ": "UNH",
    "UNH": "JNJ",
    "AAPL": "MSFT",
    "MSFT": "AAPL",
    "AMZN": "COST",
    "COST": "AMZN",
    "HD": "COST",
    "AVGO": "ORCL",
    "ORCL": "AVGO",
    "LLY": "JNJ",
    "PG": "JNJ",
    "TSLA": "AMD",
    "JPM": "V",
    "XOM": "JPM",  # energy ↔ financials soft relative (both in us20)
}


class PairDistanceModel(QuantModel):
    """Long-only residual mean-reversion vs a fixed peer ticker."""

    investment_approach = "long_only"
    horizon_days = 20

    def __init__(
        self,
        *,
        lookback_days: int = 20,
        min_bars: int = 15,
        tilt: float = 0.5,
        scale: float = 0.10,
        peers: dict[str, str] | None = None,
        halflife_days: float | None = None,
    ) -> None:
        if not 0.0 <= tilt <= 1.0:
            raise ValueError("tilt must be in [0, 1]")
        if scale <= 0:
            raise ValueError("scale must be positive")
        if halflife_days is not None and halflife_days <= 0:
            raise ValueError("halflife_days must be positive when set")
        self._lookback_days = lookback_days
        self._min_bars = min_bars
        self._tilt = tilt
        self._scale = scale
        self._peers = dict(peers) if peers is not None else dict(_DEFAULT_PEERS)
        self._halflife_days = halflife_days

    @property
    def name(self) -> str:
        return "pair_distance"

    def _return(self, ticker: str, date: str, data_client: DataClient) -> tuple[float | None, int]:
        start = (date_cls.fromisoformat(date) - timedelta(days=self._lookback_days * 3)).isoformat()
        bars = [b for b in data_client.get_prices(ticker, start, date) if b.time[:10] <= date]
        if len(bars) < self._min_bars:
            return None, len(bars)
        window = bars[-self._lookback_days :]
        ret = ResidualMomentumModel._window_return(
            [b.close for b in window], halflife_days=self._halflife_days
        )
        if ret is None:
            return None, len(window)
        return ret, len(window)

    def predict(self, ticker: str, date: str, data_client: DataClient) -> Signal:
        peer = self._peers.get(ticker)
        if peer is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "no_peer"},
            )
        own, bars = self._return(ticker, date, data_client)
        if own is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "insufficient_bars", "peer": peer},
            )
        peer_ret, _ = self._return(peer, date, data_client)
        if peer_ret is None:
            return Signal(
                model_name=self.name,
                ticker=ticker,
                date=date,
                value=0.0,
                metadata={"abstained": True, "reason": "peer_insufficient", "peer": peer},
            )
        residual = own - peer_ret
        hard = 0.0 if residual >= 0.0 else min(1.0, (-residual) / self._scale)
        conviction = (1.0 - self._tilt) + self._tilt * hard
        return Signal(
            model_name=self.name,
            ticker=ticker,
            date=date,
            value=float(conviction),
            metadata={
                "peer": peer,
                "ticker_return": own,
                "peer_return": peer_ret,
                "residual": residual,
                "hard": hard,
                "tilt": self._tilt,
                "halflife_days": self._halflife_days,
                "bars": bars,
            },
        )
