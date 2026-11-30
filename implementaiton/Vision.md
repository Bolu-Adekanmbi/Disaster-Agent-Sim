# Project vision

The broader goal is to see where one singular geospatial AI reasoning model fails in live disaster scenarios, and whether a team with the right structure, communication, MCPs, and interactions does better. How much can we push better? If we include a human in the loop for improvements and ownership, where do we incorporate that? Could this system eventually scale for testing geospatial AI as a whole, or help develop a proprietary reasoning model architecture?

Part of the broader vision is to rely less and less on LLMs and develop a new architecture with a better understanding of geospatial reasoning.

Rather than treating a disaster response situation as one holistic problem that one agent should solve, spin up multiple sub-agents to reason through different parts and paths of the problem. Have specialists, access to simulations, and a way to pool or aggregate information, then dispatch. Agents focus on different aspects of the disaster. Entities can be deployed by one agent or by the consensus of agents.

Consider modifiers that incentivize action before fully understanding the situation, because it might take agents time to come to a general consensus.

## Full and partial information

Keep both approaches possible. A fully known world is a command center situation, with full visibility through satellite imagery, drones, digital twins, or whatever information is available. In this scenario, we want agents to use the data available to find the most optimal solution at a time.

Partial knowledge represents situations where we do not have full visibility, such as an earthquake where we cannot yet see the wreckage. Agents have exposure to some degree of information, which can change as visibility or new information becomes available. This is about what information is available, not necessarily limiting each agent to a small part of the map.

An agent world simulator with entities moving around could be useful for robots and autonomous disaster response systems. The idea right now is to get agents working together to solve geospatial tasks, create situations, see strategies, and study what is ideal for geospatial AI.

## Agents and strategy

The current grid movement is an initial experiment. As the project develops, LLM agents may reason about the disaster, while other agents or components provide pathfinding, algorithms, geospatial algorithms, and on-ground simulations. The relationship between these pieces and the form of strategy still needs exploration.

## A possible wildfire scenario

Wildfire spread could be one starting disaster type or aspect, with many more to come and a longer-term goal of generalizing to larger geospatial problems. Create a map with a probability grid for how fire spreads per turn, potentially increasing over time. Agents reason each turn or choose a strategy to move a fixed number of water trucks and minimize damage. Focusing on one aspect of the fire could allow it to spread elsewhere, especially without enough personnel.

Consider population density, potential loss and damage to people and buildings, building exposure, materials, and vulnerability. Agents might not have access to the spread probabilities, but could receive vegetation indices, building types, and other typical command center data.

## Longer-term visualization and participation

Allow a user to drag a rectangle on a map and turn that area into a grid with buildings and other features. Building footprints and height data could create a generic representation, potentially shown as an open-world 2D pixel art view so people can see how things progress. Consider isometric rendering or transparency for things behind buildings.

Add people, vehicle limits, and the ability to inspect things over time. This could also be partly a game: people could try dispatching resources themselves, compare with agents, and potentially provide data about how the best performers solve the situation.
