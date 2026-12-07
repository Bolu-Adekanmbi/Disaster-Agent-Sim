# Project roadmap

This is how I currently expect the project to develop over months to a year or multiple years as I hit different milestones. The order and timing can change as things happen and new ideas arise.

## Current priorities

- Finish the metrics system and fully understand the A* algorithm and heuristics currently in place.
- Introduce very simplistic obstacles, starting with random generation, so we can build things more sequentially. Explore how agents navigate an obstacle course and play around a bit with agent architectures while the reasoning is still mostly algorithmic.

## Build out the 2D world

- Spend more time on the physical world representation in a simple 2D grid before moving into physics simulations and other complexities.
- Start looking at fire spread beyond a random probability, including physical equations and possible fire source or hazard map grids. Consider terrain, building types, and other information that could affect spread and damage.
- Work with these ideas in the 2D grid and see which approaches perform well before scaling up toward real-world maps, obstacles, and fire hazard values.
- Explore agent architecture and reasoning in a geospatial context using the simplified representation. Try LLMs and let agents call algorithmic or GeoAI models as toolboxes, potentially through an MCP-style interface, to act on a natural language request.

## Ground the simulation in the real world

- Figure out how to collect information from the 3D world and simplify it into the 2D grid. Perhaps use OpenStreetMap, draw over an area, and turn it into the current 2D overlay layout.
- Add more information and move beyond regular blocks: proper shapes, things occupying multiple grid cells, and art representations. Explore an isometric, pixel art, or eventually 3D representation.
- Explore physical fire simulation and other disasters, including whether multiple disasters can be combined.

## Longer-term directions

- Let people test the simulation, try their own strategies, create their own worlds, and see how things happen.
- Explore an agent fleet or swarm working on different parts of a problem. Compare one agent trying to solve everything with multiple agents working hand in hand, and potentially have fleets explore simulated worlds and present the best five or ten scenarios.
- Explore live simulations and digital twins, where new information arrives while an agent is working. An agent could monitor a live feed, find the best representation for new information, and use it to update the current strategy.
- Explore ways to convert new information into the representation used by the simulation, and add a dashboard for live information and results.
- Explore fire interacting with vehicles and other things in the area, source maps, live feeds, and how these fit into richer world and disaster representations.
