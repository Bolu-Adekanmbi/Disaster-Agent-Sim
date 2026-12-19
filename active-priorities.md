# Active priorities

> (milestone 3 <- after this one): 
> Including LLM agents for the actual testing of these geospatial agents in simulated scenarios, benchmarking on average case, figuring out the best representation that allows these agents to reason about the world and perform their best, and perhaps the introduction of MCP tools on the map world to begin to make measured/informed decisions and even perform live analyses (each analysis has a time unit cost).


Real focus (milestone 2):

Raw (expanding) thoughts: The main focus for now is getting the 2D realistic map top-down view working and traversable by truck entities (no need for travel time just yet or traffic). Once the map top-down view is working, check if trucks can move around (random movement for now), then focus on fire simulation in this context and how it will look like (the use of fire hazard spread maps overlaid, or past scenarios/historical data, and maybe additional data sources as proxies for fire spread: fuel building type, aspect, wind, etc.).

1. Create viewer pane with the ability to type the name of a place and draw a rectangle around the scene of interest. (Need to decide on if I want to overhaul the current web viewer entirely, or put each specialization/milestone under a menu). Also need to think a lot about how the simulator will now capture information of the world, and how the world data structure will be built given the fact that we aren't dealing with a grid anymore! Also the handing off of different timesteps (one step of the world) to the web viewer will not work in this current context, or could it? (need to think more on this)

2. Figure out conversion of map image to a 2D traversable simulated space with borders on roads to not what is traversable, what are buildings, etc. How do we build the world data structure out of this. Perhaps we also want to preload where the nearest fire stations are in the first place, and maybe collect some info if we have (like how many trucks they have, size/model of trucks, gallons of water they carry, although for now we might still go with the unlimited water model) so that gets loaded in and the map view gets expanded intentionally and mentioned that we want it to include a fire station, or perhaps we notify in the viewer that there is no fire station, maybe we want to show a count as the rectangle is being picked, or also in the process of picking the rectangle it shows there are none in the current selected scene, and it shows the nearest to the rectangle, and we can either manually expand the scene ourselves, or have a button called expand scene. So either between it being background loaded in or becomes a part of the primary web viewer scene, I lean towards it being a part of the primary web viewer scene since it doesn't really help us to not see where the trucks are coming from. Also do we just download the entire chunk so that we can move around relatively freely even a bit more outside the scene without reaching borders of what map representation we downloaded (this goes along with the traversable world space accounting for areas that weren't original part of our scene, but our the background outside areas we need to download so that the experience feels smooth < #idea future dynamic loading of map data). Need to figure out the objects as well, and how to build the borders of different things as well. Maybe start with converting map view to colored dual that shows different colors for different regions. Technically speaking it should be 4 colorable since it can be represented as a planar graph! (actually using combinatorics class!)

3. Build traversable world space from this map scene representation and identify nearest fire trucks or agencies near the area.

4. Figure out relative scaling/sizing of the trucks, and their placement on the traversable roads in the map simulated scene.

5. Figure out timestep of simulated world in terms of representation of 24 hours, and add a slider that shows time progression and paving the way for the real world tradeoff of time it takes for something to happen, and show things happening in chronological order.

6. Add random movement for trucks in the traversable world space (they can't go forward and backward on the same road segment that only has one direction, rather we just mean random movement at intersections and along points where they can make a decision to turn left/right/roundabout/u-turn)

7. Fire spread map (for now, existing data sources online might be fine, and if not available, historical data, if not available then proxies)

8. Overlaying the fire spread map with the world itself, and the representation on the web viewer as to how the fire is spreading and how that looks like
