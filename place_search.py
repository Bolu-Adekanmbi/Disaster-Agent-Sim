"""LocationIQ adapter. The rest of the viewer uses plain place coordinates."""
from collections import deque
import math
from time import monotonic

import httpx


class SearchError(Exception):
    def __init__(self, status, message, retry_after=None):
        self.status = status
        self.message = message
        self.retry_after = retry_after


class PlaceSearch:
    def __init__(self, token, *, transport=None, clock=monotonic):
        self.token = token.strip()
        self.transport = transport
        self.clock = clock
        self.requests = deque()
        self.next_request = 0

    @property
    def configured(self):
        return bool(self.token and self.token != "your_locationiq_token")

    async def find(self, query, autocomplete):
        if not self.configured:
            raise SearchError(503, "Place search needs a LocationIQ token in the backend .env.")
        now = self.clock()
        while self.requests and now - self.requests[0] >= 86400:
            self.requests.popleft()
        available = self.next_request
        if len(self.requests) >= 2:
            available = max(available, self.requests[-2] + 1)
        if len(self.requests) >= 60:
            available = max(available, self.requests[-60] + 60)
        if len(self.requests) >= 5000:
            available = max(available, self.requests[0] + 86400)
        if now < available:
            raise SearchError(429, "Search rate limit reached. Try again shortly.", math.ceil(available - now))
        self.requests.append(now)

        url = ("https://api.locationiq.com/v1/autocomplete" if autocomplete else
               "https://us1.locationiq.com/v1/search")
        params = {"key": self.token, "q": query, "limit": 6}
        if not autocomplete:
            params["format"] = "json"
        try:
            async with httpx.AsyncClient(transport=self.transport, timeout=5) as client:
                response = await client.get(url, params=params)
            if response.status_code == 404:
                return []
            if response.status_code == 429:
                retry = response.headers.get("Retry-After", "")
                delay = max(1, int(retry)) if retry.isascii() and retry.isdecimal() else 60
                self.next_request = max(self.next_request, self.clock() + delay)
                raise SearchError(429, "LocationIQ rate limit reached. Try again later.", delay)
            if response.status_code in (401, 403):
                raise SearchError(503, "LocationIQ rejected the backend token. Check its settings.")
            response.raise_for_status()
            results = []
            for item in response.json():
                lat, lon = float(item["lat"]), float(item["lon"])
                if -90 <= lat <= 90 and -180 <= lon <= 180:
                    results.append({"label": item["display_name"], "lat": lat, "lon": lon})
            return results
        except (httpx.HTTPError, ValueError, TypeError, KeyError):
            raise SearchError(502, "Place search is temporarily unavailable.") from None
