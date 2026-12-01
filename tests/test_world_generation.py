import csv
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scene import World, generate_world


class WorldGenerationTests(unittest.TestCase):
    def test_blank_world_can_be_generated(self):
        world = World("random")
        self.assertEqual(world.get_grid(), [])
        self.assertIsNone(world.get_player_start())
        grid = world.generate_world(4, 3, 2, 25, rng=random.Random(42))
        self.assertIs(world.get_grid(), grid)
        self.assertEqual((len(grid), len(grid[0])), (3, 4))
        self.assertEqual(sum(row.count("T") for row in grid), 2)
        self.assertEqual(sum(row.count("f") for row in grid), 3)

    def test_failed_generation_preserves_existing_grid(self):
        world = World("random")
        grid = world.generate_world(2, 2, 0, 25)
        with self.assertRaises(ValueError):
            world.generate_world(1, 1, 1, 100)
        self.assertIs(world.get_grid(), grid)

    def test_save_writes_grid_and_preserves_empty_cells(self):
        world = World("random")
        grid = world.generate_world(4, 3, 2, 25, rng=random.Random(42))
        with tempfile.TemporaryDirectory() as directory:
            with patch("scene.__file__", str(Path(directory) / "scene.py")):
                path = world.save("test2.csv")
                self.assertEqual(path, Path(directory) / "saved_worlds" / "test2.csv")
                with path.open(newline="", encoding="utf-8") as file:
                    self.assertEqual(list(csv.reader(file)), grid)
                loaded = World("loaded", path)
                self.assertEqual(loaded.get_grid(), grid)
                self.assertIsNone(loaded.get_player_start())
                with self.assertRaises(ValueError):
                    world.save("../outside.csv")

    def test_load_small_wildfire_and_reject_malformed_grids(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "world.csv"
            path.write_text("f\n", encoding="utf-8")
            self.assertEqual(World("small", path).get_grid(), [["f"]])
            for contents in ("", "f,T\n \n", '"unterminated\n'):
                with self.subTest(contents=contents):
                    path.write_text(contents, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        World("bad", path)

    def test_dimensions_counts_and_connected_fire(self):
        grid = generate_world(11, 7, 5, 30, rng=random.Random(42))
        self.assertEqual(len(grid), 7)
        self.assertTrue(all(len(row) == 11 for row in grid))
        fire = {(r, c) for r, row in enumerate(grid)
                for c, cell in enumerate(row) if cell == "f"}
        self.assertEqual(len(fire), 23)
        self.assertEqual(sum(row.count("T") for row in grid), 5)
        self.assertEqual(sum(row.count(" ") for row in grid), 49)
        self.assertTrue(all(cell in {" ", "f", "T"} for row in grid for cell in row))
        reached = {next(iter(fire))}
        pending = list(reached)
        while pending:
            r, c = pending.pop()
            for neighbor in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
                if neighbor in fire and neighbor not in reached:
                    reached.add(neighbor)
                    pending.append(neighbor)
        self.assertEqual(reached, fire)

    def test_seed_repeats_and_small_coverage_has_one_source(self):
        self.assertEqual(generate_world(4, 4, 2, 0, rng=random.Random(3)),
                         generate_world(4, 4, 2, 0, rng=random.Random(3)))
        self.assertEqual(sum(row.count("f") for row in generate_world(1, 1, 0, 0)), 1)

    def test_invalid_or_impossible_requests(self):
        for args in ((0, 1, 0, 10), (1, 1, 1, 0), (2, 2, -1, 10),
                     (2, 2, 0, 101), (2, 2, 0, float("nan"))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                generate_world(*args)
        with self.assertRaises(TypeError):
            generate_world(True, 2, 0, 10)


if __name__ == "__main__":
    unittest.main()
