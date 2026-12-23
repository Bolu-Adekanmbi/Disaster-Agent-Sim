# Disaster-Agent-Sim
Agent Simulator for Disaster Response Simulation (Fun Side Project - things created with love)

## Random world generation

Generate an initial world without a CSV file:

```python
import random
from scene import World

world = World("Random experiment")  # No config: start with a blank grid.
world.generate_world(width=20, height=10, dispatch_vehicles=3,
                     fire_percentage=15, rng=random.Random(42))
world.print_world()
world.save("test2.csv")  # Saves to saved_worlds/test2.csv.
```

A blank world has an empty grid until `world.generate_world(...)` is called. The standalone `scene.generate_world(...)` function is also available when only a grid is needed. The generated grid is a list of rows, exactly `height` by `width`, with a space (`" "`) for empty cells, `f` for fire, and `T` for dispatch vehicles. There is no player or wall border. The fire starts at one random cell and grows into a connected area using orthogonal neighbors; this only creates the initial state, not a fire spread simulation. Fire coverage is the nearest whole number of cells (halves round up), with at least one fire cell even at 0%. Trucks occupy distinct non-fire cells, so requests without enough room raise `ValueError`. Provide a seeded `random.Random` to repeat a generated world. The existing CSV/player experiment remains separate; `test.csv` is unchanged. See [outstanding decisions and ideas](outstanding-decisions.md) for future work.

`world.save(filename)` writes the current grid as CSV under `saved_worlds` in the project directory, creating the folder if needed. The filename must end in `.csv` and cannot include a directory. Saving an existing filename overwrites it. A blank world cannot be saved. Load a saved grid with `World("Experiment", "saved_worlds/test2.csv")`.

## Local scene map

The viewer opens in Paradise, California. Pan or zoom to a location, or find it with place search. Choose **Draw rectangle**, drag across the area, then name and save the scene. **Clear selection** removes the rectangle from the map. Select a saved scene from the sidebar to show and zoom to its full boundary. If the name already exists, enter another name or select **Replace existing scene**.

The backend stores one GeoJSON Polygon feature per scene in `saved_scenes/`. This folder is local and ignored by Git. It survives app restarts and contains geographic boundaries and scene names.

Requires Python 3 and Node.js 20 or newer. From the project root:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-viewer.txt
python viewer_api.py
```

In a second terminal:

```sh
cd viewer
npm ci
npm run dev
```

Open the local URL printed by Vite. The backend listens on `127.0.0.1:8000`.

For place search, [sign up for LocationIQ](https://locationiq.com/pricing), then copy an access token from your LocationIQ dashboard. Copy `.env.example` to `.env` in the project root, set `LOCATIONIQ_TOKEN` to your token, and restart the Python backend. An environment variable set outside the file takes precedence. The real `.env` is ignored by Git. The map, drawing, and saved scenes work without a token.

Search suggestions start after three non-whitespace characters and a 300 ms pause. To change the delay, set `VITE_SEARCH_DEBOUNCE_MS` in the environment that starts Vite. Enter or **Search** submits immediately. The backend applies local limits matching the [LocationIQ free tier](https://locationiq.com/pricing). Provider quotas also apply if the token is shared. The map uses [public OpenStreetMap tiles](https://operations.osmfoundation.org/policies/tiles/) for the current viewport with browser caching. Saving a boundary does not download tiles.

Run the Python suite with `make test PYTHON=.venv/bin/python`. From `viewer/`, run `npm run build` and `npx playwright install chromium` followed by `npx playwright test`. Browser tests intercept tile and API requests. Python API tests use temporary storage and mocked LocationIQ responses.
