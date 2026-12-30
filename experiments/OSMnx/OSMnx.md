# Experiments with OSMnx and NetworkX graph representation

I want to see what OSMnx actually gives me before I decide how much work our World Builder needs to do. Use one small saved scene, print the graph in Python, and compare the unsimplified and simplified versions on the same map. This is a separate experiment before implementing the road stage.

Open the [interactive notebook](OSMnx.ipynb) in JupyterLab or VS Code to run the experiments one cell at a time. Start with the offline example, then turn on the live download for a small scene. The steps below are also available as a plain Python reference.

## Set up a scratch environment

Use a separate Python environment or notebook so the experiment does not change the app's dependencies. Install `osmnx` and `matplotlib` there. Start with a small saved rectangle, ideally one with a curved road, a junction, and a one-way stretch. The download needs network access. Keep the same boundary and driving filter for both comparisons. OSMnx can cache the source responses locally.

## 1. Load the same scene both ways

Replace the example path with one of the GeoJSON files in `saved_scenes/`. The saved file is a GeoJSON Feature containing the rectangle.

```python
import json
from pathlib import Path

import matplotlib.pyplot as plt
import osmnx as ox
from shapely.geometry import shape

scene_file = Path("saved_scenes/REPLACE_ME.geojson")
scene = shape(json.loads(scene_file.read_text())["geometry"])

ox.settings.use_cache = True
for tag in ("highway", "name", "oneway", "lanes", "lanes:forward",
            "lanes:backward", "maxspeed", "surface", "access"):
    if tag not in ox.settings.useful_tags_way:
        ox.settings.useful_tags_way.append(tag)

options = {"network_type": "drive", "retain_all": True}
raw = ox.graph.graph_from_polygon(scene, simplify=False, **options)
simple = ox.simplification.simplify_graph(raw.copy(), track_merged=True)

print("OSMnx", ox.__version__)
for label, graph in (("Unsimplified", raw), ("Simplified", simple)):
    print(label, type(graph), graph.number_of_nodes(), graph.number_of_edges())
    print("Example node", next(iter(graph.nodes(data=True)), None))
    print("Example edge", next(iter(graph.edges(keys=True, data=True)), None))
```

Here the simplified graph is built from the very same downloaded graph. An edge is identified by `(u, v, key)`. The key distinguishes parallel edges going from the same start node to the same end node. Inspect how `osmid` refers to a source **way**, while `u` and `v` refer to graph **nodes**. Examine fields such as `oneway`, `length`, `lanes`, `maxspeed`, `geometry`, and `merged_edges` where present. Check which values are missing, combined, or normalized. In particular, a list of way IDs does not by itself tell us which portions of each way were used and in what order.

## 2. Plot the roads and trace one connection

```python
fig, axes = plt.subplots(1, 2, figsize=(14, 7), sharex=True, sharey=True)
for ax, title, graph in zip(axes, ("Unsimplified", "Simplified"), (raw, simple)):
    ox.plot.plot_graph(graph, ax=ax, node_size=8, edge_linewidth=1,
                       show=False, close=False)
    x, y = scene.exterior.xy
    ax.plot(x, y, color="orange")
    ax.set_title(title)
plt.show()
```

- Find a curved stretch and compare the number of visible nodes with the shape of the line. Check whether the bend points are still in the simplified edge geometry.
- Read a junction's outgoing edges with `list(simple.out_edges(node_id, keys=True, data=True))` using an ID from the printout. Compare a two-way road with a known one-way road. The plot alone does not show which direction is legal.
- Check an edge with `merged_edges` and trace those node pairs back to the raw graph using `raw.get_edge_data(u, v)`. Compare the source IDs and geometry. If a pair has parallel edges, see whether you can identify the exact contributing edge. Try `ox.convert.graph_to_gdfs(simple, fill_edge_geometry=True)` to inspect the node and edge tables and see what geometry is readily available for the viewer.

## 3. Test the parts we may need to add ourselves

- **Changing tags.** Find a speed or lane change. Check what simplification preserves by default. Try `ox.simplification.simplify_graph(raw.copy(), edge_attrs_differ=["maxspeed"], track_merged=True)` and see whether it keeps the change as a graph endpoint. For a stretch with known lengths and speeds, estimate travel time as the sum of piece lengths divided by their respective speeds, using consistent units. Note which pieces lack enough data rather than averaging the speed limits.
- **Scene boundary.** Find a road that visibly continues outside the rectangle. Compare the regular import with `ox.graph.graph_from_polygon(scene, simplify=False, truncate_by_edge=True, **options)`. Check where the retained nodes and lines actually end. Look for the difference between keeping a neighboring node outside the rectangle and clipping the road exactly at the boundary with a synthetic endpoint. Inspect whether an apparent dead end is real or caused by the import boundary.
- **Links between panes.** Pick one simplified directed edge and write down the ordered source portions that would light up on the left. Then pick one way and identify which edges would light up on the right. Try a way shared by both directions and a way that would be cut by the boundary. Record any information you would need to keep before simplifying.

At the end, write down what OSMnx already gives us, what the builder would still need to do, and whether simplified or unsimplified input makes the most sense for the first road stage.

[OSMnx graph and simplification reference](https://osmnx.readthedocs.io/en/stable/user-reference.html)
