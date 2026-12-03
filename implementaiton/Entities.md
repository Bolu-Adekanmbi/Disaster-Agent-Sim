# Entities and agents

The agent is the reasoning that controls and disseminates ideas and strategies to truck entities. The current wildfire grid represents trucks as `T`; truck movement and suppression still need to be implemented.

For the current work, make each truck its own entity object, with an ID, location, and information about the cell underneath it. IDs for randomly generated trucks follow `truck-1`, `truck-2`, and so on, so that lookup works. When reading a CSV, read the grid row by row and assign IDs one at a time in the same format. Keep a collection so we know where all trucks are without looping through the grid each time. The grid also shows where the `T`s are. Keep the entity locations and grid aligned so they don't disagree. The moveset could describe the movement or action for an entity, while the world checks that the resulting state is valid.

This way, when we pass along the collection of entities to an agent or strategy, we don't have to go back to the grid and play matchmaker between which truck is where. The grid itself also shows where the `T`s are, so the viewer, fire spread, and world checks can see the world and entities together. Both representations have the location and need to stay synced.

Each truck stores information about the cell it is currently on. When it moves, the world restores that cell, stores what is underneath the new location, and updates the truck and grid together. For example, a burned cell is restored to `x` when the truck leaves, rather than being reset to an empty space `" "` and forgetting that it was burned.

This avoids storing another copy of the entire grid just for information about a handful of occupied cells. For example, with 10,000 cells and 40 trucks, an extra grid would duplicate the other 9,960 cells. The trucks are being instantiated anyway, so a small field for what's below each truck should be manageable. Different cell types can be stored under the entity as the world becomes more complex.

The agent and eventual strategy need information about the world and the entities they control so they can decide the moves for each one. The immediate focus is truck movement and suppression, with the later dispatch strategy in mind.

Each move can include a subject ID for the entity that performs it. This lets the agent return an array of moves without separate move and ID pairings, and makes it possible to reference entities by ID when moves eventually come from an LLM strategy or custom architecture. Keep the entity collection keyed by ID for quick lookup, so the world can find the specific object when it applies a move.

For now, `world.update(moves)` can process the array sequentially: look up the object for each move, then validate and apply it. One cell cannot have overlapping trucks. Sequential processing can make the outcome depend on the order of the moves; the question of moves happening in parallel is noted in [Fixes.md](Fixes.md).

## Future ideas

- #idea The terrain of the truck's current cell could be accessible to the entity and agent, allowing terrain and entity interactions such as damaged areas affecting traversal time based on the entity's speed.
- #idea Each agent may eventually control particular entities, pass control between agents, share control, and go back and forth on ideas. Agents will need information about the entities available to them.
- #idea A future world representation could use an orthogonal linked list, where each node represents a location and objects move between grid cell nodes. There is no concrete reason to switch now; consider whether it is necessary and the challenges for larger worlds, including memory and the number of nodes.
