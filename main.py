import pygame 
import random
import math


from settings import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(TITLE)

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 20)


# Create background stars
stars = []

for i in range(180):
    x = random.randint(0, WIDTH)
    y = random.randint(0, HEIGHT)
    size = random.randint(1, 2)

    stars.append((x, y, size))


# Ship starting position
ship_x = WIDTH / 2
ship_y = HEIGHT / 2

ship_speed = SHIP_SPEED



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

    ship_x += movement.x * ship_speed * dt    
    ship_y += movement.y * ship_speed * dt
        # Keep ship inside screen
    ship_x = max(SHIP_SIZE, min(WIDTH - SHIP_SIZE, ship_x))
    ship_y = max(SHIP_SIZE, min(HEIGHT - SHIP_SIZE, ship_y))

    # Draw background
    screen.fill(BACKGROUND)

    # Draw stars
    for x, y, size in stars:
                    pygame.draw.circle(screen, WHITE, (x, y), size)

    # Draw spaceship
    draw_ship(ship_x, ship_y, pygame.mouse.get_pos())

    # FPS counter
    fps_text = font.render(
     f"FPS: {int(clock.get_fps())}",
        True,
             WHITE    )

    screen.blit(fps_text, (15, 15))

    pygame.display.flip()


pygame.quit()