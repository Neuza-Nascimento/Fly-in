*This project has been created as part of the 42 curriculum by nedo-nas.*

# Fly-in
  
<div align="center">

  <img src="https://i.giphy.com/jCXruLiF9zoofTkmpo.gif" alt="Fly-in" width="300">

</div>

## Description

Fly-in is a drone routing system written in Python. Given a map of connected zones, it moves a fleet of drones from a single start hub to a single end hub in as few simulation turns as possible, while respecting zone types, zone capacity and connection capacity.

The program:

- parses and validates the map file, reporting the line and cause of any error;
- detects maps with no path between start and end;
- plans a time-aware route for every drone;
- prints the movements turn by turn;
- displays the simulation in a graphical interface.

The project is object-oriented, type-checked with mypy and checked with flake8. No graph library is used.

## Instructions

### Requirements

- Python 3.10 or later
- [pydantic](https://docs.pydantic.dev/) (data models)
- [pygame](https://www.pygame.org/docs/) (visualizer)

A virtual environment is recommended.

### Installation and execution

| Command | Action |
|---|---|
| `make install` | Install the dependencies |
| `make run` | Run the simulation |
| `make debug` | Run with Python's debugger (`pdb`) |
| `make clean` | Remove caches and temporary files |
| `make lint` | Run flake8 and mypy |
| `make lint-strict` | Run flake8 and `mypy --strict` |

### Map format

```
nb_drones: <positive_integer>
start_hub: <name> <x> <y> [metadata]
end_hub: <name> <x> <y> [metadata]
hub: <name> <x> <y> [metadata]
connection: <zone1>-<zone2> [metadata]
```

Lines starting with `#` are ignored. Zone names cannot contain dashes or spaces.

| Metadata | Applies to | Default |
|---|---|---|
| `zone` (`normal`, `blocked`, `restricted`, `priority`) | zones | `normal` |
| `color` | zones | none |
| `max_drones` | zones (ignored on start and end) | 1 |
| `max_link_capacity` | connections | 1 |

## Algorithm and Implementation Strategy

### Architecture

| Component | Responsibility |
|---|---|
| Parser (`src/parser.py`) | Reads the file, keeps original line numbers, validates the map and raises `ParseError` |
| Models (pydantic) | Typed representation of zones, connections and drones |
| Pathfinder | Builds the adjacency list, searches paths and manages reservations |
| Simulator | Turns the planned paths into the output lines |
| Visualizer | Draws the network and the drones with pygame |

There is no separate graph class: the adjacency list (neighbour, cost, capacity) belongs to the pathfinder, which is its only user.

### Time-aware Dijkstra

A plain shortest path only answers *where* a drone should go. With capacity limits, we also need to know *when*. The search therefore works on states of the form `(zone, turn)`.

From each state a drone can:

1. move to a neighbour, if both the connection and the destination have room at the relevant turns;
2. wait in its current zone, if the zone still has room on the next turn.

Movement cost depends on the destination zone: 1 turn for `normal` and `priority`, 2 turns for `restricted`. `blocked` zones are never entered. Priority zones are favoured through per-zone-type weights in the search, without changing their real duration. A maximum number of turns bounds the search so that it always terminates.

### Sequential planning with reservations

Drones are planned one at a time:

1. find a path for the current drone;
2. reserve the zones and connections it uses, turn by turn;
3. plan the next drone around those reservations.

This handles the distribution of drones across several paths, strategic waiting and conflict avoidance with a single mechanism: a move that would exceed a capacity is simply not available to later drones.

**Trade-off:** this is a greedy strategy. It is simple and fast, but earlier drones are never re-planned, so the total number of turns is not guaranteed to be optimal.

### Complexity

With `V` zones, `E` connections, `T` turns explored and `D` drones:

- time: about `O(D · (V + E) · T · log(V · T))`;
- memory: `O((V + E) · T)` for the search and the reservations, plus `O(D · T)` for the stored paths.

Each drone's path is computed once, because the reservations change after every drone. The simulation and the visualizer then reuse the stored paths.

## Visual Representation

The pygame visualizer draws the network of zones and the position of each drone.

- **Turn navigation:** the arrow keys step forwards and backwards through the simulation.
- **Restricted zones:** a drone on its 2-turn movement is shown in transit on the connection, consistent with the text output.

Stepping through turns at your own pace makes it easier to see where drones queue, which connections are bottlenecks and how the fleet splits across paths.

## Example

Input:

```
nb_drones: 2
start_hub: start 0 0 [color=green]
hub: a 1 0
hub: b 2 0
end_hub: goal 3 0 [color=yellow]
connection: start-a
connection: a-b
connection: b-goal
```

Expected output (4 turns):

```
D1-a
D1-b D2-a
D1-goal D2-b
D2-goal
```

Each line is one turn. `D<ID>-<zone>` is a drone arriving in a zone, and `D<ID>-<connection>` is a drone in flight towards a restricted zone. Drones that do not move are omitted.

## Resources

### References

- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [Python `heapq` documentation](https://docs.python.org/3/library/heapq.html)
- [pydantic documentation](https://docs.pydantic.dev/)
- [pygame documentation](https://www.pygame.org/docs/)
- [PEP 257, Docstring Conventions](https://peps.python.org/pep-0257/)

### Use of AI

An AI assistant (Claude) was used for:

- **Parser:** discussing its structure and responsibilities (including where the path check belongs), fixing mypy errors and writing docstrings.
- **Planning:** deciding the next steps after parsing and discussing design choices for the pathfinding, simulation and visualization.
- **Documentation:** drafting this README.
