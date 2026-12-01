# Testing

Keep tests simple at first. World movement tests check whether the world changes correctly for a move, or stays the same when the move is blocked. Test up, down, left, right, magnitude, and boundary or wall collisions.

Simulator tests cover the meta level: tracking agents and worlds, and keeping track of turns and moves.

Each attempted move takes a turn and represents some unit of real-world time, so track attempts as well as successful moves. Focus mainly on successful moves for now, and keep attempts available for later evaluation or training.

Start with the tests together in `tests/`.

## Future ideas

- #idea As the suite grows, split into `world` and `simulator` tests.
