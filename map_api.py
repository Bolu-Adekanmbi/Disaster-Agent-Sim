"""Routes for map search and scene persistence."""
import os
from pathlib import Path
from typing import Annotated, Literal

from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, StringConstraints

from geographic_scenes import Bounds, SceneExists, SceneStore
from place_search import PlaceSearch, SearchError

ROOT = Path(__file__).resolve().parent


class SceneInput(BaseModel):
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    bounds: Bounds
    replace: bool = False


def map_routes(*, scene_directory=ROOT / "saved_scenes", search=None):
    if search is None:
        load_dotenv(ROOT / ".env")
        search = PlaceSearch(os.getenv("LOCATIONIQ_TOKEN", ""))
    scenes = SceneStore(scene_directory)
    router = APIRouter(prefix="/api")

    @router.get("/scenes")
    async def list_scenes():
        return scenes.list()

    @router.post("/scenes")
    async def save_scene(scene: SceneInput):
        try:
            return scenes.save(scene.name, scene.bounds, scene.replace)
        except SceneExists:
            raise HTTPException(409, "A scene with that name already exists.") from None

    @router.get("/search/status")
    async def search_status():
        return {"configured": search.configured}

    @router.get("/search")
    async def find_place(q: Annotated[str, Query(min_length=1, max_length=200)],
                         mode: Literal["autocomplete", "search"] = "search"):
        query = q.strip()
        if not query or (mode == "autocomplete" and len("".join(query.split())) < 3):
            return []
        try:
            return await search.find(query, mode == "autocomplete")
        except SearchError as error:
            headers = {"Retry-After": str(error.retry_after)} if error.retry_after else None
            raise HTTPException(error.status, error.message, headers=headers) from None

    return router
