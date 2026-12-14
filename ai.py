import pygame
import random
import math

pygame.init()

s_w = 1000
s_h = 800

s = pygame.display.set_mode((s_w, s_h))
font = pygame.font.SysFont(None, 24)

class AI:
    def __init__(self, name, x, y, width, height, siteRange, speed, color, is_baby=False):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.siteRange = siteRange
        self.speed = speed
        self.color = color
        self.is_baby = is_baby
        self.timer = 0
        self.choiseX = random.randint(0, 1)
        self.choiseY = random.randint(0, 1)

        # Food Brain Weights
        self.w_x = random.uniform(-1.0, 1.0)
        self.w_y = random.uniform(-1.0, 1.0)
        self.best_w_x = self.w_x
        self.best_w_y = self.w_y

        # Rock Brain Weights (start random so they discover how to react!)
        self.rock_w_x = random.uniform(-1.0, 1.0)
        self.rock_w_y = random.uniform(-1.0, 1.0)
        self.best_rock_w_x = self.rock_w_x
        self.best_rock_w_y = self.rock_w_y

        self.sp = 0
        self.best_sp = 0

    def grow_up(self):
        if self.is_baby:
            self.is_baby = False
            self.width = 32
            self.height = 32
            print(f"{self.name} survived a generation and grew into an adult!")

    def draw(self):
        pygame.draw.rect(s, self.color, (self.x, self.y, self.width, self.height))

    def update(self, foods, rocks):
        old_x, old_y = self.x, self.y

        if self.choiseX == 0:
            self.x -= self.speed
        elif self.choiseX == 1:
            self.x += self.speed

        # Solid X collision with rocks
        bot_rect_x = pygame.Rect(self.x, old_y, self.width, self.height)
        for rock in rocks:
            if bot_rect_x.colliderect(rock.rect):
                self.x = old_x
                break

        if self.choiseY == 0:
            self.y -= self.speed
        elif self.choiseY == 1:
            self.y += self.speed

        # Solid Y collision with rocks
        bot_rect_y = pygame.Rect(self.x, self.y, self.width, self.height)
        for rock in rocks:
            if bot_rect_y.colliderect(rock.rect):
                self.y = old_y
                break

        self.x = max(0, min(s_w - self.width, self.x))
        self.y = max(0, min(s_h - self.height, self.y))

        if not self.think(foods, rocks):
            self.timer -= 1
            if self.timer <= 0:
                self.choiseX = random.randint(0, 2)
                self.choiseY = random.randint(0, 2)
                self.timer = random.randint(30, 90)

    def think(self, foods, rocks):
        cx, cy = self.x + self.width / 2, self.y + self.height / 2
        signal_x = 0.0
        signal_y = 0.0
        saw_something = False

        # 1. Sense closest food
        if foods:
            closest_food = min(foods, key=lambda f: math.hypot(f.x - cx, f.y - cy))
            dx = closest_food.x - cx
            dy = closest_food.y - cy
            if math.hypot(dx, dy) <= self.siteRange:
                signal_x += dx * self.w_x
                signal_y += dy * self.w_y
                saw_something = True

        # 2. Sense closest rock
        if rocks:
            closest_rock = min(rocks, key=lambda r: math.hypot(r.rect.centerx - cx, r.rect.centery - cy))
            rdx = closest_rock.rect.centerx - cx
            rdy = closest_rock.rect.centery - cy
            if math.hypot(rdx, rdy) <= self.siteRange:
                signal_x += rdx * self.rock_w_x
                signal_y += rdy * self.rock_w_y
                saw_something = True

        if saw_something:
            self.choiseX = 1 if signal_x > 0 else 0
            self.choiseY = 1 if signal_y > 0 else 0
            return True
        return False


ai = AI("Mathew", s_w / 2, s_h / 2, 32, 32, 128, 7.5, (255, 0, 0))
ai2 = AI("Camila", s_w / 2, s_h / 2, 32, 32, 96, 10, (255, 140, 0))
ai3 = AI("Joe", s_w / 2, s_h / 2, 32, 32, 128, 10, (0, 0, 255))

agents = [ai, ai2, ai3]
baby_count = 0

def check_breeding(agents_list, can_reproduce=True):
    global baby_count
    if not can_reproduce:
        return False

    for i in range(len(agents_list)):
        for j in range(i + 1, len(agents_list)):
            p1 = agents_list[i]
            p2 = agents_list[j]

            # Only adults can breed
            if p1.is_baby or p2.is_baby:
                continue

            # Both parents must have MORE than 1 Smart Point (sp >= 2)
            if p1.sp > 1 and p2.sp > 1:
                p1_cx, p1_cy = p1.x + p1.width / 2, p1.y + p1.height / 2
                p2_cx, p2_cy = p2.x + p2.width / 2, p2.y + p2.height / 2
                dist = math.hypot(p2_cx - p1_cx, p2_cy - p1_cy)

                p1.choiseX = 1 if p2_cx > p1_cx else 0
                p1.choiseY = 1 if p2_cy > p1_cy else 0
                p2.choiseX = 1 if p1_cx > p2_cx else 0
                p2.choiseY = 1 if p1_cy > p2_cy else 0

                if dist <= 50:
                    baby_count += 1
                    baby_name = "Pablo" if baby_count == 1 else f"Baby #{baby_count}"

                    baby = AI(
                        baby_name,
                        (p1.x + p2.x) / 2,
                        (p1.y + p2.y) / 2,
                        22, 22,
                        int((p1.siteRange + p2.siteRange) / 2),
                        (p1.speed + p2.speed) / 2,
                        (
                            (p1.color[0] + p2.color[0]) // 2,
                            (p1.color[1] + p2.color[1]) // 2,
                            (p1.color[2] + p2.color[2]) // 2,
                        ),
                        is_baby=True
                    )
                    baby.w_x = (p1.w_x + p2.w_x) / 2 + random.uniform(-0.2, 0.2)
                    baby.w_y = (p1.w_y + p2.w_y) / 2 + random.uniform(-0.2, 0.2)
                    baby.rock_w_x = (p1.rock_w_x + p2.rock_w_x) / 2 + random.uniform(-0.2, 0.2)
                    baby.rock_w_y = (p1.rock_w_y + p2.rock_w_y) / 2 + random.uniform(-0.2, 0.2)
                    agents_list.append(baby)

                    p1.sp -= 2
                    p2.sp -= 2
                    print(f"{p1.name} & {p2.name} had {baby.name}!")
                    return True
    return False

def draw_single_brain(bot, top_y):
    panel = pygame.Rect(15, top_y, 260, 155)
    pygame.draw.rect(s, (30, 35, 45), panel, border_radius=10)
    pygame.draw.rect(s, (90, 100, 120), panel, 2, border_radius=10)

    title = font.render(f"{bot.name}'s Brain (SP: {bot.sp})", True, (255, 255, 255))
    s.blit(title, (28, top_y + 8))

    # Food weights
    color_x = (50, 220, 100) if bot.w_x >= 0 else (235, 70, 70)
    color_y = (50, 220, 100) if bot.w_y >= 0 else (235, 70, 70)
    s.blit(font.render(f"Food X: {bot.w_x:+.2f}", True, color_x), (28, top_y + 38))
    s.blit(font.render(f"Food Y: {bot.w_y:+.2f}", True, color_y), (150, top_y + 38))

    # Rock weights
    r_color_x = (50, 220, 100) if bot.rock_w_x >= 0 else (235, 70, 70)
    r_color_y = (50, 220, 100) if bot.rock_w_y >= 0 else (235, 70, 70)
    s.blit(font.render(f"Rock X: {bot.rock_w_x:+.2f}", True, r_color_x), (28, top_y + 72))
    s.blit(font.render(f"Rock Y: {bot.rock_w_y:+.2f}", True, r_color_y), (150, top_y + 72))

    # Visual mini-nodes
    in_food, in_rock = (55, top_y + 115), (55, top_y + 138)
    out_move = (225, top_y + 126)
    pygame.draw.line(s, color_x, in_food, out_move, max(1, min(5, int(abs(bot.w_x) * 4))))
    pygame.draw.line(s, r_color_x, in_rock, out_move, max(1, min(5, int(abs(bot.rock_w_x) * 4))))
    pygame.draw.circle(s, (150, 0, 200), in_food, 8)
    pygame.draw.circle(s, (130, 130, 140), in_rock, 8)
    pygame.draw.circle(s, (255, 200, 60), out_move, 9)

def draw_brain():
    draw_single_brain(ai, 15)
    draw_single_brain(ai2, 180)
    draw_single_brain(ai3, 345)
