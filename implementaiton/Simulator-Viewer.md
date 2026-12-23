# Simulator and viewer

This describes the milestone 1 grid viewer. For the planned map-based viewer, see [Map-Viewer.md](Map-Viewer.md).

Use Python's World and Simulator for the simulation state and logic, with a FastAPI API for requests from a TypeScript/React browser viewer. The viewer renders the current world and relevant information such as the turn count. When the user clicks Step, the viewer requests one turn; the API calls the simulator and returns the updated state for the viewer to display.

Start with a local viewer and one simulation. The viewer redraws after each completed turn. Follow single-step controls with Run at a modifiable interval (0.5 seconds by default) and Pause.

For now, each truck chooses one action or takes no action per turn, then fire spreads. The viewer displays the resulting state from the simulator. Movement and suppression are separate actions, so each can be seen in its own turn.

The simulator checks the world's live fire count and stops advancing when it reaches zero. The API returns a completion status with the world state; the viewer stops automatic Run and disables Step and Run. The API stays available for future reset, new world, or previous-state features.

## Future ideas
- #idea Options picker menu for picking some of the starting values that are modifiable such as fire spread probability, number of trucks, size of grid, fire percentage stuff, etc.

- #idea For sharing with multiple people, isolated instances for each person may make sense. There isn't currently a clear vision for multiple people watching the same simulation at the same time, though it might be relevant later.

- #idea Saving and sharing a simulation is a longer-term question. Perhaps save the initial state and the moves or world changes at each turn, then let a viewer or media player replay them, rather than saving every state. Random fire spread and other changes must also be captured or reproducible for the replay to match.
