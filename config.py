import os
from dotenv import load_dotenv

load_dotenv()

AMAD_CLIENT_ID = os.getenv("AMAD_CLIENT_ID", "").strip()
AMAD_CLIENT_SECRET = os.getenv("AMAD_CLIENT_SECRET", "").strip()

ORIGINS = [x.strip().upper() for x in os.getenv("ORIGINS", "EZE,AEP").split(",") if x.strip()]
DESTINATION = os.getenv("DESTINATION", "CTG").strip().upper()
DEPARTURE_DATES = [x.strip() for x in os.getenv("DEPARTURE_DATES", "2026-01-10,2026-01-11").split(",") if x.strip()]

CURRENCY = os.getenv("CURRENCY", "USD").strip().upper()
MAX_PRICE = float(os.getenv("MAX_PRICE", "380"))
ADULTS = int(os.getenv("ADULTS", "1"))
NON_STOP = os.getenv("NON_STOP", "false").lower() == "true"
MAX_RESULTS = int(os.getenv("MAX_RESULTS", "50"))

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "").strip()

STATE_FILE = os.getenv("STATE_FILE", "state.json")


# === Email notifications (optional) ===
SMTP_HOST = os.getenv("SMTP_HOST", "").strip()
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "").strip()
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "").strip()
SMTP_FROM = os.getenv("SMTP_FROM", "").strip()
EMAIL_TO = os.getenv("EMAIL_TO", "").strip()
