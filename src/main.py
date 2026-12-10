import sys
from parser import Parse, ParseError
from models import Map
from simulador import Simulator


def main() -> None:
    if len(sys.argv) not in (2, 3) or (
        len(sys.argv) == 3 and sys.argv[2] != "--visual"
    ):
        print("Usage: python3 src/main.py <map_path> [--visual]")
        sys.exit(1)

    map_file: str = sys.argv[1]
    visual_mode: bool = "--visual" in sys.argv

    try:
        parse = Parse(map_file)
        parse.parse()
        map: Map = Map.model_validate(parse)
        sim = Simulator(map)
        sim.run()
        if visual_mode:
            from visualizer import Visualizer
            visu = Visualizer(map, sim.drones)
            visu.run()
    except FileNotFoundError:
        print(f"Error: Map file not found at '{map_file}'")
        sys.exit(1)
    except ParseError as e:
        print(f"Error parsing map file - {e}")
        sys.exit(1)
    except ValueError as e:
        print(f"Error simulating: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
