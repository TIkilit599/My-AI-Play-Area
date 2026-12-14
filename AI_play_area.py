import pygame
import random
import json
from ai import s_w, s_h, s, font, agents, check_breeding, draw_brain

gen = 1
GEN_DURATION = 1800
gen_lifespan = GEN_DURATION
can_reproduce = True

pygame.display.set_caption(f"AI Play Area | Generation {gen} | Total Agents: {len(agents)}")
clock = pygame.time.Clock()

class Rock:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)

    def draw(self):
        pygame.draw.rect(s, (110, 115, 125), self.rect, border_radius=12)
        pygame.draw.rect(s, (75, 80, 90), self.rect, 3, border_radius=12)

class Food:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def respawn(self, rocks):
        while True:
            self.x = random.randint(40, s_w - 40)
            self.y = random.randint(40, s_h - 40)
            food_rect = pygame.Rect(self.x - 16, self.y - 16, 32, 32)
            # Prevent food from spawning inside a rock
            if not any(food_rect.colliderect(r.rect) for r in rocks):
                break

    def draw(self):
        pygame.draw.circle(s, (150, 0, 200), (int(self.x), int(self.y)), 16)

# Place 3 solid rocks in the terrain
rocks = [
    Rock(380, 220, 90, 90),
    Rock(620, 450, 110, 80),
    Rock(450, 560, 80, 80),
]

foods = []
for _ in range(5):
    f = Food(0, 0)
    f.respawn(rocks)
    foods.append(f)

save_btn = pygame.Rect(s_w - 150, 40, 120, 32)
load_btn = pygame.Rect(s_w - 150, 82, 120, 32)
reproduce_btn = pygame.Rect(s_w - 150, 124, 120, 32)

def save_game():
    data = {
        "gen": gen,
        "can_reproduce": can_reproduce,
        "agents": [
            {
                "name": bot.name,
                "x": bot.x,
                "y": bot.y,
                "width": bot.width,
                "height": bot.height,
                "is_baby": bot.is_baby,
                "w_x": bot.w_x,
                "w_y": bot.w_y,
                "best_w_x": bot.best_w_x,
                "best_w_y": bot.best_w_y,
                "rock_w_x": bot.rock_w_x,
                "rock_w_y": bot.rock_w_y,
                "best_rock_w_x": bot.best_rock_w_x,
                "best_rock_w_y": bot.best_rock_w_y,
                "sp": bot.sp,
                "best_sp": bot.best_sp,
            }
            for bot in agents
        ],
    }
    with open("Mathew.guy", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    print("Saved simulation state to Mathew.guy!")

def load_game():
    global gen, can_reproduce
    try:
        with open("Mathew.guy", "r", encoding="utf-8") as file:
            data = json.load(file)
            gen = data.get("gen", 1)
            can_reproduce = data.get("can_reproduce", True)
            saved_agents = data.get("agents", [])

            for i, bot in enumerate(agents):
                if i < len(saved_agents):
                    sa = saved_agents[i]
                    bot.x = sa.get("x", bot.x)
                    bot.y = sa.get("y", bot.y)
                    bot.width = sa.get("width", bot.width)
                    bot.height = sa.get("height", bot.height)
                    bot.is_baby = sa.get("is_baby", bot.is_baby)
                    bot.w_x = sa.get("w_x", bot.w_x)
                    bot.w_y = sa.get("w_y", bot.w_y)
                    bot.best_w_x = sa.get("best_w_x", bot.best_w_x)
                    bot.best_w_y = sa.get("best_w_y", bot.best_w_y)
                    bot.rock_w_x = sa.get("rock_w_x", bot.rock_w_x)
                    bot.rock_w_y = sa.get("rock_w_y", bot.rock_w_y)
                    bot.best_rock_w_x = sa.get("best_rock_w_x", bot.best_rock_w_x)
                    bot.best_rock_w_y = sa.get("best_rock_w_y", bot.best_rock_w_y)
                    bot.sp = sa.get("sp", 0)
                    bot.best_sp = sa.get("best_sp", 0)

            pygame.display.set_caption(f"AI Play Area | Generation {gen} | Total Agents: {len(agents)}")
            print("Loaded simulation state from Mathew.guy!")
    except FileNotFoundError:
        print("No .guy save file found. Starting fresh.")

load_game()

def draw():
    s.fill((125, 200, 125))

    for r in rocks:
        r.draw()

    for bot in agents:
        pygame.draw.circle(
            s,
            (80, 140, 220),
            (int(bot.x + bot.width / 2), int(bot.y + bot.height / 2)),
            bot.siteRange,
            2,
        )

    for f in foods:
        f.draw()

    for bot in agents:
        bot.draw()
        name_tag = font.render(bot.name, True, (20, 20, 20))
        s.blit(name_tag, (bot.x, bot.y - 18))

    draw_brain()

    pygame.draw.rect(s, (150, 100, 255), save_btn, border_radius=6)
    sbtn_text = font.render("Save", True, (255, 255, 255))
    s.blit(sbtn_text, sbtn_text.get_rect(center=save_btn.center))

    pygame.draw.rect(s, (150, 100, 255), load_btn, border_radius=6)
    lbtn_text = font.render("Load", True, (255, 255, 255))
    s.blit(lbtn_text, lbtn_text.get_rect(center=load_btn.center))

    rep_color = (50, 180, 90) if can_reproduce else (180, 60, 60)
    rep_label = "Breed: ON" if can_reproduce else "Breed: OFF"
    pygame.draw.rect(s, rep_color, reproduce_btn, border_radius=6)
    rbtn_text = font.render(rep_label, True, (255, 255, 255))
    s.blit(rbtn_text, rbtn_text.get_rect(center=reproduce_btn.center))

def check_food_collisions():
    for bot in agents:
        bot_rect = pygame.Rect(bot.x, bot.y, bot.width, bot.height)
        for f in foods:
            food_rect = pygame.Rect(f.x - 16, f.y - 16, 32, 32)
            if bot_rect.colliderect(food_rect):
                bot.sp += 1
                f.respawn(rocks)

def advance_generation():
    global gen, gen_lifespan
    gen += 1
    gen_lifespan = GEN_DURATION

    for bot in agents:
        bot.grow_up()

        if bot.sp >= bot.best_sp and bot.sp > 0:
            bot.best_sp = bot.sp
            bot.best_w_x = bot.w_x
            bot.best_w_y = bot.w_y
            bot.best_rock_w_x = bot.rock_w_x
            bot.best_rock_w_y = bot.rock_w_y
        else:
            bot.w_x = bot.best_w_x + random.uniform(-0.25, 0.25)
            bot.w_y = bot.best_w_y + random.uniform(-0.25, 0.25)
            bot.rock_w_x = bot.best_rock_w_x + random.uniform(-0.25, 0.25)
            bot.rock_w_y = bot.best_rock_w_y + random.uniform(-0.25, 0.25)

        bot.sp = 0

    pygame.display.set_caption(f"AI Play Area | Generation {gen} | Total Agents: {len(agents)}")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if save_btn.collidepoint(event.pos):
                save_game()
            elif load_btn.collidepoint(event.pos):
                load_game()
            elif reproduce_btn.collidepoint(event.pos):
                can_reproduce = not can_reproduce

    for bot in agents:
        bot.update(foods, rocks)

    check_food_collisions()

    if check_breeding(agents, can_reproduce):
        pygame.display.set_caption(f"AI Play Area | Generation {gen} | Total Agents: {len(agents)}")

    gen_lifespan -= 1
    if gen_lifespan <= 0:
        advance_generation()

    draw()
    pygame.display.update()
    clock.tick(60)

pygame.quit()
