from models import Map, Hub, Connection
from pathfinder import PathFinder


class Algorithm:
    def __init__(self, map: Map) -> None:
        self.number_drones: int = map.number_drones
        self.zones: dict[str, Hub] = map.zones
        self.start_hub: Hub = map.start_hub
        self.end_hub: Hub = map.end_hub
        self.conections: list[Connection] = map.connections
        self.pos_drones: list[dict[str, str]] = []
        self.state_hub_connections: list[dict[str, int]] = []
        self.current_turn: int = 0
        self.pathfinder = PathFinder(map.start_hub, map.end_hub,
                                     map.connections, self.zones)

    def run(self) -> None:
        for _ in range(2):
            path = self.pathfinder.find_path(2 * len(self.zones) + self.number_drones)
            self.pathfinder.reserve_path(path)
