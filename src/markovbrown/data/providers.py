from typing import Protocol

from markovbrown.data.models import OHLCVSeries


class MarketDataProvider(Protocol):
    """Protocol for exchange-independent market data access."""

    def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = "1m",
        limit: int = 100,
    ) -> OHLCVSeries:
        ...