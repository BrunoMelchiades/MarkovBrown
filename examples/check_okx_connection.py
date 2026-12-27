from markovbrown.config.settings import OKXSettings
from markovbrown.data.conversion import candles_to_dataframe
from markovbrown.data.validation import validate_ohlcv
from markovbrown.exchanges.okx import OKXAdapter


def main():
    settings = OKXSettings.from_env()
    exchange = OKXAdapter(settings)

    try:
        symbol = "BTC/USDT:USDT"
        series = exchange.fetch_ohlcv(
            symbol,
            timeframe="1m",
            limit=10,
        )

        validated_series = validate_ohlcv(series)
        dataframe = candles_to_dataframe(validated_series)

        print("\nMarket metadata:")
        print(f"Exchange: {validated_series.exchange}")
        print(f"Symbol: {validated_series.symbol}")
        print(f"Timeframe: {validated_series.timeframe}")

        print("\nRecent OHLCV data:")
        print(dataframe)

    finally:
        exchange.close()


if __name__ == "__main__":
    main()
