"""Local HTTP interface for the map viewer and simulation experiments."""
import argparse
from threading import Lock

from fastapi import FastAPI

from map_api import ROOT, map_routes
from scene import World
from simulator import Simulator


def create_app(
    world=None, *, seed=None, fire_spread_probability=0.1,
    scene_directory=ROOT / "saved_scenes", search=None,
):
    if world is None:
        world = World("Wildfire")
        world.generate_world(width=20, height=10, dispatch_vehicles=3, fire_percentage=15)
    simulator = Simulator(seed=seed, fire_spread_probability=fire_spread_probability)
    simulator.add_world(world)
    lock = Lock()
    app = FastAPI(title="Disaster Agent Sim viewer API")
    app.state.simulator = simulator

    def snapshot():
        current = simulator.current_world
        return {"name": current.name, "grid": [row[:] for row in current.get_grid()],
                "turn": simulator.move_count, "complete": simulator.is_complete()}

    @app.get("/api/state")
    async def get_state():
        with lock:
            return snapshot()

    @app.post("/api/step")
    async def step():
        with lock:
            simulator.wildfire_step()
            return snapshot()

    app.include_router(map_routes(scene_directory=scene_directory, search=search))
    return app


app = create_app()


def main():
    parser = argparse.ArgumentParser(description="Run the local simulation API")
    parser.add_argument("--world", help="path to a saved world CSV (default: generate a world)")
    parser.add_argument("--seed", type=int, help="seed for repeatable fire spread")
    parser.add_argument("--fire-spread-probability", type=float, default=0.1,
                        help="chance per eligible fire cell, from 0 to 1 (default: 0.1)")
    args = parser.parse_args()
    import uvicorn
    world = World("Loaded wildfire", args.world) if args.world else None
    uvicorn.run(create_app(world, seed=args.seed, fire_spread_probability=args.fire_spread_probability), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
