import json
import os
import urllib.error
import urllib.request

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("CHAT_ID", "").strip()
RATE_API_URL = os.environ.get("RATE_API_URL", "").strip()


def fetch_rate_data() -> dict:
    if not RATE_API_URL:
        return {"rate": None, "source": "not configured"}

    req = urllib.request.Request(
        RATE_API_URL,
        headers={"User-Agent": "SYR-Dollar-Bot/1.0"},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    if isinstance(payload, dict):
        rate = payload.get("rate")
        if rate is None and isinstance(payload.get("data"), dict):
            rate = payload["data"].get("rate")
        return {
            "rate": rate,
            "source": payload.get("source") or RATE_API_URL,
        }

    return {"rate": None, "source": RATE_API_URL}


def send_telegram_message(text: str) -> None:
    if not BOT_TOKEN or not CHAT_ID:
        print("BOT_TOKEN or CHAT_ID is missing; skipping send.")
        print(text)
        return

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    body = json.dumps({"chat_id": CHAT_ID, "text": text}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print("Telegram status:", resp.status)
    except urllib.error.URLError as exc:
        print("Telegram send error:", exc)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing in environment variables.")

    data = fetch_rate_data()
    rate_value = data.get("rate")
    rate_text = f"{rate_value}" if rate_value is not None else "unavailable"

    message = (
        "SYR/USD Exchange Rate Alert\n"
        f"Current rate: {rate_text}\n"
        f"Source: {data.get('source', 'unknown')}"
    )
    send_telegram_message(message)


if __name__ == "__main__":
    main()
