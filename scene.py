from pathlib import Path
import csv
from dataclasses import dataclass
from moves import DOWN, LEFT, RIGHT, UP, Move, Suppress


@dataclass
class Truck:
    id: str
    location: tuple[int, int]
    underlying_cell: str = " "


def process_config(config):
    path = Path(config)

    if path.suffix.lower() != ".csv":
        raise ValueError(f"World config must be a CSV file: {path}")
    if not path.exists():
        raise FileNotFoundError(f"World config file does not exist: {path}")
    if not path.is_file():
        raise ValueError(f"World config path is not a file: {path}")

    with path.open(mode="r", newline="", encoding="utf-8-sig") as file:
        try:
            grid = [row for row in csv.reader(file, strict=True) if row]
        except csv.Error as error:
            raise ValueError(f"Invalid CSV in world config {path}: {error}") from error

    if not grid:
        raise ValueError(f"World config CSV is empty: {path}")

    width = len(grid[0])
    if width == 0 or any(len(row) != width for row in grid):
        raise ValueError(f"World config must contain a non-empty rectangular grid: {path}")

    height = len(grid)
    player_positions = [
        (row_index, column_index)
        for row_index, row in enumerate(grid)
        for column_index, cell in enumerate(row)
        if cell == "p"
    ]
    if len(player_positions) > 1:
        raise ValueError(
            f"World config can contain at most one player start 'p', found {len(player_positions)}: {path}"
        )

    # Keep the original player experiment's boundary rules. Wildfire grids
    # have no player and can use the full rectangle, including its edges.
    if player_positions:
        if height < 3 or width < 3:
            raise ValueError(f"World config must be at least 3 rows by 3 columns: {path}")
        boundary_cells = (
            grid[0] + grid[-1]
            + [row[0] for row in grid[1:-1]]
            + [row[-1] for row in grid[1:-1]]
        )
        if any(cell != "#" for cell in boundary_cells):
            raise ValueError(f"World config must have '#' on every outer boundary cell: {path}")

    return {"grid": grid, "player_start": player_positions[0] if player_positions else None}


class World:
    def __init__(self, name, config=None):
        self.name = name
        self.map_config = process_config(config) if config is not None else {}
        self.grid = self.map_config.get("grid", [])
        self.player_start = self.map_config.get("player_start")
        self.player_location = self.player_start
        self.player = None  # Perhaps with the simulator managing player matching there isn't a need for storing player in World
        self._create_trucks()
        self._initialize_counts()

    def _initialize_counts(self):
        self.world_size = sum(len(row) for row in self.grid)
        self.cells_on_fire = sum(row.count("f") for row in self.grid)
        self.cells_burned = sum(row.count("x") for row in self.grid)

    def get_world_size(self):
        return self.world_size

    def get_cells_on_fire(self):
        return self.cells_on_fire

    def get_cells_burned(self):
        return self.cells_burned

    def _create_trucks(self):
        self.trucks = {}
        for row, cells in enumerate(self.grid):
            for column, cell in enumerate(cells):
                if cell == "T":
                    truck_id = f"truck-{len(self.trucks) + 1}"
                    self.trucks[truck_id] = Truck(truck_id, (row, column))

    def generate_world(self, width, height, dispatch_vehicles, fire_percentage, *, rng=None):
        """Replace the current grid with a newly generated truck/fire world."""
        grid = generate_world(width, height, dispatch_vehicles, fire_percentage, rng=rng)
        self.grid = grid
        self.map_config = {"grid": grid}
        self.player_start = None
        self.player_location = None
        self.player = None
        self._create_trucks()
        self._initialize_counts()
        return grid

    def get_player_start(self):
        return self.player_start

    def get_player(self):
        if self.player is None:
            print(f"There is currently no player in the world `{self.name}`")
        return self.player

    def add_player(self, player):
        if self.player:
            print(
                f"The player `{self.player}` has already been added to the world, remove player first before adding a new one"
            )
        self.player = player

    def remove_player(self):
        self.player = None

    def get_grid(self):
        return self.grid

    def save(self, filename):
        """Save the current grid as a CSV in the saved_worlds directory."""
        filename = Path(filename)
        if filename.name != str(filename) or filename.name in ("", ".", ".."):
            raise ValueError("filename must be a file name without a directory")
        if filename.suffix.lower() != ".csv":
            raise ValueError("filename must end in .csv")
        if not self.grid:
            raise ValueError("cannot save a blank world")
        directory = Path(__file__).resolve().parent / "saved_worlds"
        directory.mkdir(exist_ok=True)
        path = directory / filename
        with path.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerows(self.grid)
        return path

    def spread_fire(self, probability, rng):
        """Advance fire once, considering only cells burning at turn start."""
        burning = [(r, c) for r, row in enumerate(self.grid)
                   for c, cell in enumerate(row) if cell == "f"]
        ignitions = set()
        for row, column in burning:
            neighbors = [(r, c) for r, c in ((row - 1, column), (row + 1, column),
                                             (row, column - 1), (row, column + 1))
                         if 0 <= r < len(self.grid) and 0 <= c < len(self.grid[r])
                         and self.grid[r][c] == " "]
            if neighbors and rng.random() < probability:
                r, c = rng.choice(neighbors)
                ignitions.add((r, c))
        for row, column in ignitions:
            self.grid[row][column] = "f"
        self.cells_on_fire += len(ignitions)

    def print_world(self):
        for row in self.grid:
            print(row)

    def update(self, move):
        if isinstance(move, (list, tuple)):
            acted = set()
            results = []
            for item in move:
                subject = item.subject_id if isinstance(item, (Move, Suppress)) else None
                if not isinstance(subject, str) or subject not in self.trucks or subject in acted:
                    results.append(False)
                    continue
                acted.add(subject)
                results.append(self._update_truck(item))
            return results
        if isinstance(move, Suppress):
            return self._update_truck(move)
        if isinstance(move, Move) and move.subject_id is not None:
            return self._update_truck(move)
        if not isinstance(move, Move) or self.player_location is None:
            return False

        row, column = self.player_location
        destination = self.player_location
        for _ in range(move.magnitude):
            row += move.direction.row_change
            column += move.direction.column_change
            if not (0 <= row < len(self.grid) and 0 <= column < len(self.grid[row])):
                return False
            if self.grid[row][column] != "=":
                return False
            destination = (row, column)

        old_row, old_column = self.player_location
        new_row, new_column = destination
        self.grid[old_row][old_column] = "="
        self.grid[new_row][new_column] = "p"
        self.player_location = destination
        return True

    def _update_truck(self, move):
        if (not isinstance(move, (Move, Suppress)) or not isinstance(move.subject_id, str)
                or move.subject_id not in self.trucks):
            return False
        truck = self.trucks[move.subject_id]
        if isinstance(move, Suppress):
            target = move.target
            if (not isinstance(target, tuple) or len(target) != 2
                    or any(type(coordinate) is not int for coordinate in target)):
                return False
            row, column = target
            truck_row, truck_column = truck.location
            if (max(abs(row - truck_row), abs(column - truck_column)) != 1
                    or not (0 <= row < len(self.grid) and 0 <= column < len(self.grid[row]))
                    or self.grid[row][column] != "f"):
                return False
            self.grid[row][column] = "x"
            self.cells_on_fire -= 1
            self.cells_burned += 1
            return True
        if move.magnitude != 1 or move.direction not in (UP, DOWN, LEFT, RIGHT):
            return False
        row, column = truck.location
        new_row = row + move.direction.row_change
        new_column = column + move.direction.column_change
        if not (0 <= new_row < len(self.grid) and 0 <= new_column < len(self.grid[new_row])):
            return False
        cell = self.grid[new_row][new_column]
        if cell not in (" ", "x"):
            return False
        self.grid[row][column] = truck.underlying_cell
        truck.underlying_cell = cell
        truck.location = (new_row, new_column)
        self.grid[new_row][new_column] = "T"
        return True

    def __str__(self):
        return f"World: {self.name}\nPlayer Start: {self.player_start}\nPlayer: {self.player}"


def generate_world(width, height, dispatch_vehicles, fire_percentage, *, rng=None):
    """Generate a grid with one connected initial fire and randomly placed trucks.

    Percentage applies to all cells; its cell count is rounded to the nearest
    integer (half up) and at least one cell is on fire. Pass a random.Random
    instance as rng to reproduce a particular world.
    """
    import math
    import random

    for name, value in (("width", width), ("height", height),
                        ("dispatch_vehicles", dispatch_vehicles)):
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError(f"{name} must be an integer")
    if width < 1 or height < 1:
        raise ValueError("width and height must be positive")
    if dispatch_vehicles < 0:
        raise ValueError("dispatch_vehicles must not be negative")
    if (not isinstance(fire_percentage, (int, float))
            or isinstance(fire_percentage, bool)):
        raise TypeError("fire_percentage must be a number")
    if not math.isfinite(fire_percentage) or not 0 <= fire_percentage <= 100:
        raise ValueError("fire_percentage must be between 0 and 100")

    cells = [(row, column) for row in range(height) for column in range(width)]
    fire_count = max(1, math.floor(len(cells) * (fire_percentage / 100) + 0.5))
    if fire_count + dispatch_vehicles > len(cells):
        raise ValueError("not enough non-fire cells for the dispatch vehicles")

    rng = rng if rng is not None else random
    source = rng.choice(cells)
    fire = {source}
    frontier = set()

    def add_neighbors(cell):
        row, column = cell
        for neighbor in ((row - 1, column), (row + 1, column),
                         (row, column - 1), (row, column + 1)):
            r, c = neighbor
            if 0 <= r < height and 0 <= c < width and neighbor not in fire:
                frontier.add(neighbor)

    add_neighbors(source)
    while len(fire) < fire_count:
        cell = rng.choice(sorted(frontier))
        frontier.remove(cell)
        fire.add(cell)
        add_neighbors(cell)

    grid = [[" " for _ in range(width)] for _ in range(height)]
    for row, column in fire:
        grid[row][column] = "f"
    available = [cell for cell in cells if cell not in fire]
    for row, column in rng.sample(available, dispatch_vehicles):
        grid[row][column] = "T"
    return grid
