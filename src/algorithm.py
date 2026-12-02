from models import Map, Hub, Connection, Drone
from pathfinder import PathFinder


class Simulator:
    def __init__(self, map: Map) -> None:
        self.number_drones: int = map.number_drones
        self.zones: dict[str, Hub] = map.zones
        self.number_zones: int = len(map.zones)
        self.conections: list[Connection] = map.connections
        self.pathfinder = PathFinder(map.start_hub, map.end_hub,
                                     map.connections, self.zones)
        self.drones: list[Drone] = [Drone(
            id=i
        ) for i in range(1, self.number_drones + 1)]

    def plan_drones(self) -> None:
        max_turns: int = 2 * self.number_zones + self.number_drones
        for drone in self.drones:
            try:
                path, _ = self.pathfinder.find_path(max_turns)
                drone.path = path
                self.pathfinder.reserve_path(path)
            except ValueError as e:
                raise ValueError(e)

            

    def run(self) -> None:
        ...
