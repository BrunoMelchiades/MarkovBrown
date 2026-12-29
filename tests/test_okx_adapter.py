from datetime import UTC, datetime

import pytest

from markovbrown.config.settings import OKXSettings
from markovbrown.data.models import OHLCVSeries
from markovbrown.data.providers import MarketDataProvider
from markovbrown.exchanges.okx import OKXAdapter


class FakeExchange:

    def __init__(self, rows, error = None):
        self.rows = rows
        self.error = error

    def set_sandbox_mode(self, enabled):
        pass

    def fetch_ohlcv(self, symbol, timeframe, limit):
        if self.error is not None:
            raise self.error
        
        return self.rows    

    def close(self):
        pass


def test_okx_adapter_satisfies_market_data_provider():
    def accepts_provider(provider: MarketDataProvider) -> None:
        pass

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    accepts_provider(adapter)


def test_fetch_ohlcv_returns_empty_series(monkeypatch):
    fake_exchange = FakeExchange(rows=[])

    monkeypatch.setattr(
        "markovbrown.exchanges.okx.ccxt.okx",
        lambda config: fake_exchange,
    )

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    result = adapter.fetch_ohlcv(
        symbol="BTC/USDT:USDT",
        timeframe="1m",
        limit=100,
    )

    assert isinstance(result, OHLCVSeries)
    assert result.candles == ()


def test_fetch_ohlcv_rejects_invalid_data(monkeypatch):

    timestamp = int(
        datetime(2026, 1, 1, 10, 0, tzinfo=UTC).timestamp() * 1000
    )

    rows = [
        [timestamp, 100, 110, 95, 105, -10],
    ]

    fake_exchange = FakeExchange(rows)

    monkeypatch.setattr(
        "markovbrown.exchanges.okx.ccxt.okx",
        lambda config: fake_exchange,
    )

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    with pytest.raises(ValueError, match="Negative volume"):
        adapter.fetch_ohlcv(
            symbol="BTC/USDT:USDT",
            timeframe="1m",
            limit=100,
        )


def test_fetch_ohlcv_rejects_malformed_rows(monkeypatch):

    timestamp = int(
        datetime(2026, 1, 1, 10, 0, tzinfo=UTC).timestamp() * 1000
    )

    rows = [
        [timestamp, 100, 110, 95, 105],
    ]

    fake_exchange = FakeExchange(rows)

    monkeypatch.setattr(
        "markovbrown.exchanges.okx.ccxt.okx",
        lambda config: fake_exchange,
    )

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    with pytest.raises(ValueError, match="expected 6 values"):
        adapter.fetch_ohlcv(
            symbol="BTC/USDT:USDT",
            timeframe="1m",
            limit=100,
        )


def test_fetch_ohlcv_propagates_exchange_errors(monkeypatch):

    fake_exchange = FakeExchange(
        rows=[],
        error=RuntimeError("Exchange connection failed."),
    )

    monkeypatch.setattr(
        "markovbrown.exchanges.okx.ccxt.okx",
        lambda config: fake_exchange,
    )

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    with pytest.raises(RuntimeError, match="Exchange connection failed"):
        adapter.fetch_ohlcv(
            symbol="BTC/USDT:USDT",
            timeframe="1m",
            limit=100,
        )


def test_fetch_ohlcv_converts_and_validates_data(monkeypatch):

    timestamp_1 = int(
        datetime(2026, 1, 1, 10, 0, tzinfo=UTC).timestamp() * 1000
    )

    timestamp_2 = int(
        datetime(2026, 1, 1, 10, 1, tzinfo=UTC).timestamp() * 1000
    )

    rows = [
        [timestamp_2, 105, 110, 100, 108, 20],
        [timestamp_1, 100, 110, 95, 105, 10],
        [timestamp_1, 100, 110, 95, 105, 10],
    ]

    fake_exchange = FakeExchange(rows)

    monkeypatch.setattr(
        "markovbrown.exchanges.okx.ccxt.okx",
        lambda config: fake_exchange,
    )

    adapter = OKXAdapter(
        OKXSettings(
            api_key=None,
            secret_key=None,
            passphrase=None,
            demo=True,
        )
    )

    result = adapter.fetch_ohlcv(
        symbol="BTC/USDT:USDT",
        timeframe="1m",
        limit=100,
    )

    assert isinstance(result, OHLCVSeries)
    assert len(result.candles) == 2

    assert result.candles[0].timestamp == datetime(
        2026, 1, 1, 10, 0, tzinfo=UTC
    )

    assert result.candles[1].timestamp == datetime(
        2026, 1, 1, 10, 1, tzinfo=UTC
    )

    assert result.exchange == "okx"
    assert result.symbol == "BTC/USDT:USDT"