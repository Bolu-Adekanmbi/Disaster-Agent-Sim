# Strategy and reasoning

For now, use a placeholder strategy to test and see that entity movement works. Each turn, the agent returns a collection of moves, with each truck trying to move in a random direction. The placeholder does not need to guarantee valid moves; the world validates and applies or rejects them. This lets us see how general movement looks per turn.

This is a temporary way to exercise movement, not a commitment to the eventual strategy approach. Recreating the random truck movement is not important for this demo. Suppression in the demo can be added later, possibly when testing A*. The fuller strategy and reasoning design is still to be decided after movement and the suppression questions in active priorities.
