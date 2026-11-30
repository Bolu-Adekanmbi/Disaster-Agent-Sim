# Outstanding decisions and ideas

## Fire and water

- We assume for now there is unlimited water. Address the water limit of each firetruck, how much water is used, and how much water puts out a fire later. This could be dynamic based on the nature of the building, terrain, etc.
- Consider how fire spreads based on aspect and other terrain characteristics. For now we just want to generate the world; do not consider fire spread yet.
- Initial firespread/layout rules, what is the general shape of a fire that is achievable, and also how does it spread, should there be some spread algorithm that I should work on, should/could I incorporate what already exists in literature.

## Terrain and travel

- Consider how travel time changes based on traffic, other vehicles, slope, etc., and the speed of vehicles.
- Consider terrain and the nature of buildings as part of the world representation.

## Worlds and experiments

- In the future we should have world/scenario creation; for now, experiments use random generation.
- A CSV file might be relevant for saving specific experiments we want to repeat or worlds we want to retry again.
- Consider world-based grounding: select a rectangle of the real world and turn that representation into what we are looking for.
