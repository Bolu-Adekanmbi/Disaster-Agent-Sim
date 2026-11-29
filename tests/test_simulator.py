import tempfile
import unittest
from pathlib import Path

from agent import Actor
from moves import Move, RIGHT
from scene import World
from simulator import Simulator


class FixedMoveActor(Actor):
    def next_move(self, world):
        return Move(RIGHT)


class SimulatorMovementCountTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config = Path(self.temp_dir.name) / "map.csv"
        self.config.write_text(
            "#,#,#,#,#\n"
            "#,p,=,=,#\n"
            "#,=,=,=,#\n"
            "#,#,#,#,#\n",
            encoding="utf-8",
        )
        self.world = World("test", self.config)
        self.simulator = Simulator()
        self.actor = FixedMoveActor("test actor")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_tracks_attempted_turns_and_successful_moves(self):
        self.simulator.sim_step(self.world, self.actor)
        self.simulator.sim_step(self.world, self.actor)
        self.simulator.sim_step(self.world, self.actor)

        self.assertEqual(self.simulator.move_count, 3)
        self.assertEqual(self.simulator.successful_move_count, 2)


if __name__ == "__main__":
    unittest.main()
