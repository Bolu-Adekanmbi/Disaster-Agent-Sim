# Map viewer: version two

## Why this is the next step

The milestone 1 web viewer shows a simple 2D grid with trucks, fire spread, and step/run controls. It helped demonstrate that the simulation works, but now I want the viewer to start with a real, top-down map and let someone pick an area of interest. I want to call the rectangle we select a **scene**. Later, that scene can be turned into a simulated world with roads, buildings, responders, and other information, so agents can interact with it as a disaster develops.

For this step, the viewer only needs to select and save the geographic boundary. A GeoJSON rectangle is not a screenshot, but it also does not automatically contain the roads, building boundaries, or emergency response centers inside it. Collecting those features and building a traversable simulated space are separate steps. I want the eventual map representation to provide a basis for overlays such as fire spread risk, population, and other geographic data.

I am comfortable replacing the grid-facing viewer rather than keeping a menu of milestone versions. Git history preserves the original version if I want to revisit or demonstrate it. We can think about simulator and world data structures, timesteps, and how the viewer displays the transition into a simulated world when we reach those stages.

## Initial map and search

- Open the viewer on a top-down map centered on **Paradise, California**. It is a recognizable wildfire context and a useful initial area to explore. It is only a default: the user can pan, zoom, or search anywhere else, and must draw a rectangle to create a scene.
- Use **Leaflet** for the interactive map interface, **OpenStreetMap-based tiles** for the map display, and **LocationIQ** for place search and autocomplete. Leaflet displays and interacts with the map; LocationIQ returns geographic search results and coordinates, and the map moves to the selected result. The map display, search, and saved scene representation should be modular so providers can be changed without rewriting every other part. A switch to a different map library may still require viewer changes.
- For the initial local experiment, use public OpenStreetMap tiles in accordance with their current usage policy, attribution and caching requirements. Do not bulk-download or prefetch those tiles. LocationIQ requires an account and token; follow its current usage and attribution requirements. Do not use the public OpenStreetMap Nominatim service for autocomplete: its policy prohibits that use.
- Let the user type a place or address and see suggestions, select a result, or explicitly search using Enter or a Search button. Selecting a result moves the map to that place. The map and scene workflows should remain usable when search is not configured or the provider is unavailable, with a clear message about search.

### Autocomplete and requests

I want suggestions while typing, but I do not want to waste API calls on every letter, especially when the first one or two characters are unlikely to identify the place. For now, LocationIQ's free tier is generous enough for local testing; if usage becomes a problem, we can later switch to searching only when the user presses Enter or Search.

- Wait until at least **three non-whitespace characters** have been entered before requesting suggestions. Use a configurable **300 millisecond trailing debounce**: after each input change, cancel the pending timer and wait for the user to pause before making the request. This is a starting point we can change after trying the experience.
- Pressing Enter or clicking Search should submit the current query immediately, cancel any pending autocomplete timer, and avoid making a duplicate request for the same action. Selecting a suggestion should not trigger an extra search.
- Cancel or ignore stale in-flight responses so old suggestions do not replace results for a newer query. Respect provider rate limits, handle rate-limit and service errors, and make it clear when there are no results.
- Keep the LocationIQ token in backend environment configuration rather than hard-coding it or putting it in the repository. Provide a `.env.example` with a placeholder and instructions for the user to copy it to a local `.env` and add the token. Exclude the real `.env` from Git. We can test the rest of the viewer and mock search before the token is available; a live search requires the token.

## Draw and save a scene

- Provide a way to enter rectangle-drawing mode. Click and drag from one corner to the opposite corner, then release to finish the rectangle. Show it with a decently see-through blue fill and a darker blue border so the map underneath remains visible.
- Let the user clear the rectangle and start again if it is not right. Moving, resizing, and more elaborate selection controls are useful later, but are not crucial for this first step.
- Once a rectangle is drawn, show a small, nonblocking panel with a scene-name field and Save button. Keep the map visible and usable while naming the scene. After saving, remain on the map and leave the rectangle visible. We will decide the next view and how to show the transition into a simulated world when we work on that stage.
- The app should save each named scene's geographic boundary as valid GeoJSON through the Python backend in a dedicated project folder. The app manages those files; I should not have to download and manage them myself just to reuse a scene. The boundary must persist across local restarts. Downloading the GeoJSON can be an optional later convenience.
- If a scene with the same name already exists, tell the user it is a duplicate and let them rename the new scene or explicitly confirm replacement. Do not silently overwrite it or automatically create a name with a suffix.
- Show a simple saved-scenes panel beside the map. Each saved scene has its name as the main identifier and its center latitude and longitude as subtext. Clicking it should move and zoom the map to the saved boundary and show the full rectangle again. This list shows saved scenes, not every rectangle ever drawn.

The saved GeoJSON identifies the full geographic boundary, not just the center coordinates shown in the list. Keep that representation independent of the map and search providers so the simulator can use it later.

## Later work

After this viewer works, figure out how to retrieve roads, road direction, buildings, emergency response centers, and other available features, and how to build a traversable world from the selected area. Data sources can be separate and modular, with missing information handled without breaking everything; multiple sources or segmentation are possible later. Fire spread, geographic overlays, trucks, and their movement belong to those subsequent stages.

An infinite-feeling view, loading neighboring chunks, preloading data in stages or in parallel, and moving or resizing an existing rectangle are longer-term ideas. For the initial experiments, it is enough to display the map outside the selected scene without building the surrounding area into simulation space.

Local files are sufficient for now. Database choice, persistent deployed storage, multiple users, and account-specific scenes can be decided when they become relevant. For deployment, environment variables can be configured on the hosting platform; local files alone may not persist across restarts there.
