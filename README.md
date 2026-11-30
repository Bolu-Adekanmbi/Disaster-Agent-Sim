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

`world.save(filename)` writes the current grid as CSV under `saved_worlds` in the project directory, creating the folder if needed. The filename must end in `.csv` and cannot include a directory. Saving an existing filename overwrites it. A blank world cannot be saved. The existing CSV loader currently supports the older player-based format; loading generated truck/fire worlds is not yet supported.
