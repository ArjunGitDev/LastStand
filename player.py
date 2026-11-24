import pygame


class Player(pygame.sprite.Sprite):
    def __init__(self, start_x, start_y):
        super().__init__()

        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        self.image.fill((18, 23, 47))
        self.rect = self.image.get_rect(center=(start_x, start_y))

        self.hitbox = self.rect.copy()
        self.position = pygame.Vector2(start_x, start_y)

        self.speed = 75.0

        self.cannon = Cannon(self)

    def update_movement(self, dt, walls):
        keys = pygame.key.get_pressed()

        dx = 0
        dy = 0

        if keys[pygame.K_a]:
            dx -= 1
        if keys[pygame.K_d]:
            dx += 1
        if keys[pygame.K_w]:
            dy -= 1
        if keys[pygame.K_s]:
            dy += 1

        direction = pygame.Vector2(dx, dy)

        if direction.length_squared() > 0:
            direction.normalize_ip()

        velocity = direction * self.speed * dt

        self.position.x += velocity.x
        self.hitbox.centerx = round(self.position.x)

        for wall in walls:
            if self.hitbox.colliderect(wall):
                if velocity.x > 0:
                    self.hitbox.right = wall.left
                elif velocity.x < 0:
                    self.hitbox.left = wall.right

                self.position.x = self.hitbox.centerx

        self.position.y += velocity.y
        self.hitbox.centery = round(self.position.y)

        for wall in walls:
            if self.hitbox.colliderect(wall):
                if velocity.y > 0:
                    self.hitbox.bottom = wall.top
                elif velocity.y < 0:
                    self.hitbox.top = wall.bottom

                self.position.y = self.hitbox.centery

        self.rect.center = self.hitbox.center

    def update(self, dt, walls):
        self.update_movement(dt, walls)
        self.cannon.update(dt)

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        self.cannon.draw(screen)


class Cannon:
    def __init__(self, player):
        self.player = player

        self.original_image = pygame.Surface((6, 15), pygame.SRCALPHA)
        self.original_image.fill((100, 100, 110))

        self.image = self.original_image
        self.rect = self.image.get_rect()

        self.angle = 0.0
        self.rotation_speed = 100.0

    def update(self, dt):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_RIGHT]:
            self.angle -= self.rotation_speed * dt

        if keys[pygame.K_LEFT]:
            self.angle += self.rotation_speed * dt

        self.angle %= 360

        self.image = pygame.transform.rotate(
            self.original_image,
            self.angle
        )

        direction = pygame.Vector2(0, -1).rotate(-self.angle)

        offset_distance = (
            self.player.rect.height / 2
            + self.original_image.get_height() / 2
        )

        player_center = pygame.Vector2(self.player.rect.center)
        cannon_position = player_center + direction * offset_distance

        self.rect = self.image.get_rect(center=cannon_position)

    def draw(self, screen):
        screen.blit(self.image, self.rect)