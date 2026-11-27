import sys
from parser import Parse, ParseError
from models import Map
from algorithm import Algorithm


def main() -> None:
    if len(sys.argv) != 2 and len(sys.argv) != 3:
        print("Usage: python3 src/main.py <map_path> [--visual]")
        sys.exit(1)

    map_file: str = sys.argv[1]

    try:
        parse = Parse(map_file)
        parse.parse()
        map: Map = Map.model_validate(parse)
        algorithm = Algorithm(map)
        algorithm.run()
    except FileNotFoundError:
        print(f"Error: Map file not found at '{map_file}'")
        sys.exit(1)
    except ParseError as e:
        print(f"Error parsing map file - {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
