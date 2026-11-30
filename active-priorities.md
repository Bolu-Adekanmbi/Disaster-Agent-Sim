# Active priorities

The next milestone is one complete turn of a wildfire scenario. Initial world generation creates a connected fire and places trucks, and the grid can be saved. Fire spread over time and truck actions are still to be implemented.

1. **Define a turn.** Decide when trucks act and when the fire spreads, so each run follows a clear sequence.
2. **Add a simple fire spread rule.** Start with adjacent cells and a fixed probability. A seeded random generator would let experiments be repeated.
3. **Give trucks one useful action.** For example, dispatch a truck toward a fire and let it suppress a nearby burning cell. Assume unlimited water for now.
4. **Measure the outcome.** Track turns, area burned, and fire remaining so decisions can be compared.
5. **Add a basic dispatch strategy.** Start with an understandable rule, such as sending a truck to the nearest fire, to give future agent approaches something to compare against.

Generated fire worlds use a different format from the older player maps. They can currently be saved, but cannot be loaded by the existing CSV loader. Address this as the wildfire scenario is built.
