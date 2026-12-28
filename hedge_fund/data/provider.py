"""Pick the active market-data provider for the engine."""

from __future__ import annotations

import os

from hedge_fund.data.cached import CachedDataClient
from hedge_fund.data.client import CallMeter, FDClient, has_data_credential as has_fd_credential
from hedge_fund.data.futu_client import (
    FutuClient,
    FutuClientError,
    PROVIDER_ENV,
    futu_provider_selected,
    has_futu_opend,
)


def has_data_credential() -> bool:
    """True when the selected provider can serve a run."""
    if futu_provider_selected():
        return has_futu_opend()
    return has_fd_credential()


def make_raw_client(*, meter: CallMeter | None = None):
    """Construct the uncached provider client (use as a context manager)."""
    if futu_provider_selected():
        return FutuClient(meter=meter)
    return FDClient(meter=meter)


def make_data_client(*, meter: CallMeter | None = None, live: bool = False) -> tuple:
    """Return ``(raw_cm, cached)`` — caller must enter ``raw_cm``.

    Prefer::

        meter = CallMeter()
        with make_raw_client(meter=meter) as raw:
            data = CachedDataClient(raw, live=live)
            ...
    """
    raw = make_raw_client(meter=meter)
    return raw, CachedDataClient


def provider_name() -> str:
    return "futu" if futu_provider_selected() else "financial-datasets"


__all__ = [
    "FutuClient",
    "FutuClientError",
    "PROVIDER_ENV",
    "futu_provider_selected",
    "has_data_credential",
    "has_futu_opend",
    "make_raw_client",
    "make_data_client",
    "provider_name",
]
