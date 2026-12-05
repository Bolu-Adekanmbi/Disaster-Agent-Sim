# Strategy and reasoning

For now, use a placeholder strategy to test and see that entity movement works. Each turn, the agent returns a collection of moves, with each truck trying to move in a random direction. The placeholder does not need to guarantee valid moves; the world validates and applies or rejects them. This lets us see how general movement looks per turn.

This is a temporary way to exercise movement, not a commitment to the eventual strategy approach. Recreating the random truck movement is not important for this demo. Add suppression to the random options to see the mechanic work, without making it a targeted approach to stop the fire. The fuller strategy and reasoning design is still to be decided after suppression in active priorities.

Choose movement or suppression first with a 50/50 chance, then choose one of the four movement directions or eight adjacent suppression targets at random. This is a 50/50 split of choices, not a guarantee that the chosen action is valid; the world still validates it.
