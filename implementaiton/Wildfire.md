
Some ideas for future implementation of fire spread:

1. Maybe in the future we can add a modifier for probability based on terrain, wind, etc. or maybe create an overlapping grid based on likelihood of fire spread, or perhaps a grid based system that is influenced by the current state, so we already factor in terrain, and based on what conditions are met we have dynamic probability, maybe even wind changes as well

2. Perhaps the ability to suppress multiple cells at the same time. Water spread simulation <- In the future? 3D water collisions with building/terrain? <- spread to other cells? Maybe the ability to also suppress cells in a line 

3. Maybe other forms of fire suppression/vehicles as well

4. Maybe a theoretical buffer line specifically for identifying the fires that we should consider priority 1 especially because we don't want fire to spread horizontally to new regions so maybe confining to vertical, and perhaps weighing the cost of going to these prioritiy fires or immediate nearby fire could be weighed <- perhaps another algorithm approach.

