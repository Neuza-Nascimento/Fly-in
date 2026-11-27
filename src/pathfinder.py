from models import Hub, Connection, TypeZone
from collections import defaultdict
from heapq import heappop, heappush
from typing import Literal, Any
# Um turno é uma linha do output (turno 1, 2, 3...).
# Um movimento que parte no turno t com duração d chega no turno t + d - 1.
# Duração 1: parte e chega no mesmo turno.
# Duração 2: no turno t está na conexão, e chega no turno t + 1.
# O movimento seguinte só pode partir a partir do turno chegada + 1.
# A conexão só fica ocupada no turno t. No turno em que o drone chega, a
#           conexão já está livre.
# A zona de destino fica ocupada desde o turno de chegada até ao turno
#           anterior ao da partida seguinte.
# Um drone em voo não ocupa nenhuma zona.


class PathFinder:
    def __init__(self, start_hub: Hub, end_hub: Hub,
                 connections: list[Connection], zones: dict[str, Hub]) -> None:
        self.zones: dict[str, Hub] = zones
        self.start_hub: Hub = start_hub
        self.end_hub: Hub = end_hub
        self.connections: list[Connection] = connections
        # self.moviments: dict[drone_id, list[tuple[from, to, turn,
        #                                       duraction(1/2)]]]
        # self.moviments: dict[str, list[tuple[str, str, int, int]]] = []
        self.map: dict[str, list] = self._build_map()
        # self.reservation_zones: dict[tuple[name_zona, turn], n_drones]
        self.path: list = []
        self.reservation_zones: dict[tuple[str, int], int] = defaultdict(
            int)
        self.reservation_connections: dict[tuple[
            tuple[str, str], int], int] = defaultdict(int)
        self.capacities_connections: dict = {}
        self.capacities_zones: dict = {}
        self._init_capacities()

    def _build_map(self) -> dict[str, list]:
        map: dict[str, list] = {name: [] for name in self.zones.keys()}

        for connection in self.connections:
            zone1: Hub = connection.hub1
            zone2: Hub = connection.hub2
            capacity: int = connection.max_link

            if zone1.type_zone == "blocked" or zone2.type_zone == "blocked":
                continue

            map[zone1.name].append(
                (zone2.name, self._get_entry_cost(zone2), capacity))
            map[zone2.name].append(
                (zone1.name, self._get_entry_cost(zone1), capacity))

        return map

    def _get_entry_cost(self, zone: Hub) -> int:
        return 2 if zone.type_zone == TypeZone.RESTRICTED else 1

    def _get_key(self, zone1: str, zone2: str) -> tuple[str, str]:
        return (zone1, zone2) if zone1 < zone2 else (zone2, zone1)

    def _init_capacities(self) -> None:

        for connection in self.connections:
            key: tuple[str, str] = self._get_key(
                connection.hub1.name, connection.hub2.name)
            self.capacities_connections[key] = connection.max_link

        for name, value in self.zones.items():
            self.capacities_zones[name] = value.max_drones

    def has_zone_room(self, zone: str, turn: int) -> Any | Literal[True]:
        if zone == self.start_hub.name or zone == self.end_hub.name:
            return True
        return (self.reservation_zones[(zone, turn)] <
                self.capacities_zones[(zone)])

    def has_link_room(self, a: str, b: str, turn: int) -> Any:

        pair: tuple[str, str] = self._get_key(a, b)

        return (self.reservation_connections[(pair, turn)] <
                self.capacities_connections[(pair)])

    def reserve_zone(self, zone: str, first: int, last: int) -> None:
        if zone == self.start_hub.name or zone == self.end_hub.name:
            return
        else:
            for turn in range(first, last + 1):
                key: tuple[str, int] = (zone, turn)
                self.reservation_zones[key] = self.reservation_zones[key] + 1

    def reserve_link(self, a: str, b: str, turn: int) -> None:
        key: tuple[tuple[str, str], int] = (
            self._get_key(a, b), turn)
        self.reservation_connections[key] += 1

    def find_path(self) -> list[str]:
        costs: dict[str, float] = {
            key: float("inf") for key in self.zones.keys()}
        costs[self.start_hub.name] = 0
        parents: dict = {}
        queque: list[tuple[float, str]] = [(0, self.start_hub.name)]

        while queque:
            current_cost, current_hub = heappop(queque)
            if current_cost > costs[current_hub]:
                continue
            if current_hub == self.end_hub.name:
                break
            for neighbor in self.map[current_hub]:
                new_cost = current_cost + neighbor[1]
                if new_cost < costs[neighbor[0]]:
                    costs[neighbor[0]] = new_cost
                    parents[neighbor[0]] = current_hub
                    heappush(queque, (new_cost, neighbor[0]))

        if costs[self.end_hub.name] == float("inf"):
            raise ValueError("Without path")

        path: list[str] = [self.end_hub.name]
        parent: str = self.end_hub.name

        while parent != self.start_hub.name:
            parent = parents[parent]
            path.append(parent)
        path.reverse()
        print(path)
        return path
