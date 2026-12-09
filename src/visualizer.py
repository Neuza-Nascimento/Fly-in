import pygame
from models import Drone, Hub, Connection, Map
from typing import Any
from simulador import Simulator


class Visualizer:
    def __init__(self, sim: Simulator, map: Map) -> None:

        pygame.init()
        pygame.display.set_caption("Fly-in")

        self.zones: dict[str, Hub] = sim.zones
        self.connections: list[Connection] = sim.connections
        self.drones: list[Drone] = sim.drones
        self.start_hub = map.start_hub
        self.end_hub = map.end_hub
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

        self.coords: dict = self._get_coordenates()
        self.moviments = self._get_moviments()
        self.len_mov = len(self.moviments)

        self.screen: pygame.Surface = pygame.display.set_mode(
            (self.width, self.height))
        self.graph: pygame.Surface = self._draw_graph()

        self.font_title: pygame.font.Font = pygame.font.SysFont(
            "Arial", 30, bold=True)

        self.bg_image: Any = None
        self.drone_img: Any = None
        self.start_img: Any = None
        self.end_img: Any = None

        try:
            bg = pygame.image.load("assets/space.jpg").convert()
            self.bg_image = pygame.transform.smoothscale(
                bg, (self.width, self.height))
            dr = pygame.image.load("assets/drone.png").convert_alpha()
            self.drone_img = pygame.transform.smoothscale(
                dr, (20, 20))

        except Exception as e:
            print(f"Falha ao carregar imagem de fundo: {e}")

    def _get_moviments(self) -> dict[int, dict[str, list]]:
        movements: dict[int, dict[str, list]] = {}

        for drone in self.drones:
            for zone, turn in drone.path:
                movements.setdefault(turn, {}).setdefault(
                    zone, []
                ).append(drone.id)

        return movements
      
    def _get_coordenates(self) -> dict:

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

        positions: dict = {}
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
                width=4,
            )

        for name, zone in self.zones.items():
            center: tuple[str, str] = self.coords[name]
            ray = 20
            pygame.draw.circle(graph, self.color_map[zone.color], center, ray)
            pygame.draw.circle(graph, self.color_connecions,
                               center, ray, width=4)

        return graph

    def _draw_legend(self) -> None:

        legend = pygame.Rect(self.margin, self.height - self.margin -
                             self.space_info, self.width - (self.margin * 2),
                             self.space_info)
        pygame.draw.rect(self.graph, (22, 23, 38), legend)

        title = self.font_title.render(
            "Fly-in", True, self.color_map["magenta"])

        title_center: pygame.Rect = title.get_rect(
            midtop=(legend.centerx, legend.top + 10))

        self.graph.blit(title, title_center)

    def _draw_drones(self, turn=0) -> None:
        zones: dict[str, list] = self.moviments.get(turn, {})

        for zone, _ in zones.items():
            drone_rect = self.drone_img.get_rect(center=self.coords[zone])
            self.graph.blit(self.drone_img, drone_rect)

    def _render(self, turn) -> None:
        self.graph = self._draw_graph()
        self._draw_drones(turn)
        self._draw_legend()

    def run(self) -> None:
        clock = pygame.time.Clock()
        turn = 0
        print(turn)
        self._render(turn)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    # elif event.key == pygame.K_1:
                    #     print("pause/continue")

                    elif event.key == pygame.K_DOWN:
                        turn: int = max(0, turn - 1)
                        self._render(turn)
                        print(turn)

                    elif event.key == pygame.K_RIGHT:
                        turn: int = min(self.len_mov, turn + 1)
                        self._render(turn)
                        print(turn)

            if self.bg_image is None:
                self.screen.fill(((20, 24, 56)))
            else:
                self.screen.blit(self.bg_image, (0, 0))
            self.screen.blit(self.graph, (0, 0))

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()
