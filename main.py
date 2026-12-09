import pygame 
import random
import math


from settings import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)


# create background stars
stars = []

for i in range(180):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    size = random.randint(1, 2)

    stars.append((x, y, size))


     


# ship starting position
ship_x = WORLD_WIDTH / 2
ship_y = WORLD_HEIGHT / 2

ship_speed = SHIP_SPEED

# player health
health = MAX_HEALTH
invulnerability_timer = 0
game_over = False


class Asteroid:

 def __init__(self, x, y, radius):
        self.x = x        
        self.y = y        
        self.radius = radius
        self.angle = random.uniform(0, 360)
        self.rotation_speed = random.uniform(-30, 30)

        self.speed_x = random.uniform(-15, 15)
        self.speed_y = random.uniform(-15, 15)

        self.color = random.choice([
            (100, 105, 120),
            (125, 115, 105),
            (85, 95, 110)
        ])

        self.points = []
        for i in range(10):
            angle = (i / 10) * math.pi * 2
            distance = radius * random.uniform(0.75, 1.15)
            px = math.cos(angle) * distance            
            py = math.sin(angle) * distance
            self.points.append((px, py))

 def update(self, dt):
        self.x += self.speed_x * dt
        self.y += self.speed_y * dt
        self.angle += self.rotation_speed * dt

        # Wrap around screen edges
        if self.x < -self.radius:
            self.x = WORLD_WIDTH + self.radius
        elif self.x > WORLD_WIDTH + self.radius:
            self.x = -self.radius

        if self.y < -self.radius:
            self.y = WORLD_HEIGHT + self.radius
        elif self.y > WORLD_HEIGHT + self.radius:
            self.y = -self.radius
    
 def draw(self, surface, camera_x, camera_y):

    rotated_points = []

    angle = math.radians(self.angle)

    for px, py in self.points:
            rx = px * math.cos(angle) - py * math.sin(angle)
            ry = px * math.sin(angle) + py * math.cos(angle)
            rotated_points.append((
            int(self.x + rx - camera_x),
            int(self.y + ry - camera_y) ))

    pygame.draw.polygon(surface, self.color, rotated_points)
    pygame.draw.polygon(surface, (160, 165, 180), rotated_points, 2)

# create the asteroids
asteroids = []

for i in range(1000):
     x = random.randint(0, WORLD_WIDTH)
     y = random.randint(0, WORLD_HEIGHT)
     radius = random.randint(18,55)
     asteroids.append(Asteroid(x, y, radius))
    

def draw_ship(x, y, mouse_pos):

    dx = mouse_pos[0] - x
    dy = mouse_pos[1] - y

    angle = math.atan2(dy, dx) + math.pi / 2

    points = [
        (0, -SHIP_SIZE),
        (-13, 14),
        (0, 8),
        (13, 14)
    ]

    rotated_points = []

    for px, py in points:
        rx = px * math.cos(angle) - py * math.sin(angle)
        ry = px * math.sin(angle) + py * math.cos(angle)

        rotated_points.append((int(x + rx), int(y + ry)))

    if len(rotated_points) >= 3:
        pygame.draw.polygon(screen, CYAN, rotated_points)
        pygame.draw.polygon(screen, WHITE, rotated_points, 2)



running = True
while running:

    dt = clock.tick(FPS) / 1000

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False
    # Keyboard movement
    keys = pygame.key.get_pressed()

    move_x = 0
    move_y = 0

    if keys[pygame.K_w]:
        move_y -= 1

    if keys[pygame.K_s]:
        move_y += 1

    if keys[pygame.K_a]:
        move_x -= 1

    if keys[pygame.K_d]:
        move_x += 1

    # Prevent diagonal movement being faster
    movement = pygame.Vector2(move_x, move_y)

    if movement.length() > 0:
        movement = movement.normalize()

    if not game_over:

        ship_x += movement.x * ship_speed * dt    
        ship_y += movement.y * ship_speed * dt
    
    # Keep ship inside screen
    ship_x = max(SHIP_SIZE, min(WORLD_WIDTH - SHIP_SIZE, ship_x))
    ship_y = max(SHIP_SIZE, min(WORLD_HEIGHT - SHIP_SIZE, ship_y))

    # camera follows ship
    
    camera_x = max(0,min(ship_x - WIDTH / 2, WORLD_WIDTH - WIDTH))
    camera_y = max(0,min(ship_y - HEIGHT / 2, WORLD_HEIGHT - HEIGHT))
    

    # Draw background
    screen.fill(BACKGROUND)

    #asteroids update and check collisions:

    if not game_over:

        for asteroid in asteroids:
         asteroid.update(dt)

    # Reduce damage cooldown
    if invulnerability_timer > 0:
        invulnerability_timer -= dt
    # Check collisions
    for asteroid in asteroids:

     distance = math.hypot(
     ship_x - asteroid.x,
     ship_y - asteroid.y
        )

     if distance < SHIP_SIZE + asteroid.radius:

            if invulnerability_timer <= 0:

                health -= COLLISION_DAMAGE                
                invulnerability_timer = DAMAGE_COOLDOWN
            
                if health <= 0:
                    health = 0
                    game_over = True
                    break

    

    # Draw stars
    
    for x, y, size in stars:
     pygame.draw.circle(
        screen,
        WHITE,
        (x, y),
        size
    )

    # Draw asteroids
    for Asteroid in asteroids:
     Asteroid.draw(screen, camera_x, camera_y)

    # Draw spaceship
    draw_ship(WIDTH / 2, HEIGHT / 2, pygame.mouse.get_pos())

    # Health bar
    pygame.draw.rect(
    screen,
    (70, 20, 20),
        (15, 80, 250, 22)
            )

    pygame.draw.rect(
     screen,
    (50, 220, 100),
        (15, 80, 250 * (health / MAX_HEALTH), 22)
            )

    pygame.draw.rect(
        screen,
        WHITE,
        (15, 80, 250, 22),
        2
        )

    health_text = font.render(
        f"Health: {health}/{MAX_HEALTH}",
        True,
            WHITE)

    screen.blit(health_text, (15, 108))



    # FPS counter
    fps_text = font.render(
     f"FPS: {int(clock.get_fps())}",
        True,
             WHITE    )

    screen.blit(fps_text, (15, 15))

    position_text = font.render(
     f"X: {int(ship_x)}  Y: {int(ship_y)}",
      True,
       WHITE
      )

    screen.blit(position_text, (15, 45))

 # Game over screen
    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))

        screen.blit(overlay, (0, 0))

        game_over_text = pygame.font.SysFont(
            "Arial", 65, bold=True
        ).render("GAME OVER", True, (255, 70, 70))

        restart_text = font.render(
            "Press R to restart",
            True,
            WHITE
        )

        screen.blit(
            game_over_text,
            game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
        )

        screen.blit(
            restart_text,
            restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 35))
        )
    

    pygame.display.flip()


pygame.quit()