# Strategy and reasoning

## Random choice

For now, use a placeholder strategy to test and see that entity movement works. Each turn, the agent returns a collection of moves, with each truck trying to move in a random direction. The placeholder does not need to guarantee valid moves; the world validates and applies or rejects them. This lets us see how general movement looks per turn.

This is a temporary way to exercise movement, not a commitment to the eventual strategy approach. Recreating the random truck movement is not important for this demo. Add suppression to the random options to see the mechanic work, without making it a targeted approach to stop the fire. The fuller strategy and reasoning design is still to be decided after suppression in active priorities.

Choose movement or suppression first with a 50/50 chance, then choose one of the four movement directions or eight adjacent suppression targets at random. This is a 50/50 split of choices, not a guarantee that the chosen action is valid; the world still validates it.

## Nearest-Fire Strategy

The agent is outside the world and the current instance of time. It should understand how the entities interact and be able to simulate in its head how one entity's action affects the world, then look ahead at that state when deciding for the next entity. The goal is to train an agent that considers the actions of the entities together.

For now, each truck works towards a nearest fire without excluding cells targeted by other trucks. A truck needs to reach a traversable cell within suppression proximity of the fire, including diagonally, rather than going onto the fire or always wrapping around to the front.

The nearness we are trying to optimize for is the total number of moves, representing units of time. We want the fastest reachable fire: if one takes four moves to reach a suppression position and another takes eight, choose the four-move option, even if it looks farther away on the grid.

Use a simple top-left preference for reproducible decisions in three contexts:

1. If fires are equally reachable, choose the topmost, then leftmost fire cell.
2. If multiple cells are equally close and within suppression range of the selected fire, choose the topmost, then leftmost cell.
3. If multiple paths to the chosen cell have the same number of moves, prefer up, then left, then down, then right at the first step where the equal paths branch, and apply the same preference at later branches.

This is a simple placeholder, not intended as a long-term strategy.

For each turn, the agent takes the current world as an argument, makes a temporary independent copy as a local variable, and builds an array of actions. The agent does not need to be instantiated for one particular world; the same agent can take in different worlds in successive turns.

For each truck in order, an A* function takes the copied world and the current truck, whose `(row, column)` location provides the starting point, and returns the next action toward the nearest reachable fire. Append that action and apply it to the copied world using the regular `world.update([next_move])`, so the next truck reasons from the result. After all trucks have been considered, return the array; the simulator applies it to the main world, then fire spreads and the viewer receives the resulting state.

In the local implementation being developed, the A* logic is within `NearestFireAgent`'s `_next_action()` used by `next_moves()`. Keep it there for now and separate it into a reusable function if another agent needs it.

Using the regular world update on the copy means that, as we add ways of updating the main world, those changes can also transfer to the internal lookahead. If the internal representation were just another array, we would need a separate way to update it for each action, which could quickly get complex and messy as actions become more complex. Each truck already stores the terrain under its current cell. This ghost lookahead world must be independent of the main world, including its grid and entities, and reflect the current world at the start of each turn.

The ghost world also verifies the steps using the same rules as the real world. The trade-off is that the copied world has functionality we don't use during lookahead, but that doesn't seem like a substantial downside compared with reusing what we already have.

## Future ideas

- #idea Consider breaking ties between adjacent cells based on their relative position to the next fire. Later, consider the nearness of a chain of end positions to the next three or four fires, so the agent can look ahead at its path when making a decision.

- #idea some strategy that focuses on outer layer containment. I'm noticing a bunch of cases where instead of prioritizing longer term spread, the nearest fire agent just chases behind the fire,rather than trying to work from outside to in. This probably means that the outside is definitely not the nearest relative to after tackling one layer outside, but making sure outer layers are burned means that we can contain and work inwards later