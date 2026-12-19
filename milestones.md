# Project milestones

## Milestone 1 — 2D wildfire simulation

A 2D grid represents a wildfire scenario, with a randomly generated initial fire, randomly placed trucks, and fire spreading from turn to turn. Worlds can also be saved and loaded as starting configurations.

Each truck can move or suppress an adjacent fire in a turn. Suppressed fires become burned cells. The world tracks active and burned fire cells, and the simulation stops advancing when all fires have been put out.

The current agent uses an A* nearest-fire strategy, with a top-left preference for tie-breaking. It creates a ghost copy of the world to simulate each truck's action in its "head" before passing the full list of instructions to the real world. This lets later truck decisions account for earlier actions in the same turn.

The simulator and browser viewer work hand in hand through the API. The world and simulator hold the state and simulation logic; the modular viewer displays the state it is served. The viewer can step through turns or run continuously, and stops when the simulation is complete.
