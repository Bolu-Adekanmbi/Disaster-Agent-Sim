# Active priorities

> (milestone 3 <- after this one): 
> Including LLM agents for the actual testing of these geospatial agents in simulated scenarios, benchmarking on average case, figuring out the best representation that allows these agents to reason about the world and perform their best, and perhaps the introduction of MCP tools on the map world to begin to make measured/informed decisions and even perform live analyses (each analysis has a time unit cost).


Real focus (milestone 2):

Raw (expanding) thoughts: The main focus for now is getting the 2D realistic map top-down view working and traversable by truck entities (no need for travel time just yet or traffic). Once the map top-down view is working, check if trucks can move around (random movement for now), then focus on fire simulation in this context and how it will look like (the use of fire hazard spread maps overlaid, or past scenarios/historical data, and maybe additional data sources as proxies for fire spread: fuel building type, aspect, wind, etc.).

1. **Build the geographic foundation for a traversable simulated world, starting with the road network.** The saved scene is a lightweight GeoJSON boundary, not the map image or the road and building data inside it. Use the boundary to retrieve geographic features from appropriate sources, then turn them into the simulated world's representation. The process of retrieving features and building the world can be developed in stages; the exact data sources, classes, and conversion details still need to be worked through.

   - **Road graph first:** Explore a directed graph with intersections and other necessary connection points as nodes, and permitted road connections as directed edges. A two-way road can have an edge in each direction; a one-way road has only the permitted direction. Allow multiple connections between nodes where appropriate. Each intersection needs a way to find its outgoing connections for traversal and pathfinding; the particular data structure remains open.
   - **Road connection information:** Consider road geometry, direction, length, and traversal time on each edge, along with other source attributes where available. For a simple initial representation, treat travel time as constant over a connection between intersections; traffic, splitting connections into finer segments, traffic lights, and more detailed road structures can come later. Trucks could move along edges, with intersections serving as decision points for the next legal road; how movement through intersections works remains to be decided.
   - **Keep representations aligned:** The road graph needs to remain aligned with the geographic vector representation and the web viewer. Explore having an edge own or reference its road geometry and attributes so the simulation, routing, and viewer can use consistent information rather than independent copies. How the world and viewer exchange state is still an open design question.
   - **Follow-on subtask — building vectors and footprints:** After the initial road graph is fleshed out, bring in building footprints as separate polygon-based objects in a building collection. This can later support queries such as which buildings are on fire, as well as fire spread and other interactions. Explore how to associate a building with an accessible road for response and suppression: consider entrances, yards, pavements, barriers, and spatial relationships. A shared border with the footprint alone may not capture access; combine a plausible access point with a position along a directed road edge where useful.
   - **Emergency response centers:** Explore identifying nearby fire stations and, if available, details such as their vehicles and water capacity. Consider showing stations during scene selection, notifying the user if none are in the scene, or offering to expand the scene so the source of the trucks is visible. The initial simulation may still use unlimited water.
   - More accurate connectivity, such as overpasses, turn restrictions, and other complex road structures, is a longer-term direction in the roadmap. A colored dual of map regions is an interesting thought experiment, but is not necessary for the initial development.

2. Build traversable world space from this map scene representation and identify nearest fire trucks or agencies near the area.

3. Figure out relative scaling/sizing of the trucks, and their placement on the traversable roads in the map simulated scene.

4. Figure out timestep of simulated world in terms of representation of 24 hours, and add a slider that shows time progression and paving the way for the real world tradeoff of time it takes for something to happen, and show things happening in chronological order.

5. Add random movement for trucks in the traversable world space (they can't go forward and backward on the same road segment that only has one direction, rather we just mean random movement at intersections and along points where they can make a decision to turn left/right/roundabout/u-turn)

6. Fire spread map (for now, existing data sources online might be fine, and if not available, historical data, if not available then proxies)

7. Overlaying the fire spread map with the world itself, and the representation on the web viewer as to how the fire is spreading and how that looks like

8. Change README appropriately to match new implementation of how world generation happens, and also look for outdated files about implementations and goals and prune the old stuff so everything is aligned with the current app implementation.

9. Later idea — infinite view and dynamic loading: Consider loading additional map chunks outside the original scene so movement and viewing feel smooth. Keep the original scene available, and explore converting and enriching neighboring chunks on demand or preloading them in stages or in parallel. For the initial experiments, showing the surrounding map without building it into traversable simulation space may be enough.

10. Later idea — scene selection refinements: Allow an existing rectangle to be moved or resized and explore other selection controls. For the initial viewer, drawing a rectangle and clearing it to start again is enough.
