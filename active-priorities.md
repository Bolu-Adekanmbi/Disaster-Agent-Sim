# Active priorities

- #TODO (priority 1) Set up the local `.env` with a LocationIQ API token and verify live place search and autocomplete.

> (milestone 3 <- after this one): 
> Including LLM agents for the actual testing of these geospatial agents in simulated scenarios, benchmarking on average case, figuring out the best representation that allows these agents to reason about the world and perform their best, and perhaps the introduction of MCP tools on the map world to begin to make measured/informed decisions and even perform live analyses (each analysis has a time unit cost).


Real focus (milestone 2):

Raw (expanding) thoughts: The main focus for now is getting the 2D realistic map top-down view working and traversable by truck entities (no need for travel time just yet or traffic). Once the map top-down view is working, check if trucks can move around (random movement for now), then focus on fire simulation in this context and how it will look like (the use of fire hazard spread maps overlaid, or past scenarios/historical data, and maybe additional data sources as proxies for fire spread: fuel building type, aspect, wind, etc.).

1. **Map viewer and saved scene boundaries.** Replace the milestone 1 grid-facing viewer with a top-down interactive map. The earlier grid viewer remains accessible through Git history; there is no need to keep a milestone-selection menu. This first step selects and saves an area of interest (a “scene”); it does not yet build a traversable simulated world.

   - Open the map centered on Paradise, California. Allow panning and zooming, and search for other places with suggestions while typing as well as explicit Search/Enter. Selecting a result centers the map on that place.
   - Let the user enter rectangle-drawing mode, drag between opposite corners, and clear the selection to draw again. Show the selected rectangle with a translucent blue fill and darker blue border so the map remains visible. Moving or resizing it can come later (see item 10).
   - After drawing, show a small, nonblocking panel with a scene-name field and Save button. Keep the map visible and usable while naming. After saving, stay on the map and leave the rectangle visible.
   - The app manages saving each named scene's geographic boundary as GeoJSON through the Python backend, in a dedicated project folder, so it survives restarts and can be reused in later experiments. A downloadable GeoJSON boundary is an optional convenience, not required for the app to manage scenes.
   - Provide a list of saved scene names. Selecting one reopens its boundary, moves and zooms the map to it, and displays the rectangle. This list contains saved scenes, not every selection ever drawn.
   - If the name already exists, tell the user and let them choose a different name or explicitly confirm replacement. Never silently overwrite or automatically add a suffix.

   **Tools and implementation direction:** Explore Leaflet for the interactive map and an OpenStreetMap-based tile provider; LocationIQ is one candidate for search and autocomplete. MapTiler is another option. These are recommendations to review, not final provider commitments; check current limits, terms, attribution, signup and key requirements before choosing. The public OSM Nominatim service prohibits autocomplete, so don't use it for suggestions. OSM's public tile service has usage rules and prohibits bulk prefetching.

   Keep the map display, place-search provider, and saved scene model modular. Store a provider-independent geographic boundary so later world-building does not depend on the map display or search provider. A change to a different map library may still require changes to the viewer interactions. The rectangle GeoJSON contains the boundary, not the roads, building shapes, or emergency facilities inside it; fetching and handling those features is a separate later step. Decide the simulator's world representation and timestep handoff when that work is in scope, rather than rewriting the simulator as part of scene selection.

2. Figure out conversion of map image to a 2D traversable simulated space with borders on roads to not what is traversable, what are buildings, etc. How do we build the world data structure out of this. Perhaps we also want to preload where the nearest fire stations are in the first place, and maybe collect some info if we have (like how many trucks they have, size/model of trucks, gallons of water they carry, although for now we might still go with the unlimited water model) so that gets loaded in and the map view gets expanded intentionally and mentioned that we want it to include a fire station, or perhaps we notify in the viewer that there is no fire station, maybe we want to show a count as the rectangle is being picked, or also in the process of picking the rectangle it shows there are none in the current selected scene, and it shows the nearest to the rectangle, and we can either manually expand the scene ourselves, or have a button called expand scene. So either between it being background loaded in or becomes a part of the primary web viewer scene, I lean towards it being a part of the primary web viewer scene since it doesn't really help us to not see where the trucks are coming from. Need to figure out the objects as well, and how to build the borders of different things as well. Maybe start with converting map view to colored dual that shows different colors for different regions. Technically speaking it should be 4 colorable since it can be represented as a planar graph! (actually using combinatorics class!)

3. Build traversable world space from this map scene representation and identify nearest fire trucks or agencies near the area.

4. Figure out relative scaling/sizing of the trucks, and their placement on the traversable roads in the map simulated scene.

5. Figure out timestep of simulated world in terms of representation of 24 hours, and add a slider that shows time progression and paving the way for the real world tradeoff of time it takes for something to happen, and show things happening in chronological order.

6. Add random movement for trucks in the traversable world space (they can't go forward and backward on the same road segment that only has one direction, rather we just mean random movement at intersections and along points where they can make a decision to turn left/right/roundabout/u-turn)

7. Fire spread map (for now, existing data sources online might be fine, and if not available, historical data, if not available then proxies)

8. Overlaying the fire spread map with the world itself, and the representation on the web viewer as to how the fire is spreading and how that looks like

9. Later idea — infinite view and dynamic loading: Consider loading additional map chunks outside the original scene so movement and viewing feel smooth. Keep the original scene available, and explore converting and enriching neighboring chunks on demand or preloading them in stages or in parallel. For the initial experiments, showing the surrounding map without building it into traversable simulation space may be enough.

10. Later idea — scene selection refinements: Allow an existing rectangle to be moved or resized and explore other selection controls. For the initial viewer, drawing a rectangle and clearing it to start again is enough.
