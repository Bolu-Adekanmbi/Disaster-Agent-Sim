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

## Local browser viewer

The viewer runs one local simulation. Python owns the world and turn state; the browser requests and displays snapshots. Step and Run advance fire spread one turn at a time. Truck actions and suppression are not implemented yet.

Requires Python 3 and Node.js 18 or newer. From the project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-viewer.txt
cd viewer
npm install
cd ..
python viewer_api.py
```

In a second terminal, run `cd viewer && npm run dev` and open the local URL printed by Vite. The API listens on `127.0.0.1:8000`; Vite forwards `/api` requests to it. The default world is generated at API startup. To view an existing CSV instead, start the API with `python viewer_api.py --world saved_worlds/test2.csv`. Restart the API to start a new simulation. Run advances after each completed request at the chosen interval (0.5 seconds by default); Pause prevents further requests, while an already requested turn may finish.

Fire spread defaults to a 0.1 chance per eligible burning cell per turn. Each successful cell ignites one randomly selected adjacent empty cell; newly ignited cells wait until the next turn. Fire remains burning, and trucks, burned cells (`x`), and other nonempty cells cannot ignite. Grid edges are valid cells.

For reproducible spread from a saved world, start the API with, for example, `python viewer_api.py --world saved_worlds/test2.csv --seed 42 --fire-spread-probability 0.1`. The probability is a number from 0 to 1. In Python, use `Simulator(seed=42, fire_spread_probability=0.1)` and call `wildfire_step()` once per turn; the probability may also be changed using `simulator.fire_spread_probability`. The seed controls spread, not random generation of the initial world.
