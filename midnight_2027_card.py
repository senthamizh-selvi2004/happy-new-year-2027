"""Midnight 2027, made entirely with code.
pip install pygame      then      python midnight_2027.py
R = replay, click = firework, Esc = quit
"""
import math
import os
import random
import pygame

W, H = 450, 800
SCENE = 600          # height of the sky and water; code panel sits below
HORIZON = 470
GOLD = (255, 176, 60)
PALETTE = [(255, 70, 90), (80, 130, 255), (255, 80, 170), (170, 100, 255), (255, 160, 60), (255, 235, 200)]
CAPTION = "// new year, new dreams, new reasons to smile!"


def make_glow(color, radius):
    s = pygame.Surface((radius * 2, radius * 2))
    for r in range(radius, 0, -1):
        k = (1 - r / radius) ** 2
        pygame.draw.circle(s, [int(c * k) for c in color], (radius, radius), r)
    pygame.draw.circle(s, color, (radius, radius), max(1, radius // 4))
    return s


def glow(target, color, pos, radius, cache={}):
    key = (tuple(c // 8 * 8 for c in color), radius)
    if key not in cache:
        cache[key] = make_glow(key[0], radius)
    target.blit(cache[key], (pos[0] - radius, pos[1] - radius), special_flags=pygame.BLEND_ADD)


PARTY = [(255, 80, 160), (50, 190, 235), (250, 190, 60), (150, 90, 235), (70, 120, 240)]


def balloon_sprite(color, r):
    """A glossy balloon: shading gets lighter toward the upper left."""
    s = pygame.Surface((r * 2 + 4, int(r * 2.7)), pygame.SRCALPHA)
    for i in range(r, 0, -1):
        k = 1 - i / r
        shade = [min(255, int(c * (.55 + .65 * k) + 90 * k ** 3)) for c in color]
        pygame.draw.ellipse(s, shade, (r + 2 - i - k * r * .25, r * 1.2 - i * 1.2 - k * r * .35, i * 2, i * 2.4))
    pygame.draw.ellipse(s, (255, 255, 255, 200), (r * .5, r * .45, r * .3, r * .55))
    pygame.draw.polygon(s, color, [(r + 2, r * 2.35), (r - 3, r * 2.65), (r + 7, r * 2.65)])
    return s


class Cracker:
    """Fine-lined starburst, like the fireworks on the card."""
    def __init__(self, x, y, color):
        self.x, self.y, self.color, self.age = x, y, color, 0.0
        self.rays = [(random.uniform(0, math.tau), random.uniform(.45, 1)) for _ in range(90)]
        self.size = random.uniform(65, 105)

    def draw(self, layer, dt):
        self.age += dt
        grow = 1 - math.exp(-3 * self.age)
        fade = max(0, 1 - self.age / 2.6)
        color = [int(c * fade) for c in self.color]
        for a, length in self.rays:
            r = self.size * length * grow
            dx, dy, drop = math.cos(a), math.sin(a), 10 * self.age ** 2
            end = (self.x + dx * r, self.y + dy * r + drop)
            start = (self.x + dx * r * .35, self.y + dy * r * .35 + drop * .5)
            pygame.draw.line(layer, [c // 2 for c in color], start, end)
            glow(layer, color, end, 3)


class Burst:
    def __init__(self, x, y, color):
        self.color, self.age = color, 0.0
        self.sparks = []
        for i in range(70):                       # rays of dots
            a = i / 70 * math.tau + random.uniform(-.03, .03)
            v = random.uniform(115, 150)
            self.sparks.append((x, y, math.cos(a) * v, math.sin(a) * v))

    def draw(self, layer, dt):
        self.age += dt
        fade = max(0, 1 - self.age / 2.4)
        for x, y, vx, vy in self.sparks:
            for tail in (1.0, .86, .72, .58, .44, .3):
                travel = (1 - math.exp(-2.0 * self.age * tail)) / 2.0
                pos = (x + vx * travel, y + vy * travel + 14 * self.age ** 2)
                color = [int(c * fade * tail) for c in self.color]
                glow(layer, color, pos, 4)


def dotted_number(text):
    """Turn text into a list of dot positions, ordered bottom to top."""
    font = pygame.font.SysFont("arialblack,impact", 150, bold=True)
    img = font.render(text, True, (255, 255, 255))
    scale = (W - 60) / img.get_width()
    img = pygame.transform.smoothscale(img, (int(img.get_width() * scale), int(img.get_height() * scale)))
    left, top = (W - img.get_width()) // 2, HORIZON - int(img.get_height() * .9)
    dots = [(left + x, top + y) for x in range(0, img.get_width(), 5)
            for y in range(0, img.get_height(), 5) if img.get_at((x, y)).a > 128]
    return sorted(dots, key=lambda p: -p[1])


def card_word(text, width, top, bottom, side):
    """Chunky 3D lettering: gradient face, cream rim, coloured depth, glitter."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LilitaOne-Regular.ttf")
    if os.path.exists(path):
        font = pygame.font.Font(path, 150)
    else:
        font = pygame.font.SysFont("arialblack,impact", 130, bold=True)

    def tinted(color):
        img = font.render(text, True, color).convert_alpha()
        return img.subsurface(img.get_bounding_rect()).copy()

    mask = tinted((255, 255, 255))
    size = (width, 90)
    face = pygame.transform.smoothscale(mask, size)
    shade = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(size[1]):
        k = y / size[1]
        pygame.draw.line(shade, [int(a + (b - a) * k) for a, b in zip(top, bottom)], (0, y), (width, y))
    for _ in range(width):                       # glitter
        shade.fill((255, 255, 255), (random.randrange(width), random.randrange(size[1]), 2, 2))
    face.blit(shade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    out = pygame.Surface((width + 12, size[1] + 18), pygame.SRCALPHA)
    deep = pygame.transform.smoothscale(tinted(side), size)
    rim = pygame.transform.smoothscale(tinted((255, 240, 210)), size)
    for d in range(12, 0, -1):                   # extruded depth
        out.blit(deep, (3 + d // 3, 3 + d))
    for dx in (-3, 0, 3):
        for dy in (-3, 0, 3):
            out.blit(rim, (3 + dx, 3 + dy))
    out.blit(face, (3, 3))
    return out


def fancy_line(text):
    """Script lettering with a gold gradient and a purple outline."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Pacifico-Regular.ttf")
    if os.path.exists(path):
        font = pygame.font.Font(path, 27)
    else:
        font = pygame.font.SysFont("segoescript,snellroundhand,brushscriptmt", 32, italic=True)
    face = font.render(text, True, (255, 255, 255)).convert_alpha()
    shade = pygame.Surface(face.get_size(), pygame.SRCALPHA)
    for y in range(face.get_height()):
        k = y / face.get_height()
        pygame.draw.line(shade, (255, int(250 - 80 * k), int(215 - 170 * k)), (0, y), (face.get_width(), y))
    face.blit(shade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    edge = font.render(text, True, (90, 25, 130))
    out = pygame.Surface((face.get_width() + 6, face.get_height() + 6), pygame.SRCALPHA)
    for dx in (0, 3, 6):
        for dy in (0, 3, 6):
            out.blit(edge, (dx, dy))
    out.blit(face, (3, 3))
    return out


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Midnight 2027")
    clock = pygame.time.Clock()

    mono = pygame.font.SysFont("consolas,menlo,dejavusansmono", 9)
    with open(__file__, encoding="utf-8") as f:
        source = [line.rstrip() for line in f if line.strip()]

    sky = pygame.Surface((W, SCENE))
    for y in range(SCENE):
        k = max(0, 1 - abs(y - HORIZON) / 260)
        pygame.draw.line(sky, (6 + int(22 * k), 8 + int(10 * k), 22 + int(16 * k)), (0, y), (W, y))

    digits = dotted_number("2027")
    city = [(random.uniform(0, W), HORIZON - abs(random.gauss(0, 9)), random.random()) for _ in range(420)]
    balloons = [[random.choice([random.uniform(20, 70), random.uniform(W - 70, W - 20)]),
                 SCENE + i * 55, random.choice(PALETTE[:5])] for i in range(10)]
    title = [card_word("HAPPY", 320, (185, 245, 255), (25, 150, 215), (190, 50, 120)),
             card_word("NEW", 260, (255, 190, 225), (235, 50, 145), (130, 20, 100)),
             card_word("YEAR", 285, (175, 215, 255), (60, 95, 230), (175, 45, 140))]
    # Balloon bunches along both edges, streamers and confetti
    sprites = [balloon_sprite(c, r) for c in PARTY for r in (17, 22, 27)]
    bunch = []
    for i in range(26):
        x = random.uniform(-12, 38) if i % 2 else random.uniform(W - 82, W - 32)
        bunch.append([x, random.uniform(0, SCENE + 80), random.choice(sprites), random.uniform(12, 30)])
    bits = [[random.uniform(0, W), random.uniform(0, SCENE), random.choice(PARTY),
             random.uniform(25, 70), i < 16] for i in range(110)]
    crackers, next_cracker = [], 1.0

    tagline = [fancy_line(x) for x in ("New year,", "new dreams,", "new reasons", "to smile!")]

    bursts, t, next_burst, running = [], 0.0, 3.0, True
    while running:
        dt = min(clock.tick(30) / 1000, .05)
        t += dt
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                running = False
            elif e.type == pygame.KEYDOWN and e.key == pygame.K_r:
                bursts, t, next_burst = [], 0.0, 3.0
                crackers, next_cracker = [], 1.0
                for i, b in enumerate(balloons):
                    b[1] = SCENE + i * 55
            elif e.type == pygame.MOUSEBUTTONDOWN and e.pos[1] < HORIZON:
                bursts.append(Burst(*e.pos, random.choice(PALETTE)))

        if t > next_burst:
            bursts.append(Burst(random.uniform(50, W - 50), random.uniform(90, 290), random.choice(PALETTE)))
            next_burst = t + random.uniform(.35, .8)
        bursts = [b for b in bursts if b.age < 2.4]

        if t > next_cracker:
            crackers.append(Cracker(random.uniform(40, W - 40), random.uniform(50, 230),
                                    random.choice([(255, 200, 90), (60, 220, 230), (200, 110, 255), (255, 100, 170)])))
            next_cracker = t + random.uniform(.6, 1.2)
        crackers = [c for c in crackers if c.age < 2.6]

        # Everything that glows goes on its own black layer
        layer = pygame.Surface((W, SCENE))
        for b in bursts:
            b.draw(layer, dt)
        for c in crackers:
            c.draw(layer, dt)
        for x, y, p in city:
            k = .35 + .25 * math.sin(t * 2 + p * 40)
            glow(layer, [int(c * k) for c in GOLD], (x, y), 3)

        # 2027 builds itself from the ground up
        shown = int(len(digits) * min(1, t / 4.5))
        for i, (x, y) in enumerate(digits[:shown]):
            k = .5 + .1 * math.sin(t * 5 + i)
            glow(layer, [int(c * k) for c in GOLD], (x, y), 5)
        for x, y in digits[max(0, shown - 40):shown] if t < 4.5 else []:
            glow(layer, (255, 230, 160), (x + random.uniform(-6, 6), y + random.uniform(-6, 6)), 6)

        # Balloons drift up the sides
        if t > 7:
            for b in balloons:
                b[1] -= 38 * dt
                if b[1] < -40:
                    b[1] = SCENE + 40
                x, y = b[0] + math.sin(t + b[0]) * 8, b[1]
                pygame.draw.line(layer, (90, 80, 60), (x, y + 18), (x + math.sin(t * 3 + y) * 4, y + 55))
                pygame.draw.ellipse(layer, [int(c * .7) for c in b[2]], (x - 14, y - 18, 28, 36))
                glow(layer, (150, 150, 150), (x - 5, y - 8), 6)

        # Bloom: blur by shrinking and enlarging, then add back
        small = pygame.transform.smoothscale(layer, (W // 8, SCENE // 8))
        layer.blit(pygame.transform.smoothscale(small, (W, SCENE)), (0, 0), special_flags=pygame.BLEND_ADD)

        frame = sky.copy()
        frame.blit(layer, (0, 0), special_flags=pygame.BLEND_ADD)

        # Water: mirrored, dimmed, rippling strips
        for y in range(HORIZON + 3, SCENE, 3):
            src = HORIZON - (y - HORIZON) * 2
            strip = frame.subsurface((0, max(0, src), W, 3)).copy()
            dim = int(150 * (1 - (y - HORIZON) / (SCENE - HORIZON))) + 30
            strip.fill((dim, dim, dim), special_flags=pygame.BLEND_MULT)
            frame.blit(strip, (math.sin(y * .35 + t * 3) * (y - HORIZON) * .06, y))

        for i, (x, y, color, speed, ribbon) in enumerate(bits):
            y = bits[i][1] = (y + speed * dt) % SCENE
            x += math.sin(t * 2 + i) * 10
            if ribbon:                            # curly streamer
                points = [(x + math.sin(j * .9 + t * 3 + i) * 6, y + j * 4) for j in range(10)]
                pygame.draw.lines(frame, color, False, points, 3)
            else:                                 # tumbling confetti
                pygame.draw.line(frame, color, (x, y), (x + math.cos(t * 5 + i) * 5, y + 4), 3)

        for b in bunch:
            b[1] -= b[3] * dt
            if b[1] < -90:
                b[1] = SCENE + 20
            x, y, sprite = b[0] + math.sin(t + b[0]) * 6, b[1], b[2]
            mid = x + sprite.get_width() / 2
            string = [(mid + math.sin(j * .8 + t * 2 + b[0]) * 3, y + sprite.get_height() + j * 6 - 3) for j in range(8)]
            pygame.draw.lines(frame, (200, 170, 110), False, string)
            frame.blit(sprite, (x, y))

        for i, word in enumerate(title):       # HAPPY, NEW, YEAR pop in, centred
            p = max(0, min(1, (t - 1.5 - i * .7) / .6))
            if p:
                k = 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2   # little overshoot
                img = pygame.transform.rotozoom(word, 0, max(.01, k))
                center = (W / 2, 72 + i * 103 + math.sin(t * 2 + i * .8) * 3)
                frame.blit(img, img.get_rect(center=center))

        for i, line in enumerate(tagline):     # four centred lines, like the card
            p = max(0, min(1, (t - 5 - i * .8) / .8))
            pos = (W / 2 - line.get_width() / 2, 462 + i * 32)
            frame.blit(line, pos, (0, 0, int(line.get_width() * p), line.get_height()))

        screen.fill((0, 0, 0))
        screen.blit(frame, (0, 0))

        # Scrolling source code, then the typed caption
        first = int(t * 5)
        for row in range(16):
            line = source[(first + row) % len(source)]
            color = (235, 90, 110) if line.lstrip().startswith(("def", "class", "for", "if", "import")) else (130, 140, 170)
            screen.blit(mono.render(line[:80], True, color), (12, SCENE + 12 + row * 10))
        typed = CAPTION[:max(0, int((t - 11) * 16))]
        screen.blit(mono.render(typed + ("_" if int(t * 2) % 2 else ""), True, (255, 205, 110)), (12, H - 22))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
