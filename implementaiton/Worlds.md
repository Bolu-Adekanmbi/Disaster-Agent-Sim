# Worlds

For the current level of complexity, the 2D grid works well for storing and rebuilding the representation in the viewer. It is relatively easy to change the array based on what happens: fire spread turns the next cell to fire, and movement changes the entity's cell and restores the previous location. The grid also helps with validating world borders and move validity through simple array checks.

Entity objects can exist alongside the array without requiring a node-based structure. There is no concrete reason to switch to an orthogonal linked list or nodes yet, especially considering memory use. The grid and entity locations need to stay aligned. Each truck stores the state of the cell underneath it, such as a burned cell, so the world can restore it when the truck moves without keeping another copy of the whole grid. See [Entities.md](Entities.md) for the reasoning.

For now, the key idea is to save specific worlds as starting points and load them to run simulations. Reproducing the random truck movement is not important: the random experiment was just to showcase entity movement, not a permanent strategy.

The world tracks general size and wildfire information, including `cells_on_fire` for live fire and `cells_burned` for cells put out. Initialize the counts when generating or loading a world and update them as cells change. Incrementing burned cells on suppression keeps the count even when a truck later stands on a burned cell. Getters can expose the counts to the simulator.

## Future ideas

- #idea exploring the possibility of passing in the world type in CSV when loading config so we know how to handle different types of worlds, or actually we might just have one parser that works with all worlds since this isn't really the focus and things will change quite drastically very quickly once we do 3d implementation and real world constraints and it isn't the focus feature.

- #idea For irregular map shapes, create more assets and grid cell types that indicate valid roads, trees, buildings, obstacles, and other structures. Most experiments may not be a perfect sandbox: there might be outskirt edges of other structures, especially when we consider drawing a rectangle on a map and using real-world representations. We won't just be dealing with empty spaces forever; for now, empty space in a square top-down grid is perfectly fine.

- #idea Right now, saving the world is mainly for saving the start, when a truck won't be on a burned cell. In the future, we might want to save specific moments or snapshots of the world. The current CSV representation only shows that a truck is there, so it cannot preserve the hidden cell underneath. We might add more information to the CSV, use an alternative save format, or represent a cell with something like `T/" "` to indicate what's below.
