"""
Dot evolution.   Install: pip install pygame     Run: python dot_evolution.py

Left click: move food     Right drag: draw obstacle
SPACE: fast forward       C: clear obstacles       R: restart
"""
import math
import random
import pygame

# ---------------- SETTINGS (change these) ----------------
FOOD_X, FOOD_Y = 800, 350   # where the food starts
WIDTH, HEIGHT = 1000, 700
START = (150, 350)          # where every dot begins each generation
POPULATION = 100
SPEED = 4                   # pixels per frame
GEN_FRAMES = 300            # length of one generation (300 = 5 seconds)
MUTATION = 1                # random change to a child's angle, in degrees
STARVE_AFTER = 3            # generations without food before death
OLD_AGE = 5                 # from this age, a dot may die
OLD_DEATH_CHANCE = 0.5
FOOD_R, DOT_R, WALL_W = 15, 4, 6
TOP_BAR = 40
# ---------------------------------------------------------


class Dot:
    def __init__(self, angle=None):
        # The angle is the dot's only "gene". New dots get a random one.
        self.angle = random.uniform(0, 360) if angle is None else angle % 360
        self.age = 0
        self.hungry = 0
        self.reset()

    def reset(self):
        self.x, self.y = START
        self.vx = math.cos(math.radians(self.angle)) * SPEED
        self.vy = math.sin(math.radians(self.angle)) * SPEED
        self.ate = False
        self.best = float("inf")   # closest it got to the food
        self.ate_at = GEN_FRAMES   # frame it ate (lower is better)

    def move(self, walls, food, frame):
        if self.ate:
            return
        self.x += self.vx
        self.y += self.vy

        # bounce off the screen edges
        if self.x < DOT_R or self.x > WIDTH - DOT_R:
            self.vx *= -1
            self.x = max(DOT_R, min(WIDTH - DOT_R, self.x))
        if self.y < TOP_BAR + DOT_R or self.y > HEIGHT - DOT_R:
            self.vy *= -1
            self.y = max(TOP_BAR + DOT_R, min(HEIGHT - DOT_R, self.y))

        # bounce off drawn walls
        for a, b in walls:
            bounce(self, a, b)

        d = math.dist((self.x, self.y), food)
        self.best = min(self.best, d)
        if d <= FOOD_R + DOT_R:
            self.ate = True
            self.ate_at = frame

    def score(self):
        """Sorting key: fed dots first (fastest first), then closest."""
        return (not self.ate, self.ate_at, self.best)


def bounce(dot, a, b):
    """If the dot touches wall segment a-b, push it out and reflect it."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return
    t = max(0, min(1, ((dot.x - ax) * dx + (dot.y - ay) * dy) / length2))
    nx, ny = dot.x - (ax + t * dx), dot.y - (ay + t * dy)
    dist = math.hypot(nx, ny)
    reach = DOT_R + WALL_W / 2
    if 0 < dist < reach:
        nx, ny = nx / dist, ny / dist
        dot.x += nx * (reach - dist)
        dot.y += ny * (reach - dist)
        dot_product = dot.vx * nx + dot.vy * ny
        if dot_product < 0:   # only reflect if moving into the wall
            dot.vx -= 2 * dot_product * nx
            dot.vy -= 2 * dot_product * ny


def average_angle(a, b):
    """Average two directions. A plain (350 + 10) / 2 gives 180, which is backwards."""
    diff = (b - a + 180) % 360 - 180
    return a + diff / 2


def next_generation(dots):
    for d in dots:
        d.age += 1
        d.hungry = 0 if d.ate else d.hungry + 1

    alive = [d for d in dots
             if d.hungry < STARVE_AFTER
             and not (d.age >= OLD_AGE and random.random() < OLD_DEATH_CHANCE)]
    alive.sort(key=Dot.score)

    # Pair neighbours in the ranking: best with 2nd best, 3rd with 4th, ...
    children = [Dot(average_angle(a.angle, b.angle) + random.gauss(0, MUTATION))
                for a, b in zip(alive[::2], alive[1::2])]

    # Keep room for all children and at least 5 random newcomers
    survivors = alive[:max(0, POPULATION - len(children) - 5)]
    new_dots = survivors + children
    new_dots += [Dot() for _ in range(POPULATION - len(new_dots))]

    for d in new_dots:
        d.reset()
    return new_dots


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Dot Evolution")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 28)

    def fresh():
        return [Dot() for _ in range(POPULATION)], 1, 0, 0.0, 0.0

    dots, generation, frame, accuracy, best_acc = fresh()
    food = (FOOD_X, FOOD_Y)
    walls, last_point, fast = [], None, False

    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN:
                if e.button == 1 and e.pos[1] > TOP_BAR:
                    food = e.pos
                elif e.button == 3:
                    last_point = e.pos
            elif e.type == pygame.MOUSEMOTION and last_point:
                if math.dist(last_point, e.pos) >= 8:
                    walls.append((last_point, e.pos))
                    last_point = e.pos
            elif e.type == pygame.MOUSEBUTTONUP and e.button == 3:
                last_point = None
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    fast = not fast
                elif e.key == pygame.K_c:
                    walls.clear()
                elif e.key == pygame.K_r:
                    dots, generation, frame, accuracy, best_acc = fresh()

        for _ in range(10 if fast else 1):
            for d in dots:
                d.move(walls, food, frame)
            frame += 1
            if frame >= GEN_FRAMES:
                accuracy = 100 * sum(d.ate for d in dots) / len(dots)
                best_acc = max(best_acc, accuracy)
                dots = next_generation(dots)
                generation += 1
                frame = 0

        screen.fill((20, 20, 30))
        for a, b in walls:
            pygame.draw.line(screen, (200, 200, 210), a, b, WALL_W)
        pygame.draw.circle(screen, (80, 220, 100), food, FOOD_R)
        for d in dots:
            color = (255, 210, 60) if d.ate else (90, 160, 255)
            pygame.draw.circle(screen, color, (int(d.x), int(d.y)), DOT_R)
        pygame.draw.rect(screen, (40, 40, 55), (0, 0, WIDTH, TOP_BAR))
        text = (f"Generation {generation}    Accuracy (last gen): {accuracy:.0f}%    "
                f"Best: {best_acc:.0f}%    {'FAST' if fast else ''}")
        screen.blit(font.render(text, True, (255, 255, 255)), (12, 11))
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()