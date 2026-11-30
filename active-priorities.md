# Active priorities

Real focus:

1. Focus on getting fire spread working (turn based)

Simple fire spread rule: at each turn there is some chance that one adjacent cell (maybe take in an arg for the probability of next cell spread) (non-deterministic can be bottom, left, right, top, etc.) will catch fire. Make the random generator be seeded for reproducibility.

Border cells cannot catch fire

spreads one turn at a time

2. Give truck movements and suppression tacticts

At the start of the simulation, the generated fire does not move, the trucks have a turn first (one movement/supression if near a fire, if not just one movement), then the fire spreads, then this process repeats.

Places that have caught fire will be marked as burned x, can't catch fire again

Trucks can move to adjacent cells that are empty or have been burned and put out "x"

Include the moveset "suppress" with target cell coordinate, if the target cell is on fire, it will be put out and marked as burned x, if not, nothing happens. 

3. Incorporate a simple dispatch strategy -> nearest fire cell

(still not sure about the strategy json or a function or whatever, especially given the LLM reasoning aspect for the future) either way the very first version that will be passed to agent in regards to the wildfire situation will be to find the nearest fire cell using A*, once we are beside the nearest fire cell we supress it, we don't go on top of the fire, we go beside then surpress it. Minimizing horizontal spread, so rather than continuining horizontally when given the choice we try and keep the fire to a line by cutting it off vertically, as much as we can in that theoretical line. A very simple strategy.

4. Some way of indicating simulation complete (turn can stop) + metrics tracking

track cells (area) burned in the world, number of turns the world has gone through (turns represent a unit of time), (I will add more metrics later for agents to reason with and find the optimal strategy for)

5. Some way of viewing changes <- maybe a small GUI or html showcasing how it spreads/changes

6. CSV Loading world needs to be fixed so taking the config in the scene file needs to be fixed.
