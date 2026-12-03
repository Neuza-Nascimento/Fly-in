from models import Map, Hub, Drone, TypeZone
from pathfinder import PathFinder
from collections import defaultdict


class Simulator:
    def __init__(self, map: Map) -> None:
        self.number_drones: int = map.number_drones
        self.zones: dict[str, Hub] = map.zones
        self.number_zones: int = len(map.zones)
        self.pathfinder = PathFinder(map.start_hub, map.end_hub,
                                     map.connections, self.zones)
        self.drones: list[Drone] = [Drone(id=i)
                                    for i in range(1, self.number_drones + 1)]

    def _plan_drones(self) -> None:
        max_turns: int = 2 * self.number_zones + self.number_drones
        for drone in self.drones:
            try:
                path, _ = self.pathfinder.find_path(max_turns)
                drone.path = path
                self.pathfinder.reserve_path(path)
            except ValueError as e:
                raise ValueError(f"drone D{drone.id} {e}")

    def build_output_lines(self) -> list[str]:

        moviments: list[str] = []
        turns: dict[int, list] = defaultdict(list)
        for drone in self.drones:
            for (zone_a, _), (zone_b, turn_b) in zip(
                    drone.path, drone.path[1:]):
                if zone_a == zone_b:
                    continue
                turns[turn_b].append(f"D{drone.id}-{zone_b}")
                if (self.zones[zone_b].type_zone == TypeZone.RESTRICTED):
                    turns[turn_b - 1].append(f'D{drone.id}-{zone_a}-{zone_b}')

        order: dict[int, list] = dict(sorted(turns.items()))

        for mov in order.values():
            res: str = (" ").join(mov)
            moviments.append(res)
        return moviments

    # def build_output_lines(self) -> list[str]:
    #     max_turns: int = 2 * self.number_zones + self.number_drones
    #     moviments: list[str] = []
    #     turns: dict[int, list] = {t: [] for t in range(1, max_turns + 1)}
    #     for drone in self.drones:
    #         for (zone_a, _), (zone_b, turn_b) in zip(
    #                 drone.path, drone.path[1:]):
    #             if zone_a == zone_b:
    #                 continue
    #             turns[turn_b].append(f"D{drone.id}-{zone_b}")
    #             if (self.zones[zone_b].type_zone == TypeZone.RESTRICTED):
    #               turns[turn_b - 1].append(f'D{drone.id}-{zone_a}-{zone_b}')

    #     turn: dict[int, list] = {t: z for t, z in turns.items() if z != []}

    #     for mov in turn.values():
    #         res: str = (" ").join(mov)
    #         moviments.append(res)
    #     return moviments

    def run(self) -> None:
        self._plan_drones()
        res: list[str] = self.build_output_lines()
        for turn in res:
            print(turn)
