from datetime import UTC, datetime
from typing import Any, cast

import ccxt  # type: ignore[import-untyped]

from markovbrown.config.settings import OKXSettings
from markovbrown.data.models import Candle, OHLCVSeries
from markovbrown.data.validation import validate_ohlcv


class OKXAdapter:
    """Adapter responsible for communicating with the OKX exchange."""

    def __init__(self, settings: OKXSettings):
        self._exchange = ccxt.okx({
            "apiKey": settings.api_key,
            "secret": settings.secret_key,
            "password": settings.passphrase,
            "enableRateLimit": True,
            "options": {
                "defaultType": "swap",
            },
        })

        # Sandbox mode must be configured before any API request.
        if settings.demo:
            self._exchange.set_sandbox_mode(True)

    def load_markets(self) -> dict[str, Any]:
        return cast(dict[str, Any], self._exchange.load_markets())

    def fetch_ticker(self, symbol: str) -> dict[str, Any]:
        return cast(dict[str, Any], self._exchange.fetch_ticker(symbol))

    def fetch_ohlcv(
        self,
        symbol: str,
        timeframe: str = "1m",
        limit: int = 100,
    ) -> OHLCVSeries:
        """Fetch OHLCV data from OKX."""

        rows = self._exchange.fetch_ohlcv(
            symbol,
            timeframe=timeframe,
            limit=limit,
        )

        for index, row in enumerate(rows):
            if len(row) != 6:
                raise ValueError(
                    f"Invalid OHLCV row at index {index}: "
                    f"expected 6 values, got {len(row)}."
                )

        candles = tuple(
            Candle(
                timestamp=datetime.fromtimestamp(
                    row[0] / 1000,
                    tz=UTC,
                ),
                open=float(row[1]),
                high=float(row[2]),
                low=float(row[3]),
                close=float(row[4]),
                volume=float(row[5]),
            )
            for row in rows
        )

        series = OHLCVSeries(
            exchange="okx",
            symbol=symbol,
            timeframe=timeframe,
            candles=candles,
        )

        return validate_ohlcv(series)

    def close(self) -> None:
        self._exchange.close()