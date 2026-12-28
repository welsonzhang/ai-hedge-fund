"""QualityHoldModel emits equal long-only scores for screener winners."""

from __future__ import annotations

from hedge_fund.data.models import FinancialMetrics
from hedge_fund.llm.cursor_veto import VetoDecision
from hedge_fund.signals.quality_hold import QualityHoldModel


class FakeFD:
    def __init__(self, rows):
        self._rows = rows
        self.calls: list[tuple] = []

    def get_financial_metrics(self, ticker, end_date, period="ttm", limit=10):
        self.calls.append((ticker, end_date, period, limit))
        return self._rows.get(ticker, [])


def _m(ticker: str, *, roe: float) -> FinancialMetrics:
    return FinancialMetrics(
        ticker=ticker,
        report_period="2024-12-31",
        period="annual",
        return_on_equity=roe,
        net_margin=0.1,
        earnings_per_share=1.0,
        price_to_earnings_ratio=20.0,
    )


def _client() -> FakeFD:
    return FakeFD(
        {
            "WIN": [_m("WIN", roe=0.25)],
            "TIE": [_m("TIE", roe=0.25)],
            "LOSE": [_m("LOSE", roe=0.05)],
        }
    )


def test_profile_is_long_only_quarterly_horizon():
    assert QualityHoldModel.investment_approach == "long_only"
    assert QualityHoldModel.horizon_days == 63
    assert QualityHoldModel(universe=["WIN"]).name == "quality_hold"


def test_winners_get_equal_one_losers_abstain():
    model = QualityHoldModel(universe=["WIN", "TIE", "LOSE"], top_n=2)
    data = _client()
    as_of = "2024-04-01"
    win = model.predict("WIN", as_of, data)
    tie = model.predict("TIE", as_of, data)
    lose = model.predict("LOSE", as_of, data)
    assert win.value == 1.0
    assert tie.value == 1.0
    assert not win.metadata.get("abstained")
    assert not tie.metadata.get("abstained")
    assert lose.value == 0.0
    assert lose.metadata.get("abstained") is True


def test_accepted_set_cached_by_calendar_quarter():
    model = QualityHoldModel(universe=["WIN", "TIE", "LOSE"], top_n=2)
    data = _client()
    model.predict("WIN", "2024-04-01", data)
    first_screens = len(data.calls)
    assert first_screens == 3
    model.predict("TIE", "2024-05-15", data)
    model.predict("LOSE", "2024-06-30", data)
    assert len(data.calls) == first_screens
    model.predict("WIN", "2024-07-01", data)
    assert len(data.calls) == first_screens + 3


def test_empty_universe_set_via_set_universe_screens_winners():
    model = QualityHoldModel(top_n=2)
    assert model._universe == []
    model.set_universe(["WIN", "TIE", "LOSE"])
    data = _client()
    assert model.predict("WIN", "2024-04-01", data).value == 1.0
    assert model.predict("LOSE", "2024-04-01", data).metadata.get("abstained") is True


def test_cursor_veto_off_by_default_without_env(monkeypatch):
    monkeypatch.delenv("HEDGE_FUND_QUALITY_LLM", raising=False)
    calls: list[tuple] = []

    def fake_veto(accepted, proposed, **kwargs):
        calls.append((tuple(accepted), tuple(proposed)))
        return VetoDecision((), (), None)

    monkeypatch.setattr(
        "hedge_fund.signals.quality_hold.cursor_veto_decision", fake_veto
    )
    model = QualityHoldModel(universe=["WIN", "TIE", "LOSE"], top_n=2)
    model.predict("WIN", "2024-04-01", _client())
    assert calls == []


def test_cursor_veto_env_enables_even_when_constructor_false(monkeypatch):
    monkeypatch.setenv("HEDGE_FUND_QUALITY_LLM", "CURSOR")
    calls: list[tuple] = []

    def fake_veto(accepted, proposed, **kwargs):
        calls.append((tuple(accepted), tuple(proposed)))
        return VetoDecision(("TIE",), (), None)

    monkeypatch.setattr(
        "hedge_fund.signals.quality_hold.cursor_veto_decision", fake_veto
    )
    model = QualityHoldModel(
        universe=["WIN", "TIE", "LOSE"], top_n=2, use_cursor_veto=False
    )
    data = _client()
    assert model.predict("TIE", "2024-04-01", data).value == 0.0
    assert model.predict("WIN", "2024-04-01", data).value == 1.0
    assert len(calls) == 1


def test_cursor_veto_applied_once_per_quarter(monkeypatch):
    calls: list[tuple] = []

    def fake_veto(accepted, proposed, **kwargs):
        calls.append((tuple(accepted), tuple(proposed)))
        return VetoDecision(("TIE",), (), None)

    monkeypatch.setattr(
        "hedge_fund.signals.quality_hold.cursor_veto_decision", fake_veto
    )
    model = QualityHoldModel(
        universe=["WIN", "TIE", "LOSE"], top_n=2, use_cursor_veto=True
    )
    data = _client()
    assert model.predict("TIE", "2024-04-01", data).value == 0.0
    assert model.predict("WIN", "2024-05-01", data).value == 1.0
    assert len(calls) == 1
    assert calls[0][1] == ("TIE", "WIN") or set(calls[0][1]) == {"TIE", "WIN"}
