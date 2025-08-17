import time
import requests
from typing import Dict, Any, Optional

AUTH_URL = "https://test.api.amadeus.com/v1/security/oauth2/token"
SEARCH_URL = "https://test.api.amadeus.com/v2/shopping/flight-offers"

class AmadeusClient:
    def __init__(self, client_id: str, client_secret: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self._token: Optional[str] = None
        self._expiry: float = 0.0

    def _get_token(self) -> str:
        now = time.time()
        if self._token and now < self._expiry - 30:
            return self._token
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        resp = requests.post(AUTH_URL, data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
        resp.raise_for_status()
        payload = resp.json()
        self._token = payload["access_token"]
        self._expiry = now + int(payload.get("expires_in", 900))
        return self._token

    def search_offers(self, origin: str, destination: str, departure_date: str, *, currency: str, max_price: float, adults: int = 1, non_stop: bool = False, max_results: int = 50) -> Dict[str, Any]:
        token = self._get_token()
        params = {
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,  # YYYY-MM-DD
            "adults": adults,
            "currencyCode": currency,
            "maxPrice": int(max_price),
            "max": max_results,
        }
        if non_stop:
            params["nonStop"] = "true"
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(SEARCH_URL, params=params, headers=headers, timeout=30)
        resp.raise_for_status()
        return resp.json()
