# Active priorities

Real focus:

1. Some way of indicating simulation complete (turn can stop) + metrics tracking

track cells (area) burned in the world, number of turns the world has gone through (turns represent a unit of time), (I will add more metrics later for agents to reason with and find the optimal strategy for)

Come up with better metrics as well: right now we have number of turns, and area burned (really all we need for this for the viewer is just a quick calculation based on grid size, and number of cells that have been put out < is this even worth adding to the API to pass along to the world? We might not even need to see area burned on the viewer for now, it is better as an internal metric that we can then use during our agent comparisons for strategies and different reasoning implementation processes), I don't really see the need for more metrics for now though.

2. Study and really understand the A* implementation and heuristic code for `NearestFireAgent`, including our own nuances and tie-breaking decisions.

3. Work on roadmap, and overall next directions of the project
