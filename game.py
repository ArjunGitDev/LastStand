import pygame
from player import Player
from hud import HUD


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.bounds = screen.get_rect()
        self.running = True
        self.shoot_requested = False

        self.wall_thickness = 20
        self.walls = [
            pygame.Rect(0, 0, self.bounds.width, self.wall_thickness),
            pygame.Rect(0, self.bounds.height - self.wall_thickness, self.bounds.width, self.wall_thickness),
            pygame.Rect(0, 0, self.wall_thickness, self.bounds.height),
            pygame.Rect(self.bounds.width - self.wall_thickness, 0, self.wall_thickness, self.bounds.height),
        ]

        self.collidable_objects = self.walls.copy()

        self.player = Player(self.bounds.centerx, self.bounds.centery)
        self.hud = HUD(self.player)


    def handle_events(self):
        self.shoot_requested = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.shoot_requested = True

    def update(self, dt):
        self.player.update(
            dt,
            self.walls,
            self.collidable_objects,
            self.shoot_requested
        )

    def draw(self):
        self.screen.fill((237, 232, 208))

        for wall in self.walls:
            pygame.draw.rect(self.screen, (0, 0, 0), wall)
        self.player.draw(self.screen)
        self.hud.draw(self.screen)

