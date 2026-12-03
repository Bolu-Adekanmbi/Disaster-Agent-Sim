# Fixes and issues to think through

## Truck collisions in the same turn

- Moves are intended to happen in parallel, and one cell cannot have overlapping trucks. For now, process the array of moves sequentially, looking up each object and updating it. This can make the result depend on the order of the moves. Think through how collisions should be handled when trucks move in the same turn, including two trucks trying to enter the same cell or move into each other's cells.

- The order in which the agent returns the moves could matter. In an LLM context, the returned moves array could account for the order we want things to happen. In the random placeholder there isn't a particular strategy, so the order matters but shouldn't particularly matter for random movement. It is still important to think about for pathfinding algorithms and other strategies where the order in which moves happen could change things.
