import math
from datetime import UTC, datetime

from markovbrown.data.models import Candle, OHLCVSeries


unique_candles: dict[datetime, Candle] = {}


def validate_ohlcv(series: OHLCVSeries) -> OHLCVSeries:
    """
    Validate and normalize an OHLCV series.

    - Normalize timestamps to UTC.
    - Sort candles chronologically.
    - Remove exact duplicate candles.
    - Reject conflicting duplicate timestamps.
    - Reject invalid OHLCV values.
    """

    if not series.exchange.strip():
        raise ValueError("Exchange cannot be empty.")

    if not series.symbol.strip():
        raise ValueError("Symbol cannot be empty.")

    if not series.timeframe.strip():
        raise ValueError("Timeframe cannot be empty.")

    normalized_candles = []

    for candle in series.candles:
        if ((candle.timestamp.tzinfo is None) or (candle.timestamp.utcoffset() is not None)):
            raise ValueError(
                "Candle timestamps must be timezone-aware."
            )

        timestamp = candle.timestamp.astimezone(UTC)

        values = (
            candle.open,
            candle.high,
            candle.low,
            candle.close,
            candle.volume,
        )

        if not all(math.isfinite(value) for value in values):
            raise ValueError(
                f"Non-finite OHLCV value at {timestamp}."
            )

        if candle.volume < 0:
            raise ValueError(
                f"Negative volume at {timestamp}."
            )

        if candle.high < max(candle.open, candle.close):
            raise ValueError(
                f"High is inconsistent with open/close at {timestamp}."
            )

        if candle.low > min(candle.open, candle.close):
            raise ValueError(
                f"Low is inconsistent with open/close at {timestamp}."
            )

        if candle.high < candle.low:
            raise ValueError(
                f"High is lower than low at {timestamp}."
            )

        normalized_candles.append(
            Candle(
                timestamp=timestamp,
                open=candle.open,
                high=candle.high,
                low=candle.low,
                close=candle.close,
                volume=candle.volume,
            )
        )

    normalized_candles.sort(key=lambda candle: candle.timestamp)

    unique_candles = {}

    for candle in normalized_candles:
        existing = unique_candles.get(candle.timestamp)

        if existing is None:
            unique_candles[candle.timestamp] = candle

        elif existing != candle:
            raise ValueError(
                f"Conflicting candles found at {candle.timestamp}."
            )

    return OHLCVSeries(
        exchange=series.exchange,
        symbol=series.symbol,
        timeframe=series.timeframe,
        candles=tuple(unique_candles.values()),
    )
