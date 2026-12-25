# Active priorities

- #TODO Explore representing the road network as a graph: intersections as nodes and road segments as connections, with direction and other travel rules where the source data provides them. Consider how to retrieve roads inside a saved scene boundary and use the graph for truck traversal and routing in the simulated world.
  - Follow-on subtask: Add building footprints as separate polygon-based objects after the initial road graph is fleshed out. Explore how to associate a building with an accessible road for future response and suppression: consider entrances, yards, pavements, and barriers, as well as spatial relationships between them. Combine a plausible access point with a position along a directed road edge where useful. A shared border with the building footprint alone may not capture access.

> (milestone 3 <- after this one): 
> Including LLM agents for the actual testing of these geospatial agents in simulated scenarios, benchmarking on average case, figuring out the best representation that allows these agents to reason about the world and perform their best, and perhaps the introduction of MCP tools on the map world to begin to make measured/informed decisions and even perform live analyses (each analysis has a time unit cost).


Real focus (milestone 2):

Raw (expanding) thoughts: The main focus for now is getting the 2D realistic map top-down view working and traversable by truck entities (no need for travel time just yet or traffic). Once the map top-down view is working, check if trucks can move around (random movement for now), then focus on fire simulation in this context and how it will look like (the use of fire hazard spread maps overlaid, or past scenarios/historical data, and maybe additional data sources as proxies for fire spread: fuel building type, aspect, wind, etc.).

1. Figure out conversion of map image to a 2D traversable simulated space with borders on roads to not what is traversable, what are buildings, etc. How do we build the world data structure out of this. Perhaps we also want to preload where the nearest fire stations are in the first place, and maybe collect some info if we have (like how many trucks they have, size/model of trucks, gallons of water they carry, although for now we might still go with the unlimited water model) so that gets loaded in and the map view gets expanded intentionally and mentioned that we want it to include a fire station, or perhaps we notify in the viewer that there is no fire station, maybe we want to show a count as the rectangle is being picked, or also in the process of picking the rectangle it shows there are none in the current selected scene, and it shows the nearest to the rectangle, and we can either manually expand the scene ourselves, or have a button called expand scene. So either between it being background loaded in or becomes a part of the primary web viewer scene, I lean towards it being a part of the primary web viewer scene since it doesn't really help us to not see where the trucks are coming from. Need to figure out the objects as well, and how to build the borders of different things as well. Maybe start with converting map view to colored dual that shows different colors for different regions. Technically speaking it should be 4 colorable since it can be represented as a planar graph! (actually using combinatorics class!)

2. Build traversable world space from this map scene representation and identify nearest fire trucks or agencies near the area.

3. Figure out relative scaling/sizing of the trucks, and their placement on the traversable roads in the map simulated scene.

4. Figure out timestep of simulated world in terms of representation of 24 hours, and add a slider that shows time progression and paving the way for the real world tradeoff of time it takes for something to happen, and show things happening in chronological order.

5. Add random movement for trucks in the traversable world space (they can't go forward and backward on the same road segment that only has one direction, rather we just mean random movement at intersections and along points where they can make a decision to turn left/right/roundabout/u-turn)

6. Fire spread map (for now, existing data sources online might be fine, and if not available, historical data, if not available then proxies)

7. Overlaying the fire spread map with the world itself, and the representation on the web viewer as to how the fire is spreading and how that looks like

8. Change README appropriately to match new implementation of how world generation happens, and also look for outdated files about implementations and goals and prune the old stuff so everything is aligned with the current app implementation.

9. Later idea — infinite view and dynamic loading: Consider loading additional map chunks outside the original scene so movement and viewing feel smooth. Keep the original scene available, and explore converting and enriching neighboring chunks on demand or preloading them in stages or in parallel. For the initial experiments, showing the surrounding map without building it into traversable simulation space may be enough.

10. Later idea — scene selection refinements: Allow an existing rectangle to be moved or resized and explore other selection controls. For the initial viewer, drawing a rectangle and clearing it to start again is enough.
