from models import Map, Hub, Connection
from pathfinder import Pathfinder


class Algorithm:
    def __init__(self, map: Map) -> None:
        self.number_drones = map.number_drones
        self.zones: dict[str, Hub] = map.zones
        self.start_hub: Hub = map.start_hub
        self.end_hub: Hub = map.end_hub
        self.conections: list[Connection] = map.connections
        self.pos_drones: list[dict[str, str]] = []
        self.state_hub_connections: list[dict[str, int]] = []
        self.current_turn: int = 0
        self.pathfinder = Pathfinder(map.start_hub, map.end_hub,
                                     map.connections, self.zones)

    def run(self) -> None:
        self.pathfinder._build_map()
