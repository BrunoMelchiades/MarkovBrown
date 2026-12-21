
from datetime import datetime, timezone

from markovbrown.data.models import Candle, OHLCVSeries
from markovbrown.data.conversion import candles_to_dataframe


def test_candles_to_dataframe():
    candle = Candle(
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        open=100.0,
        high=110.0,
        low=95.0,
        close=105.0,
        volume=12.5,
    )

    series = OHLCVSeries(
        exchange="okx",
        symbol="BTC/USDT:USDT",
        timeframe="1m",
        candles=(candle,),
    )

    dataframe = candles_to_dataframe(series)

    assert list(dataframe.columns) == [
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

    assert dataframe.index.name == "timestamp"
    assert dataframe.iloc[0]["close"] == 105.0
    assert dataframe.iloc[0]["volume"] == 12.5


def test_empty_series_returns_empty_dataframe():
    series = OHLCVSeries(
        exchange="okx",
        symbol="BTC/USDT:USDT",
        timeframe="1m",
        candles=(),
    )

    dataframe = candles_to_dataframe(series)

    assert dataframe.empty
    assert list(dataframe.columns) == [
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

print("rodou!!!   ")