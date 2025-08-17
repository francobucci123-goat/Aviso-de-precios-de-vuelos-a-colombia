import os
import json
from datetime import datetime
import re

def parse_duration(iso_duration: str) -> int:
    """Convierte 'PT7H15M' en minutos (ej: 435)."""
    hours = 0
    minutes = 0
    match_h = re.search(r"(\d+)H", iso_duration)
    match_m = re.search(r"(\d+)M", iso_duration)
    if match_h:
        hours = int(match_h.group(1))
    if match_m:
        minutes = int(match_m.group(1))
    return hours * 60 + minutes

from typing import Dict, Any

from config import (
    AMAD_CLIENT_ID, AMAD_CLIENT_SECRET, ORIGINS, DESTINATION,
    DEPARTURE_DATES, CURRENCY, MAX_PRICE, ADULTS, NON_STOP, MAX_RESULTS,
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, STATE_FILE,
    SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM, EMAIL_TO
)
from amadeus_client import AmadeusClient
from notifier import TelegramNotifier, EmailNotifier
from flight_tracker import parse_offers, best_n, min_price, pretty_offer_line, should_notify, update_state

def load_state(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_state(path: str, state: Dict[str, Any]):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def main():
    if not AMAD_CLIENT_ID or not AMAD_CLIENT_SECRET:
        raise SystemExit("Configura AMAD_CLIENT_ID y AMAD_CLIENT_SECRET en tu .env")

    amadeus = AmadeusClient(AMAD_CLIENT_ID, AMAD_CLIENT_SECRET)
    notifier = TelegramNotifier(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
    email_notifier = EmailNotifier(SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD, SMTP_FROM, EMAIL_TO)
    state = load_state(STATE_FILE)

    any_found = False
    messages = []

    for origin in ORIGINS:
        for dep_date in DEPARTURE_DATES:
            # Validate date format
            try:
                datetime.strptime(dep_date, "%Y-%m-%d")
            except ValueError:
                raise SystemExit(f"Fecha inválida: {dep_date}. Usa formato YYYY-MM-DD.")
            try:
                raw = amadeus.search_offers(
                    origin=origin,
                    destination=DESTINATION,
                    departure_date=dep_date,
                    currency=CURRENCY,
                    max_price=MAX_PRICE,
                    adults=ADULTS,
                    non_stop=NON_STOP,
                    max_results=MAX_RESULTS,
                )
            except Exception as e:
                print(f"Error buscando {origin}->{DESTINATION} {dep_date}: {e}")
                continue

            offers = parse_offers(raw)
            if not offers:
                continue

            # Filter (safety) by price too, in case API returns higher
            offers = [o for o in offers if o["price"] <= MAX_PRICE]

            # Filter by max duration (12h = 720 minutes)
            offers = [o for o in offers if parse_duration(o['duration']) <= 720]

            if not offers:
                continue

            any_found = True
            minp = min_price(offers)
            key = (f"{origin}-{DESTINATION}", dep_date)

            header = f"✈️ Ofertas a {DESTINATION} ≤ {CURRENCY} {MAX_PRICE:.0f}
Origen: {origin} | Fecha: {dep_date}
Mejor precio: {CURRENCY} {minp:.2f}"
            lines = [header, ""]
            for o in best_n(offers, 10):
                lines.append(pretty_offer_line(o))

            msg = "\n".join(lines)
            messages.append(msg)

            if should_notify(state, key, minp):
                notifier.send(msg)
                email_notifier.send(msg)
                state = update_state(state, key, minp)

    save_state(STATE_FILE, state)

    if not any_found:
        print("No se encontraron ofertas bajo el umbral.")

if __name__ == "__main__":
    main()
