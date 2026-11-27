import pygame
import math


class Player(pygame.sprite.Sprite):
    def __init__(self, start_x, start_y):
        super().__init__()



        self.image = pygame.Surface((20, 20), pygame.SRCALPHA)
        self.image.fill((18, 23, 47))
        self.rect = self.image.get_rect(center=(start_x, start_y))

        self.hitbox = self.rect.copy()
        self.position = pygame.Vector2(start_x, start_y)

        self.base_speed = 75.0
        self.speed = self.base_speed

        self.dash_speed = 225.0
        self.dash_duration = 2.75
        self.dash_cooldown = 10

        self.dash_timer = 0.0
        self.dash_cooldown_timer = 0.0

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

        shift_pressed = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]

        direction = pygame.Vector2(dx, dy)

        if direction.length_squared() > 0:
            direction.normalize_ip()

        self.dash_cooldown_timer = max(0.0, self.dash_cooldown_timer - dt)
        if shift_pressed and self.dash_timer <= 0 and self.dash_cooldown_timer <= 0:
            self.dash_timer = self.dash_duration
            self.dash_cooldown_timer = self.dash_cooldown

        if self.dash_timer > 0:
            self.speed = self.dash_speed
            self.dash_timer -= dt

        else:
            self.speed = self.base_speed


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

    def draw_cooldown_bar(self, screen):
        bar_width = 30
        bar_height = 5

        bar_rect = pygame.Rect(
            self.rect.centerx - bar_width // 2,
            self.rect.top - 30,
            bar_width,
            bar_height
        )

        pygame.draw.rect(screen, (40, 40, 40), bar_rect)

        cooldown_progress = 1 - (
                self.cannon.fire_timer / self.cannon.fire_rate
        )

        cooldown_progress = max(0, min(1, cooldown_progress))

        fill_width = round(bar_width * cooldown_progress)

        fill_rect = pygame.Rect(
            bar_rect.left,
            bar_rect.top,
            fill_width,
            bar_height
        )

        pygame.draw.rect(screen, (0, 255, 0), fill_rect)



    def update(self, dt, walls, collidable_objects, shoot_requested):
        self.update_movement(dt, walls)
        self.cannon.update(dt, collidable_objects, shoot_requested)

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        self.cannon.draw(screen)
        self.draw_cooldown_bar(screen)


class Cannon:
    def __init__(self, player):
        self.player = player
        self.original_image = pygame.Surface((6, 15), pygame.SRCALPHA)
        self.original_image.fill((100, 100, 100))
        self.image = self.original_image
        self.rect = self.image.get_rect()

        self.angle = 0.0
        self.rotation_speed = 100.0

        self.bullets = pygame.sprite.Group()

        self.fire_rate = 1.75
        self.fire_timer = 0.0

    def update(self, dt, collidable_objects, shoot_requested):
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

        self.bullets.update(dt, collidable_objects)
        self.fire_timer -= dt

        if shoot_requested and self.fire_timer <= 0:
            self.shoot(direction)
            self.fire_timer = self.fire_rate

    def shoot(self, direction):
        bullet_position = (
                pygame.Vector2(self.player.rect.center)
                + direction * (
                        self.player.rect.height / 2
                        + self.original_image.get_height()
                )
        )

        bullet = Bullet(bullet_position, direction, self.angle)
        self.bullets.add(bullet)

    def draw(self, screen):
        self.bullets.draw(screen)
        screen.blit(self.image, self.rect)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, position, direction, angle):
        super().__init__()

        original_image = pygame.Surface((5, 12), pygame.SRCALPHA)
        original_image.fill((255, 0, 0))

        self.image = pygame.transform.rotate(
            original_image,
            angle
        )

        self.rect = self.image.get_rect(center=position)

        self.position = pygame.Vector2(position)
        self.direction = pygame.Vector2(direction)

        self.speed = 500.0

    def update(self, dt, collidable_objects):
        self.position += self.direction * self.speed * dt

        self.rect.center = (
            round(self.position.x),
            round(self.position.y)
        )

        for obj in collidable_objects:
            if self.rect.colliderect(obj):
                self.kill()
                return
