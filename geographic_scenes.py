"""Provider-independent geographic rectangles and local GeoJSON storage."""
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from pydantic import BaseModel, Field, model_validator


class Bounds(BaseModel):
    west: float = Field(ge=-180, le=180)
    south: float = Field(ge=-90, le=90)
    east: float = Field(ge=-180, le=180)
    north: float = Field(ge=-90, le=90)

    @model_validator(mode="after")
    def check_area(self):
        if self.west >= self.east or self.south >= self.north:
            raise ValueError("The rectangle must have positive width and height")
        return self

    def feature(self, name):
        west, south, east, north = self.west, self.south, self.east, self.north
        return {
            "type": "Feature",
            "bbox": [west, south, east, north],
            "properties": {"name": name},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [west, south], [east, south], [east, north],
                    [west, north], [west, south],
                ]],
            },
        }


class SceneExists(Exception):
    pass


class SceneStore:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.lock = Lock()

    def list(self):
        features = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in self.directory.glob("*.geojson")
        ]
        return sorted(features, key=lambda feature: feature["properties"]["name"].casefold())

    def save(self, name, bounds, replace=False):
        feature = bounds.feature(name)
        # Scene names are labels, never filesystem paths.
        key = hashlib.sha256(name.casefold().encode("utf-8")).hexdigest()
        path = self.directory / f"{key}.geojson"
        with self.lock:
            if path.exists() and not replace:
                raise SceneExists(name)
            self.directory.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(dir=self.directory, delete=False) as temporary:
                pending = Path(temporary.name)
                try:
                    temporary.write(json.dumps(feature, ensure_ascii=False).encode("utf-8"))
                    temporary.close()
                    pending.replace(path)
                finally:
                    pending.unlink(missing_ok=True)
        return feature
