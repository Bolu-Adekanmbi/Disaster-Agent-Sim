
# Wildfire

## Future ideas

- #idea Maybe in the future we can add a modifier for probability based on terrain, wind, etc. or maybe create an overlapping grid based on likelihood of fire spread, or perhaps a grid based system that is influenced by the current state, so we already factor in terrain, and based on what conditions are met we have dynamic probability, maybe even wind changes as well

- #idea Perhaps the ability to suppress multiple cells at the same time. Water spread simulation <- In the future? 3D water collisions with building/terrain? <- spread to other cells? Maybe the ability to also suppress cells in a line

- #idea Maybe other forms of fire suppression/vehicles as well

- #idea Maybe a theoretical buffer line specifically for identifying the fires that we should consider priority 1 especially because we don't want fire to spread horizontally to new regions so maybe confining to vertical, and perhaps weighing the cost of going to these prioritiy fires or immediate nearby fire could be weighed <- perhaps another algorithm approach.

- #idea Might be worth exploring how fires don't burn indefinitely and can burn themselves out, so maybe include some sort of grid about fuel that the fire uses up each turn. Eventually most fires might become `x`, and what we are optimizing for is the least amount of damage `x` as possible, since if the trucks aren't fast enough then we have the most amount of damage.

- #idea Maybe barricading: create a suppression wall that stops fire for a certain number of turns, with a limited amount of them. Need to explore this more.

- #idea As we move to real-world representations, suppression might take a different amount of time than moving or traversing the grid. Consider a real-time or in-simulation clock, how often the web viewer should update, and whether a turn might represent a period such as 10 seconds with operations taking different amounts of time within it. Vehicles may also come from proper stations and more complex structures. For now, one action per truck per turn is an abstraction of a unit of time.
