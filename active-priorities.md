# Active priorities

Real focus:

1. Some way of indicating simulation complete (turn can stop) + metrics tracking

The world tracks `cells_on_fire` for live fire and `cells_burned` for cells that have been put out. Initialize the counts when a world is generated or loaded, then increment or decrement them when cells change rather than scanning the grid every step. Track the world size as general world information; a burned portion can be calculated from it when needed. Number of turns represents a unit of time.

The simulator checks the number of cells on fire and stops advancing when it reaches zero. The API returns the completion state to the viewer, which stops automatic Run and disables Step and Run. The API remains available. Burned area is an internal metric for comparing strategies and reasoning implementations; it does not need to be displayed in the viewer for now. More metrics can be added later.

2. Study and really understand the A* implementation and heuristic code for `NearestFireAgent`, including our own nuances and tie-breaking decisions.

3. Work on roadmap, and overall next directions of the project
