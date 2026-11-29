import tempfile
import unittest
from pathlib import Path

from moves import DOWN, LEFT, RIGHT, UP, Move
from scene import World


class WorldMovementTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config = Path(self.temp_dir.name) / "map.csv"
        self.config.write_text(
            "#,#,#,#,#\n"
            "#,=,=,=,#\n"
            "#,=,p,=,#\n"
            "#,=,=,=,#\n"
            "#,#,#,#,#\n",
            encoding="utf-8",
        )
        self.world = World("test", self.config)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_moves_one_cell_in_each_direction(self):
        cases = (
            (UP, (1, 2)),
            (DOWN, (3, 2)),
            (LEFT, (2, 1)),
            (RIGHT, (2, 3)),
        )
        for direction, expected_location in cases:
            with self.subTest(direction=direction.name):
                world = World("test", self.config)
                self.assertTrue(world.update(Move(direction)))
                self.assertEqual(world.player_location, expected_location)
                self.assertEqual(world.grid[2][2], "=")
                self.assertEqual(world.grid[expected_location[0]][expected_location[1]], "p")

    def test_magnitude_moves_multiple_cells(self):
        self.world.player_location = (2, 1)
        self.world.grid[2][2] = "="
        self.world.grid[2][1] = "p"

        self.assertTrue(self.world.update(Move(RIGHT, magnitude=2)))
        self.assertEqual(self.world.player_location, (2, 3))

    def test_wall_collision_rejects_move_without_changing_world(self):
        before_grid = [row[:] for row in self.world.grid]
        before_location = self.world.player_location

        self.assertFalse(self.world.update(Move(UP, magnitude=2)))
        self.assertEqual(self.world.grid, before_grid)
        self.assertEqual(self.world.player_location, before_location)

    def test_boundary_collision_rejects_move_without_changing_world(self):
        self.world.player_location = (1, 1)
        self.world.grid[2][2] = "="
        self.world.grid[1][1] = "p"
        before_grid = [row[:] for row in self.world.grid]
        before_location = self.world.player_location

        self.assertFalse(self.world.update(Move(LEFT)))
        self.assertEqual(self.world.grid, before_grid)
        self.assertEqual(self.world.player_location, before_location)


if __name__ == "__main__":
    unittest.main()
