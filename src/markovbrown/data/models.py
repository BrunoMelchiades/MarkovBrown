from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Candle:
    """Represents a normalized OHLCV candle."""

    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass(frozen=True)
class OHLCVSeries:
    """Represents an OHLCV time series with source metadata."""

    exchange: str
    symbol: str
    timeframe: str
    candles: tuple[Candle, ...]