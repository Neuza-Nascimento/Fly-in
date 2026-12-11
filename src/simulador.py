from models import Map, Hub, Drone, TypeZone, Connection
from pathfinder import PathFinder
from collections import defaultdict
from consts import Colors
from typing import Any


class Simulator:
    """Plan the path of every drone and print the simulation turn by turn.

    Attributes:
        number_drones: Number of drones in the map.
        zones: All zones indexed by name.
        number_zones: Number of zones in the map.
        pathfinder: Pathfinder that holds the reservation tables.
        drones: Drones of the simulation, with ids starting at 1.
        connections: All connections of the map.
    """

    def __init__(self, map: Map) -> None:
        """Create the pathfinder and the drones from a parsed map.

        Args:
            map: Parsed map with zones, connections and number of drones.
        """
        self.number_drones: int = map.number_drones
        self.zones: dict[str, Hub] = map.zones
        self.number_zones: int = len(map.zones)
        self.pathfinder = PathFinder(map.start_hub, map.end_hub,
                                     map.connections, self.zones)
        self.drones: list[Drone] = [Drone(id=i)
                                    for i in range(1, self.number_drones + 1)]
        self.connections: list[Connection] = map.connections

    def _plan_drones(self) -> None:
        """Find and reserve a path for each drone, one after the other.

        Each drone is planned around the reservations of the previous ones.
        The limit of turns is 2 * number of zones + number of drones.

        Raises:
            ValueError: If a drone has no path to the end zone.
        """
        max_turns: int = 2 * self.number_zones + self.number_drones
        for drone in self.drones:
            try:
                path, _ = self.pathfinder.find_path(max_turns)
                drone.path = path
                self.pathfinder.reserve_path(path)
            except ValueError as e:
                raise ValueError(f"drone D{drone.id} {e}")

    def _return_color(self, zone: str) -> Any:
        """Return the terminal color code of a zone.

        Args:
            zone: Zone name.

        Returns:
            The color code, or the default one if the zone color is unknown.
        """
        colorZ: str = (self.zones[zone].color).upper()
        start: Colors = Colors.__members__.get(colorZ.upper(), Colors.DEFAULT)
        return start.value

    def build_output_lines(self) -> dict[int, str]:
        """Build the movements of each turn from the planned paths.

        Waiting drones are omitted. A drone entering a restricted zone
        appears on the previous turn as in flight on the connection.

        Returns:
            For each turn, in order, the space-separated movements.
        """

        moviments: dict[int, str] = {}
        turns: dict[int, list[str]] = defaultdict(list)
        for drone in self.drones:
            for (zone_a, _), (zone_b, turn_b) in zip(
                    drone.path, drone.path[1:]):
                if zone_a == zone_b:
                    continue

                color_a: str = self._return_color(zone_a)
                color_b: str = self._return_color(zone_b)
                end: str = Colors.END.value

                turns[turn_b].append(f"D{drone.id}-{color_b}{zone_b}{end}")
                if (self.zones[zone_b].type_zone == TypeZone.RESTRICTED):
                    turns[turn_b - 1].append(f'D{drone.id}-{color_a}{zone_a}'
                                             f'-{end}{color_b}{zone_b}{end}')

        order: dict[int, list[str]] = dict(sorted(turns.items()))

        for turn, mov in order.items():
            res: str = (" ").join(mov)
            moviments[turn] = res
        return moviments

    def run(self) -> None:
        """Plan the drones and print one line per turn.

        Raises:
            ValueError: If a drone has no path to the end zone.
        """
        self._plan_drones()
        res: dict[int, str] = self.build_output_lines()
        for turn, mov in res.items():
            print(f"Turn {turn}: {mov}")
