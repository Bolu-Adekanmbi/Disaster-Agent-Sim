"""Local HTTP interface to one simulator instance."""
import argparse
from threading import Lock

from fastapi import FastAPI

from scene import World
from simulator import Simulator


def create_app(world=None):
    if world is None:
        world = World("Wildfire")
        world.generate_world(width=20, height=10, dispatch_vehicles=3, fire_percentage=15)
    simulator = Simulator()
    simulator.add_world(world)
    lock = Lock()
    app = FastAPI(title="Disaster Agent Sim viewer API")
    app.state.simulator = simulator

    def snapshot():
        current = simulator.current_world
        return {"name": current.name, "grid": [row[:] for row in current.get_grid()],
                "turn": simulator.move_count}

    @app.get("/api/state")
    async def get_state():
        with lock:
            return snapshot()

    @app.post("/api/step")
    async def step():
        with lock:
            simulator.wildfire_step()
            return snapshot()

    return app


app = create_app()


def main():
    parser = argparse.ArgumentParser(description="Run the local simulation API")
    parser.add_argument("--world", help="path to a saved world CSV (default: generate a world)")
    args = parser.parse_args()
    import uvicorn
    world = World("Loaded wildfire", args.world) if args.world else None
    uvicorn.run(create_app(world), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
