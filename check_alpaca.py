import os

from alpaca.trading.client import TradingClient
from dotenv import load_dotenv


def main():
    load_dotenv()
    key = os.getenv("APCA_API_KEY_ID")
    secret = os.getenv("APCA_API_SECRET_KEY")
    if not key or not secret:
        raise SystemExit("Missing Alpaca paper trading credentials.")

    try:
        TradingClient(key, secret, paper=True).get_account()
    except Exception:
        raise SystemExit("Connection failed. Check your credentials and network.") from None
    print("Connected to Alpaca Paper Trading.")


if __name__ == "__main__":
    main()
