from models import Hub, Connection, TypeZone, MovimentCost
from collections import defaultdict
from heapq import heappop, heappush
from typing import Literal, Any


class PathFinder:
    def __init__(self, start_hub: Hub, end_hub: Hub,
                 connections: list[Connection], zones: dict[str, Hub]) -> None:
        self.zones: dict[str, Hub] = zones
        self.start_hub: Hub = start_hub
        self.end_hub: Hub = end_hub
        self.connections: list[Connection] = connections
        self.map: dict[str, list] = self._build_map()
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

            if (zone1.type_zone == TypeZone.BLOCKED or
                    zone2.type_zone == TypeZone.BLOCKED):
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

    def _has_zone_room(self, zone: str, turn: int) -> Any | Literal[True]:
        if zone == self.start_hub.name or zone == self.end_hub.name:
            return True
        return (self.reservation_zones[(zone, turn)] <
                self.capacities_zones[(zone)])

    def _has_link_room(self, a: str, b: str, turn: int) -> Any:

        pair: tuple[str, str] = self._get_key(a, b)

        return (self.reservation_connections[(pair, turn)] <
                self.capacities_connections[(pair)])

    def _reserve_zone(self, zone: str, first: int, last: int) -> None:
        if zone == self.start_hub.name or zone == self.end_hub.name:
            return
        else:
            for turn in range(first, last + 1):
                key: tuple[str, int] = (zone, turn)
                self.reservation_zones[key] = self.reservation_zones[key] + 1

    def _reserve_link(self, a: str, b: str, turn: int) -> None:
        key: tuple[tuple[str, str], int] = (
            self._get_key(a, b), turn)
        self.reservation_connections[key] += 1

    def reserve_path(self, path: list[tuple[str, int]]) -> None:
        for z1, z2 in zip(path, path[1:]):
            zone_a, turn_a = z1
            zone_b, turn_b = z2
            if zone_a == zone_b:
                self._reserve_zone(zone_a, turn_a, turn_b)
            else:
                if (self.zones[zone_b].type_zone == TypeZone.RESTRICTED):
                    self._reserve_link(zone_a, zone_b, turn_b - 1)
                else:
                    self._reserve_link(zone_a, zone_b, turn_b)
                self._reserve_zone(zone_b, turn_b, turn_b)

    def find_path(self, max_turns: int) -> tuple[list[tuple[str, int]], int]:
        parents: dict = {}
        queque: list[tuple[float, int, tuple[str, int], str]] = [
            (0, 0, ("", -1), self.start_hub.name)]
        visited: set = set()
        found = False

        while queque:
            current_cost, turn, parent_state,  current_hub = heappop(queque)

            if (current_hub, turn) in visited:
                continue

            if turn > max_turns:
                continue

            visited.add((current_hub, turn))
            parents[(current_hub, turn)] = parent_state

            if current_hub == self.end_hub.name:
                found = True
                break

            if self._has_zone_room(current_hub, turn + 1):
                new_cost: float = current_cost + MovimentCost.NORMAL.value
                heappush(queque, (new_cost, turn + 1,
                                  (current_hub, turn), current_hub))

            for neighbor in self.map[current_hub]:
                if not self._has_link_room(current_hub, neighbor[0], turn + 1):
                    continue

                if not self._has_zone_room(neighbor[0], turn + neighbor[1]):
                    continue

                new_cost1: float = current_cost + \
                    MovimentCost[self.zones[neighbor[0]].type_zone.name].value

                heappush(queque, (new_cost1, turn + neighbor[1],
                                  (current_hub, turn), neighbor[0]))

        if not found:
            raise ValueError("Without path")

        path: list[tuple[str, int]] = [(self.end_hub.name, turn)]
        parent: tuple[str, int] = (self.end_hub.name, turn)

        while parent != (self.start_hub.name, 0):
            parent = parents[parent]
            path.append(parent)
        path.reverse()
        return path, turn
