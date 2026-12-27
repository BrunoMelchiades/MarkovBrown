from datetime import UTC, datetime, timedelta, timezone

import pytest

from markovbrown.data.models import Candle, OHLCVSeries
from markovbrown.data.validation import validate_ohlcv


def make_candle(timestamp, close=105.0):
    return Candle(
        timestamp=timestamp,
        open=100.0,
        high=110.0,
        low=95.0,
        close=close,
        volume=10.0,
    )


def make_series(candles):
    return OHLCVSeries(
        exchange="okx",
        symbol="BTC/USDT:USDT",
        timeframe="1m",
        candles=tuple(candles),
    )


def test_candles_are_sorted_chronologically():
    first = make_candle(
        datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    )

    second = make_candle(
        datetime(2026, 1, 1, 10, 1, tzinfo=UTC)
    )

    result = validate_ohlcv(make_series([second, first]))

    assert result.candles[0].timestamp < result.candles[1].timestamp


def test_exact_duplicates_are_removed():
    candle = make_candle(
        datetime(2026, 1, 1, tzinfo=UTC)
    )

    result = validate_ohlcv(make_series([candle, candle]))

    assert len(result.candles) == 1


def test_conflicting_duplicates_are_rejected():
    timestamp = datetime(2026, 1, 1, tzinfo=UTC)

    first = make_candle(timestamp, close=105.0)
    second = make_candle(timestamp, close=106.0)

    with pytest.raises(ValueError, match="Conflicting candles"):
        validate_ohlcv(make_series([first, second]))


def test_negative_volume_is_rejected():
    candle = Candle(
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
        open=100.0,
        high=110.0,
        low=95.0,
        close=105.0,
        volume=-1.0,
    )

    with pytest.raises(ValueError, match="Negative volume"):
        validate_ohlcv(make_series([candle]))


def test_inconsistent_high_is_rejected():
    candle = Candle(
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
        open=100.0,
        high=103.0,
        low=95.0,
        close=105.0,
        volume=10.0,
    )

    with pytest.raises(ValueError, match="High is inconsistent"):
        validate_ohlcv(make_series([candle]))


def test_non_finite_values_are_rejected():
    candle = Candle(
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
        open=100.0,
        high=110.0,
        low=95.0,
        close=float("nan"),
        volume=10.0,
    )

    with pytest.raises(ValueError, match="Non-finite"):
        validate_ohlcv(make_series([candle]))


def test_naive_timestamps_are_rejected():
    candle = make_candle(datetime(2026, 1, 1))

    with pytest.raises(ValueError, match="timezone-aware"):
        validate_ohlcv(make_series([candle]))


def test_timestamp_have_no_timezone():
    no_timezone_timestamp = datetime(
        2026, 1, 1, 10, 0, tzinfo=None
    )

    candle = make_candle(no_timezone_timestamp)

    with pytest.raises(ValueError, match="Candle timestamps must be timezone-aware."):
        validate_ohlcv(make_series([candle]))


def test_timestamps_are_normalized_to_utc():
    local_timestamp = datetime(
        2026, 1, 1, 10, 0,
        tzinfo=timezone(timedelta(hours=-3)),
    )

    candle = make_candle(local_timestamp)

    result = validate_ohlcv(make_series([candle]))

    assert result.candles[0].timestamp.hour == 13
    assert result.candles[0].timestamp.utcoffset() == timedelta(0)