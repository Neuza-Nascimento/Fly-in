from models import Drone, Hub, Connection
import pygame


class Visualizer:
    def __init__(self, connections: Connection, zones: dict[str, Hub], drones: list[Drone], paths) -> None:
        self.zones: dict[str, Hub] = zones
        self.connections: Connection = connections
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
        

    def render(self) -> None:
        pass

    def run(self) -> None:
        pygame.init()
        screen = pygame.display.set_mode((800, ))
        pygame.display.set_caption("Visualizador de Grafos no Pygame")
        clock = pygame.time.Clock()

        grafo_surface = self.render()

        running = True
        while running:
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    running = False

        screen.fill((15, 23, 42))
        screen.blit(grafo_surface, (30, 30))
        pygame.display.flip()
        clock.tick(60)

        pygame.quit()
