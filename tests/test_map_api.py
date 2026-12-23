import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase

import httpx
from place_search import PlaceSearch
from viewer_api import create_app


def client(directory, search=None):
    app = create_app(scene_directory=directory, search=search or PlaceSearch(""))
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")


class MapApiTests(IsolatedAsyncioTestCase):
    async def test_restart_conflict_rename_and_replace(self):
        with TemporaryDirectory() as directory:
            bounds = {"west": -122, "south": 39, "east": -121, "north": 40}
            payload = {"name": "Paradise", "bounds": bounds}
            async with client(directory) as api:
                response = await api.post("/api/scenes", json=payload)
                self.assertEqual(response.status_code, 200)
                first = response.json()
                self.assertEqual(first["geometry"], {"type": "Polygon", "coordinates": [[
                    [-122, 39], [-121, 39], [-121, 40], [-122, 40], [-122, 39],
                ]]})
                self.assertEqual(json.loads(next(Path(directory).glob("*.geojson")).read_text()), first)

            async with client(directory) as api:
                self.assertEqual((await api.get("/api/scenes")).json(), [first])
                changed = {"name": "paradise", "bounds": {**bounds, "north": 41}}
                self.assertEqual((await api.post("/api/scenes", json=changed)).status_code, 409)
                self.assertEqual((await api.get("/api/scenes")).json(), [first])
                self.assertEqual((await api.post("/api/scenes", json={**changed, "name": "Other"})).status_code, 200)
                self.assertEqual((await api.post("/api/scenes", json={**changed, "replace": True})).status_code, 200)
                reopened = (await api.get("/api/scenes")).json()
                self.assertEqual([item["properties"]["name"] for item in reopened], ["Other", "paradise"])
                self.assertEqual(reopened[1]["bbox"], [-122, 39, -121, 41])
                self.assertEqual((await api.post("/api/scenes", json={
                    "name": "Invalid", "bounds": {**bounds, "west": -100},
                })).status_code, 422)

    async def test_search_endpoints_limits_and_failure_states(self):
        calls = []
        now = 100.0

        def provider(request):
            calls.append(request)
            query = request.url.params["q"]
            if query == "empty":
                return httpx.Response(404)
            if query == "limited":
                return httpx.Response(429, headers={"Retry-After": "2"})
            if query == "offline":
                return httpx.Response(503)
            return httpx.Response(200, json=[{"lat": "39.76", "lon": "-121.62", "display_name": "Paradise"}])

        search = PlaceSearch("mock-key", transport=httpx.MockTransport(provider), clock=lambda: now)
        async with client(Path("unused"), search) as api:
            self.assertEqual((await api.get("/api/search/status")).json(), {"configured": True})
            self.assertEqual((await api.get("/api/search", params={"q": " p a ", "mode": "autocomplete"})).json(), [])
            self.assertFalse(calls)
            response = await api.get("/api/search?q=Para&mode=autocomplete")
            self.assertEqual(response.json(), [{"lat": 39.76, "lon": -121.62, "label": "Paradise"}])
            self.assertEqual(calls[-1].url.path, "/v1/autocomplete")
            self.assertEqual((await api.get("/api/search?q=Paradise")).status_code, 200)
            self.assertEqual(calls[-1].url.path, "/v1/search")
            self.assertEqual(calls[-1].url.params["format"], "json")
            self.assertEqual((await api.get("/api/search?q=empty")).status_code, 429)
            self.assertEqual(len(calls), 2)
            now += 1
            self.assertEqual((await api.get("/api/search?q=empty")).json(), [])
            limited = await api.get("/api/search?q=limited")
            self.assertEqual((limited.status_code, limited.headers["Retry-After"]), (429, "2"))
            self.assertEqual((await api.get("/api/search?q=offline")).status_code, 429)
            now += 2
            self.assertEqual((await api.get("/api/search?q=offline")).status_code, 502)

        async with client(Path("unused")) as api:
            self.assertEqual((await api.get("/api/search/status")).json(), {"configured": False})
            self.assertEqual((await api.get("/api/search?q=Paradise")).status_code, 503)
