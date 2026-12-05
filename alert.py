import os

import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_alert(message: str) -> bool:
    """Send a Telegram message. Returns True on success, False otherwise.

    Never raises: a Telegram problem must not stop the price from being
    recorded. Failures are logged so they do not pass unnoticed.
    """
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("Telegram is not configured (TELEGRAM_TOKEN / TELEGRAM_CHAT_ID); skipping alert")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    try:
        response = requests.post(
            url,
            data={"chat_id": TELEGRAM_CHAT_ID, "text": message},
            timeout=10,
        )
        response.raise_for_status()
        return True
    except requests.RequestException as error:
        print(f"Telegram send failed: {error}")
        return False
