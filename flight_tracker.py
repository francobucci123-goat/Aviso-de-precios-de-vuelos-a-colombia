import json
from typing import List, Dict, Any, Tuple
from amadeus_client import AmadeusClient

def parse_offers(api_json: Dict[str, Any]) -> List[Dict[str, Any]]:
    offers = []
    for offer in api_json.get("data", []):
        price_total = float(offer["price"]["total"])
        currency = offer["price"]["currency"]
        itineraries = offer.get("itineraries", [])
        # For one-way, expect a single itinerary
        if not itineraries:
            continue
        it = itineraries[0]
        segments = it.get("segments", [])
        if not segments:
            continue
        first_seg = segments[0]
        last_seg = segments[-1]

        departure = first_seg["departure"]
        arrival = last_seg["arrival"]
        carriers = []
        for seg in segments:
            carrier_code = seg["carrierCode"]
            carriers.append(carrier_code)

        # duration like 'PT7H15M'
        duration = it.get("duration", "")
        stops = max(0, len(segments) - 1)
        offers.append({
            "price": price_total,
            "currency": currency,
            "departure": departure,
            "arrival": arrival,
            "segments": segments,
            "carriers": carriers,
            "stops": stops,
            "duration": duration,
        })
    # sort by price asc
    offers.sort(key=lambda x: x["price"])
    return offers

def best_n(offers: List[Dict[str, Any]], n: int = 10) -> List[Dict[str, Any]]:
    return offers[:n]

def min_price(offers: List[Dict[str, Any]]) -> float:
    return offers[0]["price"] if offers else float("inf")

def pretty_offer_line(o: Dict[str, Any]) -> str:
    dep_dt = o["departure"]["at"]
    arr_dt = o["arrival"]["at"]
    from_airport = o["departure"]["iataCode"]
    to_airport = o["arrival"]["iataCode"]
    stops = o["stops"]
    carriers = "-".join(o["carriers"])
    duration = o["duration"].replace("PT","").lower()
    return f"• {from_airport}→{to_airport} {dep_dt} → {arr_dt} | {carriers} | {'directo' if stops==0 else f'{stops} escala(s)'} | {duration} | {o['currency']} {o['price']:.2f}"

def should_notify(state: Dict[str, Any], key: Tuple[str, str], new_min: float) -> bool:
    # Notify if we haven't notified yet or if there's a new lower price
    prev = state.get(key[0], {}).get(key[1])
    return prev is None or new_min < prev

def update_state(state: Dict[str, Any], key: Tuple[str, str], new_min: float) -> Dict[str, Any]:
    origins = state.setdefault(key[0], {})
    origins[key[1]] = new_min
    return state
