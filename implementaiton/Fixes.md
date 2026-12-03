# Fixes and issues to think through

## Truck collisions in the same turn

- Moves are intended to happen in parallel, and one cell cannot have overlapping trucks. For now, process the array of moves sequentially, looking up each object and updating it. This can make the result depend on the order of the moves. Think through how collisions should be handled when trucks move in the same turn, including two trucks trying to enter the same cell or move into each other's cells.
