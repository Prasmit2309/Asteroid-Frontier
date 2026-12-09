import pygame 
import random
import math


from settings import *

pygame.init()
pygame.mouse.set_visible(False)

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

# ship rotation and movement
ship_angle = 0
ship_rotation_speed = 360
ship_velocity = pygame.Vector2(0, 0)

# ship acceleration
SHIP_ACCELERATION = 500
SHIP_MAX_SPEED = 600
SHIP_FRICTION = 0.98

# Shooting
projectiles = []
PROJECTILE_SPEED = 900
SHOOT_COOLDOWN = 0.25
shoot_timer = 0

# Combat statistics
score = 0
shots_fired = 0
shots_hit = 0

# Effects
particles = []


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


# Projectiles 

class Projectile:

    def __init__(self, x, y, angle):

        self.x = x        
        self.y = y        
        self.radius = 4
        self.life = 1.5

        angle_rad = math.radians(angle)

        self.velocity = pygame.Vector2(
         math.sin(angle_rad) * PROJECTILE_SPEED,
         -math.cos(angle_rad) * PROJECTILE_SPEED        
     )

    def update(self, dt):

        self.x += self.velocity.x * dt        
        self.y += self.velocity.y * dt
        self.life -= dt
    def draw(self, surface, camera_x, camera_y):

        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)

        pygame.draw.circle(
        surface,CYAN,(screen_x, screen_y),self.radius)


# PARTICLE CLASS

class Particle:

    def __init__(self, x, y):

        self.x = x        
        self.y = y
        self.velocity = pygame.Vector2(
        random.uniform(-180, 180),
        random.uniform(-180, 180)
        )

        self.radius = random.randint(2, 5)
        self.life = random.uniform(0.4, 0.9)

    def update(self, dt):

        self.x += self.velocity.x * dt        
        self.y += self.velocity.y * dt
        self.life -= dt
    def draw(self, surface, camera_x, camera_y):

        if self.life <= 0:
                        return
        screen_x = int(self.x - camera_x)
        screen_y = int(self.y - camera_y)

        size = max(1, int(self.radius * self.life))

        pygame.draw.circle(
        surface,
        (255, 170, 70),
        (screen_x, screen_y),
        size
        )


# CREATE EXPLOSION

def create_explosion(x, y):

    for i in range(15):
        particles.append(Particle(x, y))


# FIRE PROJECTILE

def fire_projectile(x, y, angle):

    angle_rad = math.radians(angle)

    start_x = x + math.sin(angle_rad) * SHIP_SIZE    
    start_y = y - math.cos(angle_rad) * SHIP_SIZE
    return Projectile(start_x, start_y, angle)


# UPDATE COMBAT

def update_combat(dt):

    global score, shots_hit

    for projectile in projectiles[:]:

        projectile.update(dt)

        if projectile.life <= 0:
            projectiles.remove(projectile)
            continue

        for asteroid in asteroids[:]:

            distance = math.hypot(
                projectile.x - asteroid.x,
                projectile.y - asteroid.y
            )

            if distance >= projectile.radius + asteroid.radius:
                continue

            projectiles.remove(projectile)
            asteroids.remove(asteroid)

            # Award points
            score += 10
            shots_hit += 1

            # Create explosion
            create_explosion(
                asteroid.x,
                asteroid.y
            )

            # Split large asteroids
            if asteroid.radius > 30:

                new_radius = asteroid.radius // 2

                for i in range(2):

                    new_asteroid = Asteroid(
                        asteroid.x + random.randint(-15, 15),
                        asteroid.y + random.randint(-15, 15),
                        new_radius
                    )

                    asteroids.append(new_asteroid)

            break

    return score, shots_hit

# UPDATE PARTICLES

def update_particles(dt):

    for particle in particles[:]:

        particle.update(dt)

        if particle.life <= 0:
            particles.remove(particle)


# DRAW PROJECTILES

def draw_projectiles():

    for projectile in projectiles:
     projectile.draw(screen, camera_x, camera_y)


# DRAW PARTICLES

def draw_particles():

    for particle in particles:
     particle.draw(screen, camera_x, camera_y)

# create the asteroids
asteroids = []

for i in range(1000):
     x = random.randint(0, WORLD_WIDTH)
     y = random.randint(0, WORLD_HEIGHT)
     radius = random.randint(18,55)
     asteroids.append(Asteroid(x, y, radius))
    

def draw_ship(x, y, angle):

    points = [
        (0, -SHIP_SIZE),
        (-13, 14),
        (0, 8),
        (13, 14)
    ]

    rotated_points = []

    angle_rad = math.radians(angle)

    for px, py in points:

        rx = px * math.cos(angle_rad) - py * math.sin(angle_rad)
        ry = px * math.sin(angle_rad) + py * math.cos(angle_rad)

        rotated_points.append((
            int(x + rx),
            int(y + ry)
        ))

    pygame.draw.polygon(screen, CYAN, rotated_points)
    pygame.draw.polygon(screen, WHITE, rotated_points, 2)


running = True
while running:

    dt = clock.tick(FPS) / 1000

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

         if event.key == pygame.K_r and game_over:

            # Reset player
            ship_x = WORLD_WIDTH / 2
            ship_y = WORLD_HEIGHT / 2
            ship_velocity = pygame.Vector2(0, 0)
            ship_angle = 0

            # Reset health
            health = MAX_HEALTH
            invulnerability_timer = 0

            # Reset game
            game_over = False
            score = 0

            # Clear objects
            projectiles.clear()
            particles.clear()




 # Keyboard movement
    keys = pygame.key.get_pressed()

    # Shooting 
    if not game_over:

        if shoot_timer > 0:
            shoot_timer -= dt
    if keys[pygame.K_SPACE] and shoot_timer <= 0:

        projectiles.append(
        fire_projectile(
        ship_x,
        ship_y,
        ship_angle            
            )
        )

        shots_fired += 1
        shoot_timer = SHOOT_COOLDOWN

 # Get mouse position
    mouse_x, mouse_y = pygame.mouse.get_pos()

 # Calculate direction towards mouse
    dx = mouse_x - WIDTH / 2
    dy = mouse_y - HEIGHT / 2

 # Rotate ship towards mouse
    ship_angle = math.degrees(math.atan2(dx, -dy))
    
 # Forward acceleration
    if keys[pygame.K_w]:

     angle_rad = math.radians(ship_angle)

     acceleration_x = math.sin(angle_rad) * SHIP_ACCELERATION    
     acceleration_y = -math.cos(angle_rad) * SHIP_ACCELERATION
     ship_velocity.x += acceleration_x * dt    
     ship_velocity.y += acceleration_y * dt
    # Limit maximum speed
    if ship_velocity.length() > SHIP_MAX_SPEED:
            ship_velocity.scale_to_length(SHIP_MAX_SPEED)

     # Apply friction
    else:
        ship_velocity *= SHIP_FRICTION ** (dt * 60)

 # Move ship
    ship_x += ship_velocity.x * dt
    ship_y += ship_velocity.y * dt
    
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

    # Combat updates
    
    if not game_over:

        update_combat(dt)

        update_particles(dt)

    

    # Draw stars
    
    for x, y, size in stars:
     pygame.draw.circle(
        screen,
        WHITE,
        (x, y),
        size
    )

    # Draw asteroids
    for asteroid in asteroids:
     asteroid.draw(screen, camera_x, camera_y)

    draw_projectiles()
    draw_particles()

    # Draw spaceship
    draw_ship(WIDTH / 2, HEIGHT / 2, ship_angle)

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


    #score
    score_text = font.render(
    f"Score: {score}",
    True,
    WHITE
    )

    screen.blit(score_text, (15, 75))



    # FPS counter
    fps_text = font.render(
     f"FPS: {int(clock.get_fps())}",
        True,
             WHITE    )

    screen.blit(fps_text, (15, 15))


    #position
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