# Project roadmap

This is my current view of how the project could progress over months or years. The order and scope can change as I learn, finish milestones, and find more interesting subproblems. This is the overall trajectory, not a commitment to a specific milestone 2; I will choose its scope separately in `active-priorities.md`.

## Vision: reasoning through a live disaster

I want to explore how geospatial reasoning systems can help respond to disasters as situations develop: observe a changing world, use available information and tools, make dispatch decisions, and adjust as new information arrives. The aim is to reduce the delay between understanding a situation, choosing a strategy, and sending responders, and to make the response as quick and effective as possible.

A central question is where a single reasoning model fails and whether different agent architectures, specialist agents, communication, simulation, and human involvement can improve the outcome. LLMs, other reasoning models, mathematical algorithms, geospatial models, and tools exposed through MCP-style interfaces can all have a role. Longer term, I want to explore architectures with a better understanding of geospatial reasoning and potentially less reliance on LLMs.

My working thesis is that getting better at reasoning in a live, changing context may also help with longer-term geospatial planning. That is something to investigate, not an established result. The focus on decisions during an evolving incident may also distinguish this work from systems primarily used to answer geospatial questions or prepare analyses.

## Starting point and why the direction is changing

Milestone 1 established a simple 2D grid with fire spread, trucks, a nearest-fire A* strategy, and a browser viewer. It demonstrates the simulation loop, but an empty grid with simple movement does not yet tell me much about geospatial reasoning or agent architectures. Roads, buildings, obstacles, travel times, and other real-world context are missing.

I could give existing models a textual, visual, JSON, or other representation of this world and compare repeated runs, but the representation may not suit each model and the world itself may be too simple to support meaningful research conclusions. Even a more suitable input format would not by itself make the scenario representative. I want to find the level of realism at which experiments begin to teach me something useful, without requiring a perfect physical or 3D simulation.

## Move toward a 2D map-based world

The current direction is to move from the simple CSV/grid world toward a top-down map of a small real area, closer to the perspective available in a disaster response command center. Keep the representation and display simple while making the spatial context useful. Simplistic blocks, obstacles, and road networks could be intermediary steps if they help, but the aim is to ground the world in an actual map rather than spend a long time improving an abstract obstacle course.

- Explore selecting an area and bringing in roads, building footprints, and other features from OpenStreetMap or other available sources. Image segmentation is another possible way to derive features. Decide how to represent and update this information in the simulation.
- Work out how trucks and other entities occupy and move through the map, what counts as a road or obstacle, where they can stop, and how to connect an incident or building to a reachable location. A truck may span many pixels or cells; the current one-entity-per-grid-cell assumptions and CSV format need not remain the main representation.
- Explore road-network routing and travel times, including how existing algorithms such as A* apply. A graph, a derived grid, or another representation might serve a routing algorithm even if the displayed world is a map. This is a subproblem in its own right.
- Start simply, potentially without traffic, then explore road closures, blocks, traffic networks, historical traffic, slope, vehicle speed, and other travel constraints. Later, different types of responders and entities could have different capabilities.
- Display moving trucks and the incident on the map; simple icons and perhaps water animations can make the loop understandable. Better visual presentation is useful, but it does not need to drive the first map implementation.

A useful early prototype could place trucks and a simple evolving fire on a real map, route them along roads, and revise a dispatch decision when an event changes. The exact scope and sequence remain open for milestone planning.

## Ground the disaster and its context

Once there is a map representation, add relevant data as layers and use them to inform the simulation and the agent's decisions. These are individual subproblems, and do not all need to be solved before experimenting with the decision loop.

- Explore terrain, aspect, wind, vegetation and fuel, fire sources, hazard or susceptibility maps, and dynamic probability grids. Consider existing literature and models, and how these factors affect fire spread and damage beyond the current random probability.
- Add building exposure, type, materials, population, vulnerability, and potential damage to people and property where useful data exists. Raster layers, vulnerability maps, and other sources can be overlaid on the 2D map; explore how to collect, generate, and translate them into a form the simulation and agents can use.
- Explore fuel consumption and fires burning out, different suppression methods and vehicles, water limits, suppression lines or temporary barriers, and how fire interacts with buildings, vehicles, and other features. Consider different times for travel and suppression, stations, and a simulated clock.
- Investigate historical incidents and recorded disaster development as a way to construct or ground scenarios. Determine how recorded developments should interact with simulated interventions: a replay of what happened may not describe what would have happened after a different response.
- Eventually explore other disaster types, including floods or earthquakes, and potentially multiple interacting disasters. The representation of the world and the disaster may need to be separated as these evolve.

The goal is a useful and increasingly grounded decision environment, not necessarily a perfect one-to-one physical simulation. A real map alone does not validate outcomes: early results need to be understood in terms of the fire, travel, and other assumptions used.

## Experiment with reasoning and response

The approach I am leaning toward is a live loop: an agent observes the world, chooses actions, receives the updated state, and adapts. This resembles how disaster teams respond to developing conditions. Planning and lookahead can still be useful within that loop; another open question is whether a model should produce an algorithm or strategy to run, make decisions at each update, plan multiple actions ahead, or combine these approaches.

- Define what information an agent receives and how: text, structured data, map imagery, or combinations. Explore established geospatial representations and model-specific interfaces rather than assuming one format is best.
- Compare simple algorithmic baselines with existing general-purpose and geospatial models, open-source models, and custom architectures. Models could use routing, geospatial analysis, simulation, and other algorithms as tools, potentially through MCP-style interfaces. Early tests can exercise the interface and loop; stronger claims depend on the scenarios and evaluation being sufficiently grounded.
- Compare a single agent handling the whole incident with specialists that work on different parts, exchange information, pool their findings, or reach a consensus before dispatching. Consider the time taken to reach consensus and the incentive to act before the situation is fully understood. Agents might share or transfer control of entities, or explore possible scenarios and present the best options.
- Test full visibility alongside partial information that changes over time. For example, an agent might receive building and vegetation data without seeing the simulator's spread probabilities, then update its strategy as observations arrive. Explore how new information is converted into the simulation's representation, and whether another agent can help assimilate it.
- Compare response strategies such as nearest fire, protecting exposed areas, and containing the outer edge rather than chasing behind the fire. Consider fixed resources and tradeoffs between locations, people, buildings, time, and damage.
- Decide where a human should be involved for oversight, improvements, and ownership. People might also dispatch resources themselves and compare their decisions with agents.

Build repeatable experiments around shared starting scenarios, controlled or recorded randomness, and multiple runs where needed. Compare time to respond or contain the incident, affected area, damage, resource use, and success or failure as appropriate to the scenario. Investigate how results vary across different worlds and assumptions rather than treating one run as proof. Replaying or branching from a decision point could eventually help identify which choices mattered most.

## Longer-term development

- Explore splitting road connections between intersections into smaller segments so localized traffic, roadblocks, and changing conditions can affect different parts of a road. Initially, consider a constant traversal time for an entire directed connection.
- Explore traffic lights at intersections, including their timing and how they affect when vehicles can proceed.
- Explore more accurate road structures and connectivity, including overpasses, roads crossing at different elevations, and turn restrictions. Start with a simpler representation and revisit these complexities as the simulation develops.

- Explore live data feeds and digital twins: monitor incoming information, map it into the current representation, update the situation and strategy, and present information and results in a dashboard.
- Let people create and save scenarios, restart or replay simulations, test their own strategies, and share results. Recorded actions and stochastic changes would need to be captured or reproducible for faithful replay. Consider isolated simulations for different users.
- After the map-based reasoning and experiments are developed, improve presentation and playability: explore pixel art, isometric or 3D views (super helpful link: https://wiki.openstreetmap.org/wiki/3D), extruded buildings, richer shapes, water and fire animation, and eventually more detailed physical interactions. These can help communicate and explore the work without being prerequisites for the core reasoning experiments.
- Investigate whether the test bed can support broader geospatial AI evaluation or the development of a new reasoning architecture, and whether approaches that perform well in live situations transfer to longer-term planning.
