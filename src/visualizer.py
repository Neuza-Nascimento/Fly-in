import pygame
from pygame.font import Font
from models import Drone, Hub, Connection, Map, TypeZone
from typing import Any


class Visualizer:
    def __init__(self, map: Map, drones: list[Drone]) -> None:

        pygame.init()
        pygame.display.set_caption("Fly-in")
        self.zones: dict[str, Hub] = map.zones
        self.connections: list[Connection] = map.connections
        self.drones: list[Drone] = drones
        self.start_hub: Hub = map.start_hub
        self.end_hub: Hub = map.end_hub
        self.color_map: dict[str, tuple[int, int, int]] = {
            "green": (34, 177, 76),
            "blue": (121, 188, 229),
            "red": (251, 133, 135),
            "yellow": (222, 209, 114),
            "orange": (221, 124, 65),
            "purple": (158, 105, 183),
            "black": (96, 96, 130),
            "brown": (120, 72, 40),
            "maroon": (128, 0, 0),
            "gold": (197, 184, 85),
            "darkred": (167, 85, 85),
            "violet": (203, 133, 226),
            "crimson": (213, 97, 121),
            "cyan": (103, 191, 177),
            "lime": (136, 200, 112),
            "magenta": (183, 56, 56),
            "rainbow": (255, 255, 255),
        }
        self.width = 1400
        self.height = 800
        self.space_info = 200
        self.margin = 30
        self.color_connecions = (238, 236, 227)
        self.coords: dict[str, tuple[int, int]] = self._get_coordenates()
        self.moviments: dict[int, dict[str | tuple[str, str], list[int]]] = (
            self._get_moviments())
        self.len_mov: int = len(self.moviments) - 1
        self.screen: pygame.Surface = pygame.display.set_mode((self.width,
                                                               self.height))
        self.font_title: Font = pygame.font.SysFont("Arial", 30,
                                                    bold=True)
        self.font_text: Font = pygame.font.SysFont("Arial", 15,
                                                   bold=False)
        self.font_turn: Font = pygame.font.SysFont("Arial", 20,
                                                   bold=False)
        self.font_id: Font = pygame.font.SysFont("Arial", 15, bold=True)
        self.bg_image: Any = None
        self.drone_img: Any = None
        self.start_img: Any = None
        self.end_img: Any = None

        try:
            bg = pygame.image.load("assets/space.jpg").convert()
            self.bg_image = pygame.transform.smoothscale(bg, (self.width,
                                                              self.height))
            dr = pygame.image.load("assets/drone.png").convert_alpha()
            self.drone_img = pygame.transform.smoothscale(dr, (30, 30))

            start = pygame.image.load("assets/start.png").convert_alpha()
            self.start_img = pygame.transform.smoothscale(start, (60, 60))

            end = pygame.image.load("assets/end.png").convert_alpha()
            self.end_img = pygame.transform.smoothscale(end, (60, 60))

        except Exception:
            pass

        self.graph: pygame.Surface = self._draw_graph()

    def _get_moviments(self) -> dict[int, dict[str |
                                               tuple[str, str], list[int]]]:
        last: int = max(t for d in self.drones for _, t in d.path)
        movements: dict[int, dict[str | tuple[str, str], list[int]]] = {
            t: {} for t in range(last + 1)
        }

        for drone in self.drones:
            events: dict[int, str | tuple[str, str]] = {}

            for (zone_a, _), (zone_b, turn_b) in zip(
                    drone.path, drone.path[1:]):
                if zone_a == zone_b:
                    continue
                events[turn_b] = zone_b
                if self.zones[zone_b].type_zone == TypeZone.RESTRICTED:
                    events[turn_b - 1] = (zone_a, zone_b)

            current: str | tuple[str, str] = drone.path[0][0]
            for turn in range(last + 1):
                current = events.get(turn, current)
                movements[turn].setdefault(current, []).append(drone.id)
        return movements

    def _get_coordenates(self) -> dict[str, tuple[int, int]]:

        width: int = self.width - (self.margin * 2)
        height: int = self.height - (self.margin * 2) - self.space_info

        sx: list[int] = [x.coord_x for x in self.zones.values()]
        sy: list[int] = [y.coord_y for y in self.zones.values()]

        min_x, max_x = min(sx), max(sx)
        min_y, max_y = min(sy), max(sy)

        scale_x: float = width / max(1, max_x - min_x)
        scale_y: float = height / max(1, max_y - min_y)

        scale: float = min(scale_x, scale_y)

        span_x: float = (max_x - min_x) * scale
        span_y: float = (max_y - min_y) * scale

        offset_x: float = (width - span_x) / 2
        offset_y: float = (height - span_y) / 2

        positions: dict[str, tuple[int, int]] = {}
        for zone, info in self.zones.items():
            px: float = self.margin + offset_x + (info.coord_x - min_x) * scale
            py: float = self.margin + offset_y + (info.coord_y - min_y) * scale
            positions[zone] = (int(px), int(py))

        return positions

    def _draw_graph(self) -> pygame.Surface:
        graph = pygame.Surface((self.width, self.height), pygame.SRCALPHA)

        for connection in self.connections:
            pygame.draw.line(
                graph,
                self.color_connecions,
                self.coords[connection.hub1.name],
                self.coords[connection.hub2.name],
                width=3)

        for name, zone in self.zones.items():
            center: tuple[int, int] = self.coords[name]

            if name == self.start_hub.name:
                graph.blit(self.start_img, self.start_img.get_rect(
                                center=center))
            elif name == self.end_hub.name:
                graph.blit(self.end_img, self.end_img.get_rect(
                                center=center))
            else:
                ray = 20
                pygame.draw.circle(graph, self.color_map[zone.color], center,
                                   ray)
                pygame.draw.circle(graph, self.color_connecions, center, ray,
                                   width=3)

        return graph

    def _draw_legend(self, turn: int) -> None:

        legend = pygame.Rect(
            self.margin,
            self.height - self.margin - self.space_info,
            self.width - (self.margin * 2),
            self.space_info)
        pygame.draw.rect(self.graph, (22, 23, 38), legend)

        title = self.font_title.render("Fly-in", True,
                                       self.color_map["purple"])

        title_center: pygame.Rect = title.get_rect(
            midtop=(legend.centerx, legend.top + 10))

        self.graph.blit(title, title_center)

        current_turn = self.font_turn.render(
            f"Turn: {turn}/{self.len_mov}", True, self.color_map["purple"])

        turn_center: pygame.Rect = current_turn.get_rect(
            topleft=(legend.left + 10, legend.top + 10))

        self.graph.blit(current_turn, turn_center)

        res: dict[str | tuple[str, str], list[int]] = self.moviments.get(turn,
                                                                         {})
        info_drones = []

        for drone in self.drones:
            for zone, ids in res.items():
                if drone.id in ids:
                    if isinstance(zone, tuple):
                        connection = f"{zone[0]}-{zone[1]}"
                        info_drones.append(f"Drone {drone.id}: {connection}")
                    else:
                        info_drones.append(f"Drone {drone.id}: {zone}")

        y: int = title_center.bottom + 10
        x: int = legend.left + 10

        column_width = 300
        line_spacing = 5

        for drone_info in info_drones:
            text = self.font_text.render(
                drone_info, True, self.color_map["cyan"])
            text_rect = text.get_rect(topleft=(x, y))

            if text_rect.bottom > legend.bottom - 5:
                x += column_width
                y = title_center.bottom + 10
                text_rect = text.get_rect(topleft=(x, y))

            if text_rect.right > legend.right - 5:
                break

            self.graph.blit(text, text_rect)
            y = text_rect.bottom + line_spacing

        instructions: list[str] = [
            "INSTRUCIONS",
            "----------------------",
            "SPACE: Simulate",
            "LEFT: advance",
            "RIGHT: retreat",
            "ESC: exit",
        ]

        y = title_center.bottom + 10
        x += column_width

        for instr_text in instructions:
            instr_surface = self.font_text.render(
                instr_text, True, self.color_map["purple"])
            instr_rect = instr_surface.get_rect(
                topleft=(x, y))

            self.graph.blit(instr_surface, instr_rect)
            y = instr_rect.bottom + line_spacing

        self.graph.blit(instr_surface, instr_rect)

    def _draw_drones(self, turn: int = 0) -> None:
        for pos, ids in self.moviments.get(turn, {}).items():
            if isinstance(pos, tuple):
                (ax, ay), (bx, by) = self.coords[pos[0]], self.coords[pos[1]]
                center: tuple[int, int] = ((ax + bx) // 2, (ay + by) // 2)
            else:
                center = self.coords[pos]
            self.graph.blit(self.drone_img, self.drone_img.get_rect(
                center=center))
            if pos in (self.start_hub.name, self.end_hub.name):
                continue
            text = self.font_id.render(
                 f"D{ids}", True, self.color_map["cyan"])
            cx, cy = center
            text_rect: pygame.Rect = text.get_rect(midbottom=(cx, cy - 25))
            self.graph.blit(text, text_rect)

    def _render(self, turn: int) -> None:
        self.graph = self._draw_graph()
        self._draw_drones(turn)
        self._draw_legend(turn)

    def run(self) -> None:
        clock = pygame.time.Clock()
        turn: int = 0
        playing: bool = False
        interval: int = 800
        last_step: int = pygame.time.get_ticks()
        self._render(turn)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    elif event.key == pygame.K_SPACE:
                        if not playing and turn >= self.len_mov:
                            turn = 0
                            self._render(turn)
                        playing = not playing
                        last_step = pygame.time.get_ticks()

                    elif event.key == pygame.K_LEFT:
                        playing = False
                        turn = max(0, turn - 1)
                        self._render(turn)

                    elif event.key == pygame.K_RIGHT:
                        playing = False
                        turn = min(self.len_mov, turn + 1)
                        self._render(turn)

            now: int = pygame.time.get_ticks()
            if playing and now - last_step >= interval:
                last_step = now
                if turn < self.len_mov:
                    turn += 1
                    self._render(turn)
                else:
                    playing = False

            if self.bg_image is None:
                self.screen.fill(((20, 24, 56)))
            else:
                self.screen.blit(self.bg_image, (0, 0))
            self.screen.blit(self.graph, (0, 0))

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
