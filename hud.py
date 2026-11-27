import pygame

class Bar:
    def __init__(self, label,get_progress, color, width=220, height=32, bg_color=(40,40,40)):
        self.label = label
        self.get_progress = get_progress
        self.color = color
        self.bg_color = bg_color
        self.width = width
        self.height = height

    def draw(self, screen, font, x, y):
        if self.get_progress() < 0.0:
            progress = 0.0
        elif self.get_progress() > 1.0:
            progress = 1.0
        else:
            progress = self.get_progress()

        label_surface = font.render(self.label, True, (20, 20, 20))
        screen.blit(label_surface, (x, y - label_surface.get_height() - 4))

        bg_rect = pygame.Rect(x, y, self.width, self.height)
        pygame.draw.rect(screen, self.bg_color, bg_rect)

        fill_rect = pygame.Rect(x, y, round(self.width * progress), self.height)

        pygame.draw.rect(screen, self.color, fill_rect)
        pygame.draw.rect(screen, (0, 0, 0), bg_rect, 2)

class HUD:
    def __init__(self, player):
        self.player = player

        self.font = pygame.font.SysFont(None, 20)
        self.cooldown_bars = [
            Bar("Cannon", self.cannon_progress, (0, 255, 0)),
            Bar("Dash", self.dash_progress, (0, 170, 255))
        ]

        self.bar_spacing = 50
        self.bottom_margin = 40
        self.player_offset = self.bottom_margin

    def cannon_progress(self):
        cannon = self.player.cannon
        return 1 - cannon.fire_timer / cannon.fire_rate

    def dash_progress(self):
        player = self.player

        if player.dash_timer > 0:
            return player.dash_timer / player.dash_duration

        return 1 - player.dash_cooldown_timer / player.dash_cooldown

    def draw_cooldown_bars(self, screen):
        total_width = (
                sum(bar.width for bar in self.cooldown_bars) + self.bar_spacing * (len(self.cooldown_bars) - 1)
        )

        x = (screen.get_width() - total_width) // 2

        for bar in self.cooldown_bars:
            y = screen.get_height() - self.bottom_margin - bar.height
            bar.draw(screen, self.font, x, y)
            x += bar.width + self.bar_spacing

    def draw(self, screen):
        self.draw_cooldown_bars(screen)


