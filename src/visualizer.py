from models import Drone, Hub, Connection, Map
import pygame


class Visualizer:
    def __init__(self, map: Map, drones: list[Drone]) -> None:
        self.zones: dict[str, Hub] = map.zones
        self.connections: Connection = map.connections
        self.drones: list[Drone] = drones
        self.color_map: dict[str, tuple[int, int, int]] = {
            "green": (34, 177, 76),
            "blue": (121, 188, 229),
            "red":   (251, 133, 135),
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
        self.width = 1200
        self.height = 800
        self.space_info = 100
        self.margin = 30

    def _get_coordenates(self) -> dict:

        width: int = self.width - (self.margin * 2) - self.space_info
        height: int = self.height - (self.margin * 2)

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
            positions[zone] = (int(round(px)), int(round(py)))

        return positions

    def _render(self) -> None:
        ...

    def run(self) -> None:
        pygame.init()
        screen: pygame.Surface = pygame.display.set_mode(
            (self.width, self.height))

        pygame.display.set_caption("Fly-in")
        clock = pygame.time.Clock()

        self._render()

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

                    if event.key == pygame.K_1:
                        print("pause/continue")

        screen.fill((15, 23, 42))
        # screen.blit(grafo_surface, (30, 30))
        pygame.display.flip()
        clock.tick(60)

        pygame.quit()
