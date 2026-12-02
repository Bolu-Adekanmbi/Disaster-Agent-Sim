# Active priorities

Real focus:

1. Focus on getting fire spread working (turn based)

Simple fire spread rule: at each turn there is some chance that one adjacent cell (maybe take in an arg for the probability of next cell spread) (non-deterministic can be bottom, left, right, top, etc.) will catch fire. Make the random generator be seeded for reproducibility.

Border cells cannot catch fire

The outermost cells are boundaries; fire and trucks are generated inside the boundary.

For now, fire keeps burning until suppressed. Each outermost fire cell has a chance to spread each turn, such as 30%; keep the probability easy to tune.

spreads one turn at a time

2. Give truck movements and suppression tacticts

At the start of the simulation, the generated fire does not move, the trucks have a turn first, then the fire spreads, then this process repeats. A truck may move once and suppress an adjacent fire in the same turn. It can also suppress an adjacent fire without moving, including when it is surrounded by fire.

Fire that has been suppressed is marked as burned `x` and cannot catch fire again.

Trucks can move to adjacent cells that are empty or have been burned and put out "x"

Include the moveset "suppress" with target cell coordinate, if the target cell is on fire, it will be put out and marked as burned x, if not, nothing happens. 

3. Incorporate a simple dispatch strategy -> nearest fire cell

(still not sure about the strategy json or a function or whatever, especially given the LLM reasoning aspect for the future) either way the very first version that will be passed to agent in regards to the wildfire situation will be to find the nearest fire cell using A*, once we are beside the nearest fire cell we supress it, we don't go on top of the fire, we go beside then surpress it. Minimizing horizontal spread, so rather than continuining horizontally when given the choice we try and keep the fire to a line by cutting it off vertically, as much as we can in that theoretical line. A very simple strategy.

Also I'm realizing that since the agents are not the truck entity themselves, but rather the reasoning that controls the truck entities, we might need a reliable way to pass the world state including the trucks placement and fire locations to the agent to then decide/make a decision. The other idea would be to have the agent make decisions for each individual truck by itself in isolation, but that wouldn't be as efficient and doesn't account for future agent structures where the agent employs higher order thinking of coordinating multiple trucks to work together for the best overall strategy (thinking longterm). And now given the fact that all the trucks also move per turn it also means that the next_move function for the agent can't just return the next move of one agent, but rather the next moves of all the trucks/entities that the agent is controlling all at once. Given that, the world.update function will need to take in a list of moves for each truck rather than just one move for one truck. The reason I think this approach of the agent giving out all the moves to be made to the world and all of that reasoning happening within the strategy paradigm/structure/approach we eventually will define is because we can then play around with strategy itself in terms of incorporating things like imaginary satellite imagery, weather conditions, and other factors that would affect a real disaster scenario and have all of that, and whatever dynamic LLM approach, or custom reasoning model, or Jev like decision/discriminative based models that we can try out, and ultimately all that will be returned will just be the list of moves that each truck needs to make, which can also be scaleable for if we eventually add more entity types and world interactions/approaches. The main idea being that we abstract the decision-logic all to our "strategy" and the agent just returns the next-move based on the strategy, and behind the strategy we can then play freely around with different approaches to geospatial reasoning, and seeing which performs best.

4. Some way of indicating simulation complete (turn can stop) + metrics tracking

track cells (area) burned in the world, number of turns the world has gone through (turns represent a unit of time), (I will add more metrics later for agents to reason with and find the optimal strategy for)

5. Browser viewer for seeing how the world spreads and changes. Display the current state and redraw after each completed turn; the world and simulator hold the actual logic.

Start with one-step/turn increments. Immediately after that, add a run function that shows each step at 0.5 second intervals by default, with a modifiable interval, and a pause button.

