import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class OKXSettings:
    api_key: str | None
    secret_key: str | None
    passphrase: str | None
    demo: bool

    @classmethod
    def from_env(cls) -> "OKXSettings":
        load_dotenv()

        demo_value = os.getenv("OKX_DEMO", "true").lower()

        if demo_value not in {"true", "false"}:
            raise ValueError("OKX_DEMO must be 'true' or 'false'.")

        return cls(
            api_key=os.getenv("OKX_API_KEY") or None,
            secret_key=os.getenv("OKX_SECRET_KEY") or None,
            passphrase=os.getenv("OKX_PASSPHRASE") or None,
            demo=demo_value == "true",
        )