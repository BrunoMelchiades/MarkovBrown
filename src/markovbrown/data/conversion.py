import pandas as pd

from markovbrown.data.models import OHLCVSeries


def candles_to_dataframe(series: OHLCVSeries) -> pd.DataFrame:
    """Convert an OHLCV series into a Pandas DataFrame."""

    rows = [
        {
            "timestamp": candle.timestamp,
            "open": candle.open,
            "high": candle.high,
            "low": candle.low,
            "close": candle.close,
            "volume": candle.volume,
        }
        for candle in series.candles
    ]

    dataframe = pd.DataFrame(
        rows,
        columns=[
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )

    dataframe = dataframe.set_index("timestamp")

    return dataframe