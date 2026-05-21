import pygame
import random
import math
import os

# Инициализация Pygame и микшера
pygame.init()
pygame.mixer.init()

# Константы окна
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 750
GRID_WIDTH = 300
GRID_HEIGHT = 600
BLOCK_SIZE = 30
GRID_X = 50
GRID_Y = 20

# ===================== Цветовые схемы =====================
DARK_COLORS = {
    'bg': (20, 20, 30),
    'grid_bg': (30, 30, 40),
    'grid_line': (60, 60, 70),
    'text': (255, 255, 255),
    'button': (70, 70, 90),
    'button_hover': (90, 90, 110),
    'button_text': (255, 255, 255),
    'border': (100, 100, 120),
    'overlay': (0, 0, 0),
    'control_panel_bg': (40, 40, 55),
    'control_panel_border': (80, 80, 100),
    'key_bg': (60, 60, 80),
    'key_text': (255, 255, 255),
    'collection_bg': (40, 40, 55),
    'collection_text': (200, 200, 200),
    'bonus_ready': (255, 215, 0),
    'pieces': [
        (0, 255, 255),          # Cyan - I
        (255, 255, 0),          # Yellow - O
        (128, 0, 128),          # Purple - T
        (255, 165, 0),          # Orange - L
        (0, 0, 255),            # Blue - J
        (0, 255, 0),            # Green - S
        (255, 0, 0),            # Red - Z
        (255, 192, 203),        # Pink - Small I
        (255, 215, 0),          # Gold - Small L
        (147, 112, 219),        # Medium Purple - Plus
        (0, 255, 127),          # Spring Green - U
        (255, 69, 0)            # Orange Red - Big T
    ]
}

LIGHT_COLORS = {
    'bg': (240, 240, 245),
    'grid_bg': (220, 220, 225),
    'grid_line': (180, 180, 185),
    'text': (30, 30, 30),
    'button': (200, 200, 210),
    'button_hover': (180, 180, 190),
    'button_text': (30, 30, 30),
    'border': (150, 150, 155),
    'overlay': (240, 240, 245),
    'control_panel_bg': (230, 230, 235),
    'control_panel_border': (180, 180, 185),
    'key_bg': (210, 210, 220),
    'key_text': (30, 30, 30),
    'collection_bg': (230, 230, 235),
    'collection_text': (50, 50, 50),
    'bonus_ready': (200, 170, 0),
    'pieces': [
        (0, 180, 180),
        (200, 200, 0),
        (100, 0, 100),
        (200, 130, 0),
        (0, 0, 200),
        (0, 180, 0),
        (200, 0, 0),
        (200, 150, 160),
        (200, 170, 0),
        (120, 90, 180),
        (0, 200, 100),
        (200, 55, 0)
    ]
}

# ===================== Фигуры =====================
SHAPES = [
    [[1, 1, 1, 1]],                     # I
    [[1, 1], [1, 1]],                   # O
    [[1, 1, 1], [0, 1, 0]],             # T
    [[1, 1, 1], [1, 0, 0]],             # L
    [[1, 1, 1], [0, 0, 1]],             # J
    [[0, 1, 1], [1, 1, 0]],             # S
    [[1, 1, 0], [0, 1, 1]],             # Z
    [[1, 1]],                           # Small I
    [[1, 1], [1, 0]],                   # Small L
    [[0, 1, 0], [1, 1, 1], [0, 1, 0]], # Plus
    [[1, 0, 1], [1, 1, 1]],             # U
    [[0, 1, 0], [1, 1, 1], [0, 1, 0], [0, 1, 0]]  # Big T
]

SHAPE_NAMES = [
    "I-палка", "O-квадрат", "T-фигура", "L-фигура",
    "J-фигура", "S-фигура", "Z-фигура", "Мин. I",
    "Мин. L", "Плюс", "U-фигура", "Бол. T"
]

COLLECTION_BONUSES = {
    0: 500, 1: 300, 2: 400, 3: 350, 4: 350,
    5: 400, 6: 400, 7: 200, 8: 250, 9: 600,
    10: 450, 11: 800
}

# ===================== Вспомогательные классы =====================
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 8)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = 1.0
        self.decay = random.uniform(0.02, 0.05)
        self.size = random.randint(3, 8)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.life -= self.decay
        self.size *= 0.98

    def draw(self, screen):
        if self.life > 0:
            alpha = int(self.life * 255)
            color = (*self.color[:3], alpha)
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (self.size, self.size), self.size)
            screen.blit(surf, (self.x - self.size, self.y - self.size))

class FloatingText:
    def __init__(self, x, y, text, color, size=24):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = pygame.font.Font(None, size)
        self.life = 1.0
        self.vy = -3

    def update(self):
        self.y += self.vy
        self.life -= 0.02

    def draw(self, screen):
        if self.life > 0:
            alpha = int(self.life * 255)
            text_surf = self.font.render(self.text, True, self.color)
            text_surf.set_alpha(alpha)
            text_rect = text_surf.get_rect(center=(self.x, self.y))
            screen.blit(text_surf, text_rect)

class Button:
    def __init__(self, x, y, width, height, text, font, colors):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font
        self.colors = colors
        self.hovered = False
        self.pulse = 0

    def draw(self, screen):
        self.pulse += 0.05
        if self.hovered:
            scale = 1 + math.sin(self.pulse * 3) * 0.02
            color = self.colors['button_hover']
        else:
            scale = 1.0
            color = self.colors['button']
        scaled_rect = self.rect.inflate(self.rect.width * (scale - 1), self.rect.height * (scale - 1))
        pygame.draw.rect(screen, color, scaled_rect, border_radius=8)
        pygame.draw.rect(screen, self.colors['border'], scaled_rect, 2, border_radius=8)
        text_surface = self.font.render(self.text, True, self.colors['button_text'])
        text_rect = text_surface.get_rect(center=scaled_rect.center)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.hovered:
                return True
        return False

class Slider:
    def __init__(self, x, y, width, min_val, max_val, initial_val, colors):
        self.rect = pygame.Rect(x, y, width, 20)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.colors = colors
        self.dragging = False
        self.handle_rect = pygame.Rect(0, 0, 20, 30)
        self.update_handle()

    def update_handle(self):
        x_pos = self.rect.x + (self.value - self.min_val) / (self.max_val - self.min_val) * self.rect.width
        self.handle_rect.centerx = x_pos
        self.handle_rect.centery = self.rect.centery

    def draw(self, screen):
        pygame.draw.rect(screen, self.colors['button'], self.rect, border_radius=10)
        color = self.colors['button_hover'] if self.dragging else self.colors['border']
        pygame.draw.rect(screen, color, self.handle_rect, border_radius=5)
        if self.dragging:
            glow_surf = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (*color, 50), (20, 20), 15)
            screen.blit(glow_surf, (self.handle_rect.centerx - 20, self.handle_rect.centery - 20))
        font = pygame.font.Font(None, 24)
        value_text = font.render(f"Скорость: {int(self.value)}", True, self.colors['text'])
        screen.blit(value_text, (self.rect.x, self.rect.y - 25))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.handle_rect.collidepoint(event.pos):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            rel_x = max(self.rect.x, min(event.pos[0], self.rect.x + self.rect.width))
            self.value = self.min_val + (rel_x - self.rect.x) / self.rect.width * (self.max_val - self.min_val)
            self.update_handle()

# ===================== Стартовое меню с вкладкой управления =====================
class StartMenu:
    def __init__(self, screen, colors):
        self.screen = screen
        self.colors = colors
        self.DARK = DARK_COLORS
        self.LIGHT = LIGHT_COLORS
        self.dark_theme = (colors == DARK_COLORS)
        self.title_font = pygame.font.Font(None, 72)
        self.button_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.particles = []
        self.time = 0
        self.state = 'main'  # 'main' или 'controls'

        button_width = 250
        button_height = 60
        center_x = SCREEN_WIDTH // 2 - button_width // 2

        # Кнопки главного меню
        self.start_button = Button(center_x, 200, button_width, button_height,
                                   "СТАРТ", self.button_font, colors)
        self.theme_button = Button(center_x, 280, button_width, button_height,
                                   "Сменить тему", self.button_font, colors)
        self.controls_button = Button(center_x, 360, button_width, button_height,
                                      "Управление", self.button_font, colors)
        self.quit_button = Button(center_x, 440, button_width, button_height,
                                  "ВЫХОД", self.button_font, colors)

        self.speed_slider = Slider(center_x, 530, button_width, 1, 10, 5, colors)

        self.main_buttons = [self.start_button, self.theme_button,
                             self.controls_button, self.quit_button]

        # Кнопка возврата из вкладки управления
        self.back_button = Button(center_x, 600, button_width, 50,
                                  "НАЗАД", self.button_font, colors)

    def toggle_theme(self):
        self.dark_theme = not self.dark_theme
        self.colors = self.DARK if self.dark_theme else self.LIGHT
        for btn in self.main_buttons:
            btn.colors = self.colors
        self.speed_slider.colors = self.colors
        self.back_button.colors = self.colors

    def draw_main(self):
        # Анимированный фон
        self.screen.fill(self.colors['bg'])
        self.time += 0.02
        if random.random() < 0.3:
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            color = random.choice(self.colors['pieces'])
            self.particles.append(Particle(x, y, color))

        self.particles = [p for p in self.particles if p.life > 0]
        for particle in self.particles:
            particle.update()
            particle.draw(self.screen)

        # Заголовок
        title_surf = self.title_font.render("ТЕТРИС", True, self.colors['pieces'][0])
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, 80))
        glow_surf = pygame.Surface((title_rect.width + 20, title_rect.height + 20), pygame.SRCALPHA)
        for i in range(5):
            alpha = 30 - i * 5
            pygame.draw.rect(glow_surf, (*self.colors['pieces'][0][:3], alpha),
                            (i, i, title_rect.width + 20 - i * 2, title_rect.height + 20 - i * 2), border_radius=10)
        self.screen.blit(glow_surf, glow_surf.get_rect(center=title_rect.center))
        self.screen.blit(title_surf, title_rect)

        # Подзаголовок
        subtitle = "Коллекционная версия с бонусами"
        visible_chars = min(len(subtitle), int(self.time * 5))
        subtitle_surf = self.small_font.render(subtitle[:visible_chars], True, self.colors['text'])
        self.screen.blit(subtitle_surf, subtitle_surf.get_rect(center=(SCREEN_WIDTH // 2, 140)))

        # Кнопки и слайдер
        for btn in self.main_buttons:
            btn.draw(self.screen)
        self.speed_slider.draw(self.screen)

    def draw_controls_tab(self):
        # Полупрозрачный фон
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(230)
        overlay.fill(self.colors['bg'])
        self.screen.blit(overlay, (0, 0))

        # Панель с подсказками
        panel_width = 500
        panel_height = 480
        panel_x = (SCREEN_WIDTH - panel_width) // 2
        panel_y = 60
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(self.screen, self.colors['control_panel_bg'], panel_rect, border_radius=15)
        pygame.draw.rect(self.screen, self.colors['control_panel_border'], panel_rect, 2, border_radius=15)

        # Заголовок вкладки
        title_surf = self.title_font.render("УПРАВЛЕНИЕ", True, self.colors['text'])
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 50))
        self.screen.blit(title_surf, title_rect)

        # Описания клавиш
        controls = [
            ("< >", "Движение влево/вправо"),
            ("^", "Поворот фигуры"),
            ("|", "Ускоренное падение"),
            ("ПРОБЕЛ", "Мгновенное падение"),
            ("P", "Пауза"),
            ("ESC", "Выход в меню"),
            ("R", "Начать заново (после конца игры)"),
        ]

        key_font = pygame.font.Font(None, 30)
        desc_font = pygame.font.Font(None, 28)

        for i, (key, desc) in enumerate(controls):
            y = panel_y + 110 + i * 40
            # Клавиша
            key_rect = pygame.Rect(panel_x + 30, y - 5, 120, 30)
            pygame.draw.rect(self.screen, self.colors['key_bg'], key_rect, border_radius=6)
            pygame.draw.rect(self.screen, self.colors['border'], key_rect, 2, border_radius=6)
            key_text = key_font.render(key, True, self.colors['key_text'])
            self.screen.blit(key_text, key_text.get_rect(center=key_rect.center))
            # Описание
            desc_text = desc_font.render(desc, True, self.colors['text'])
            self.screen.blit(desc_text, (panel_x + 170, y))

        # Кнопка назад
        self.back_button.draw(self.screen)

    def draw(self):
        if self.state == 'main':
            self.draw_main()
        elif self.state == 'controls':
            self.draw_controls_tab()
        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit', None, self.dark_theme

            if self.state == 'main':
                for btn in self.main_buttons:
                    if btn.handle_event(event):
                        if btn == self.start_button:
                            return 'start', self.speed_slider.value, self.dark_theme
                        elif btn == self.theme_button:
                            self.toggle_theme()
                            return None, None, self.dark_theme
                        elif btn == self.controls_button:
                            self.state = 'controls'
                            return None, None, self.dark_theme
                        elif btn == self.quit_button:
                            return 'quit', None, self.dark_theme
                self.speed_slider.handle_event(event)

            elif self.state == 'controls':
                if self.back_button.handle_event(event):
                    self.state = 'main'
                # Игнорируем другие события, чтобы не было ложных срабатываний

        return None, None, self.dark_theme

# ===================== Основной игровой класс =====================
class Tetris:
    def __init__(self, speed_setting, dark_theme=True):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Тетрис - Коллекционная версия")
        self.clock = pygame.time.Clock()

        self.dark_theme = dark_theme
        self.colors = DARK_COLORS if dark_theme else LIGHT_COLORS

        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 24)
        self.tiny_font = pygame.font.Font(None, 20)
        self.micro_font = pygame.font.Font(None, 14)

        self.grid = [[0 for _ in range(10)] for _ in range(20)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.game_over = False
        self.paused = False
        self.show_controls = False   # флаг для вкладки управления в игре
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_time = 0
        self.combo = 0
        self.shake_time = 0
        self.particles = []
        self.floating_texts = []
        self.flash_alpha = 0

        self.collection = {i: 0 for i in range(len(SHAPES))}
        self.last_bonus_text = ""
        self.bonus_text_timer = 0

        self.speed_setting = speed_setting
        self.fall_speed = self.calculate_speed()

        button_y = GRID_Y + GRID_HEIGHT + 10
        self.menu_button = Button(GRID_X, button_y, 95, 35, "МЕНЮ", self.small_font, self.colors)
        self.theme_button = Button(GRID_X + 105, button_y, 95, 35,
                                   "ТЕМА", self.tiny_font, self.colors)
        self.controls_button = Button(GRID_X + 210, button_y, 95, 35,
                                      "УПРАВЛ.", self.tiny_font, self.colors)

        # Кнопка возврата в игре (в окне управления)
        self.game_back_button = Button(SCREEN_WIDTH//2 - 125, 600, 250, 50,
                                       "НАЗАД", self.small_font, self.colors)

    def calculate_speed(self):
        base_speed = 800
        speed_multiplier = 1 - (self.speed_setting - 1) * 0.1
        return max(30, int(base_speed * speed_multiplier))

    def new_piece(self):
        idx = random.randint(0, len(SHAPES) - 1)
        return {
            'shape': SHAPES[idx],
            'color': self.colors['pieces'][idx],
            'shape_idx': idx,
            'x': 3,
            'y': 0
        }

    # ... остальные методы (valid_move, place_piece, check_lines, rotate_piece и т.д.) без изменений ...
    def valid_move(self, piece, x, y):
        for row_idx, row in enumerate(piece['shape']):
            for col_idx, cell in enumerate(row):
                if cell:
                    new_x = x + col_idx
                    new_y = y + row_idx
                    if new_x < 0 or new_x >= 10 or new_y >= 20:
                        return False
                    if new_y >= 0 and self.grid[new_y][new_x]:
                        return False
        return True

    def place_piece(self):
        shape_idx = self.current_piece['shape_idx']
        self.collection[shape_idx] += 1

        if self.collection[shape_idx] >= 3:
            bonus = COLLECTION_BONUSES[shape_idx]
            self.score += bonus * self.level
            self.collection[shape_idx] = 0
            center_x = GRID_X + GRID_WIDTH // 2
            center_y = GRID_Y + GRID_HEIGHT // 2
            self.create_particles(center_x, center_y, self.colors['pieces'][shape_idx], 30)
            self.flash_alpha = 150
            self.shake_time = 15
            bonus_text = f"+{bonus * self.level} за {SHAPE_NAMES[shape_idx]}!"
            self.add_floating_text(center_x, center_y, bonus_text, self.colors['bonus_ready'], 36)
            self.last_bonus_text = bonus_text
            self.bonus_text_timer = 180

        for row_idx, row in enumerate(self.current_piece['shape']):
            for col_idx, cell in enumerate(row):
                if cell:
                    y = self.current_piece['y'] + row_idx
                    x = self.current_piece['x'] + col_idx
                    if y >= 0:
                        self.grid[y][x] = self.current_piece['color']

        center_x = GRID_X + (self.current_piece['x'] + len(self.current_piece['shape'][0]) / 2) * BLOCK_SIZE
        center_y = GRID_Y + (self.current_piece['y'] + len(self.current_piece['shape']) / 2) * BLOCK_SIZE
        self.create_particles(center_x, center_y, self.current_piece['color'], 15)

    def check_lines(self):
        lines_cleared = 0
        y = 19
        while y >= 0:
            if all(self.grid[y]):
                lines_cleared += 1
                for x in range(10):
                    color = self.grid[y][x]
                    if color:
                        screen_x = GRID_X + x * BLOCK_SIZE + BLOCK_SIZE // 2
                        screen_y = GRID_Y + y * BLOCK_SIZE + BLOCK_SIZE // 2
                        self.create_particles(screen_x, screen_y, color, 10)
                for row in range(y, 0, -1):
                    self.grid[row] = self.grid[row - 1][:]
                self.grid[0] = [0 for _ in range(10)]
            else:
                y -= 1

        if lines_cleared > 0:
            self.lines_cleared += lines_cleared
            self.combo += 1
            points = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += points.get(lines_cleared, 1000) * self.level * self.combo
            self.level = self.lines_cleared // 10 + 1
            self.shake_time = 10
            self.flash_alpha = 100
            if lines_cleared >= 2:
                combo_text = f"COMBO x{self.combo}!"
                self.add_floating_text(GRID_X + GRID_WIDTH // 2, GRID_Y + 100, combo_text, (255, 255, 0), 30)
        else:
            self.combo = 0

    def rotate_piece(self):
        shape = self.current_piece['shape']
        rotated = [[shape[j][i] for j in range(len(shape))] for i in range(len(shape[0]) - 1, -1, -1)]
        if self.valid_move({'shape': rotated, 'x': 0, 'y': 0}, self.current_piece['x'], self.current_piece['y']):
            self.current_piece['shape'] = rotated
            self.create_particles(GRID_X + (self.current_piece['x'] + 1) * BLOCK_SIZE,
                                  GRID_Y + (self.current_piece['y'] + 1) * BLOCK_SIZE,
                                  self.current_piece['color'], 5)

    def create_particles(self, x, y, color, count=20):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def add_floating_text(self, x, y, text, color, size=24):
        self.floating_texts.append(FloatingText(x, y, text, color, size))

    def switch_theme(self):
        self.dark_theme = not self.dark_theme
        self.colors = DARK_COLORS if self.dark_theme else LIGHT_COLORS
        self.menu_button.colors = self.colors
        self.theme_button.colors = self.colors
        self.controls_button.colors = self.colors
        self.game_back_button.colors = self.colors

        self.current_piece['color'] = self.colors['pieces'][self.current_piece['shape_idx']]
        self.next_piece['color'] = self.colors['pieces'][self.next_piece['shape_idx']]

        for y in range(20):
            for x in range(10):
                if self.grid[y][x]:
                    old_color = self.grid[y][x]
                    best_match = 0
                    best_distance = float('inf')
                    for idx, pc in enumerate(self.colors['pieces']):
                        dist = sum((a - b) ** 2 for a, b in zip(old_color, pc))
                        if dist < best_distance:
                            best_distance = dist
                            best_match = idx
                    self.grid[y][x] = self.colors['pieces'][best_match]

    # ---------- Отрисовка ----------
    def draw_grid(self, screen):
        grid_bg_rect = pygame.Rect(GRID_X, GRID_Y, GRID_WIDTH, GRID_HEIGHT)
        pygame.draw.rect(screen, self.colors['grid_bg'], grid_bg_rect)
        for y in range(20):
            for x in range(10):
                rect = pygame.Rect(GRID_X + x * BLOCK_SIZE, GRID_Y + y * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                if self.grid[y][x]:
                    pulse = 1 + math.sin(pygame.time.get_ticks() * 0.005 + x + y) * 0.03
                    new_rect = rect.inflate(rect.width * (pulse - 1), rect.height * (pulse - 1))
                    pygame.draw.rect(screen, self.grid[y][x], new_rect, border_radius=3)
                    lighter = tuple(min(255, c + 40) for c in self.grid[y][x])
                    darker = tuple(max(0, c - 40) for c in self.grid[y][x])
                    pygame.draw.line(screen, lighter, (new_rect.left, new_rect.top), (new_rect.right - 1, new_rect.top), 3)
                    pygame.draw.line(screen, lighter, (new_rect.left, new_rect.top), (new_rect.left, new_rect.bottom - 1), 3)
                    pygame.draw.line(screen, darker, (new_rect.right - 1, new_rect.top + 1), (new_rect.right - 1, new_rect.bottom - 1), 3)
                    pygame.draw.line(screen, darker, (new_rect.left + 1, new_rect.bottom - 1), (new_rect.right - 1, new_rect.bottom - 1), 3)
                else:
                    pygame.draw.rect(screen, self.colors['grid_line'], rect, 1)

    def draw_piece(self, screen, piece):
        shadow_y = piece['y']
        while self.valid_move(piece, piece['x'], shadow_y + 1):
            shadow_y += 1
        if shadow_y != piece['y']:
            for y, row in enumerate(piece['shape']):
                for x, cell in enumerate(row):
                    if cell:
                        shadow_rect = pygame.Rect(GRID_X + (piece['x'] + x) * BLOCK_SIZE,
                                                  GRID_Y + (shadow_y + y) * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                        pygame.draw.rect(screen, tuple(max(0, c // 4) for c in piece['color']), shadow_rect, border_radius=3)
        for y, row in enumerate(piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(GRID_X + (piece['x'] + x) * BLOCK_SIZE,
                                       GRID_Y + (piece['y'] + y) * BLOCK_SIZE, BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                    glow_surf = pygame.Surface((BLOCK_SIZE + 10, BLOCK_SIZE + 10), pygame.SRCALPHA)
                    glow_color = (*piece['color'][:3], 50)
                    pygame.draw.rect(glow_surf, glow_color, (0, 0, BLOCK_SIZE + 10, BLOCK_SIZE + 10), border_radius=5)
                    screen.blit(glow_surf, (rect.x - 5, rect.y - 5))
                    pygame.draw.rect(screen, piece['color'], rect, border_radius=3)
                    lighter = tuple(min(255, c + 40) for c in piece['color'])
                    darker = tuple(max(0, c - 40) for c in piece['color'])
                    pygame.draw.line(screen, lighter, (rect.left, rect.top), (rect.right - 1, rect.top), 3)
                    pygame.draw.line(screen, lighter, (rect.left, rect.top), (rect.left, rect.bottom - 1), 3)
                    pygame.draw.line(screen, darker, (rect.right - 1, rect.top + 1), (rect.right - 1, rect.bottom - 1), 3)
                    pygame.draw.line(screen, darker, (rect.left + 1, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 3)

    def draw_next_piece(self, screen):
        next_x = GRID_X + GRID_WIDTH + 30
        next_y = GRID_Y + 50
        preview_rect = pygame.Rect(next_x - 10, next_y - 5, 160, 120)
        pygame.draw.rect(screen, self.colors['control_panel_bg'], preview_rect, border_radius=10)
        pygame.draw.rect(screen, self.colors['border'], preview_rect, 1, border_radius=10)
        title = self.font.render("Далее:", True, self.colors['text'])
        screen.blit(title, (next_x, next_y - 35))
        name = SHAPE_NAMES[self.next_piece['shape_idx']]
        name_surf = self.tiny_font.render(name, True, self.colors['text'])
        screen.blit(name_surf, (next_x, next_y - 10))
        for y, row in enumerate(self.next_piece['shape']):
            for x, cell in enumerate(row):
                if cell:
                    rect = pygame.Rect(next_x + x * BLOCK_SIZE + 20, next_y + y * BLOCK_SIZE + 10,
                                       BLOCK_SIZE - 1, BLOCK_SIZE - 1)
                    pygame.draw.rect(screen, self.next_piece['color'], rect, border_radius=3)

    def draw_collection(self, screen):
        start_x = GRID_X + GRID_WIDTH + 30
        start_y = GRID_Y + 200
        panel_rect = pygame.Rect(start_x - 5, start_y - 5, 170, 270)
        pygame.draw.rect(screen, self.colors['collection_bg'], panel_rect, border_radius=10)
        pygame.draw.rect(screen, self.colors['border'], panel_rect, 1, border_radius=10)
        title = self.small_font.render("Коллекция:", True, self.colors['text'])
        screen.blit(title, (start_x + 10, start_y + 5))
        for i in range(len(SHAPES)):
            y_pos = start_y + 35 + i * 18
            progress = min(self.collection[i] / 3, 1.0)
            circle_x = start_x + 15
            circle_y = y_pos + 5
            pygame.draw.circle(screen, self.colors['border'], (circle_x, circle_y), 6)
            if progress > 0:
                if progress >= 1.0:
                    color = self.colors['bonus_ready'] if pygame.time.get_ticks() % 1000 < 500 else self.colors['pieces'][i]
                    pygame.draw.circle(screen, color, (circle_x, circle_y), 5)
                else:
                    pygame.draw.circle(screen, self.colors['pieces'][i], (circle_x, circle_y), 4)
            name_surf = self.micro_font.render(SHAPE_NAMES[i], True, self.colors['collection_text'])
            screen.blit(name_surf, (start_x + 30, y_pos - 2))
            count_text = f"{self.collection[i]}/3"
            count_color = self.colors['bonus_ready'] if progress >= 1.0 else self.colors['collection_text']
            count_surf = self.micro_font.render(count_text, True, count_color)
            screen.blit(count_surf, (start_x + 130, y_pos - 2))
        hint_surf = self.micro_font.render("Собери 3 для бонуса!", True, self.colors['collection_text'])
        screen.blit(hint_surf, hint_surf.get_rect(center=(start_x + 80, start_y + 255)))

    def draw_info(self, screen):
        info_y = GRID_Y + 80
        texts = ["Счет:", f"{self.score}", "Уровень:", f"{self.level}",
                 "Линии:", f"{self.lines_cleared}", "Комбо:", f"x{self.combo}"]
        for i, text in enumerate(texts):
            if i % 2 == 0:
                surf = self.tiny_font.render(text, True, self.colors['text'])
            else:
                hue = (pygame.time.get_ticks() * 0.001 + i) % 1
                color = self.colors['pieces'][int(hue * len(self.colors['pieces']))]
                surf = self.font.render(text, True, color)
            screen.blit(surf, (GRID_X - 40, info_y + i * 25))
        if self.bonus_text_timer > 0:
            self.bonus_text_timer -= 1
            bonus_surf = self.tiny_font.render(self.last_bonus_text, True, self.colors['bonus_ready'])
            screen.blit(bonus_surf, bonus_surf.get_rect(center=(GRID_X + GRID_WIDTH // 2, GRID_Y - 10)))

    def draw_controls_overlay(self, screen):
        """Отдельная вкладка управления поверх игры"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(220)
        overlay.fill(self.colors['bg'])
        screen.blit(overlay, (0, 0))

        panel_w, panel_h = 500, 420
        panel_x = (SCREEN_WIDTH - panel_w) // 2
        panel_y = 80
        panel = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
        pygame.draw.rect(screen, self.colors['control_panel_bg'], panel, border_radius=15)
        pygame.draw.rect(screen, self.colors['control_panel_border'], panel, 2, border_radius=15)

        title_surf = self.big_font.render("УПРАВЛЕНИЕ", True, self.colors['text'])
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, panel_y + 50))
        screen.blit(title_surf, title_rect)

        controls = [
            ("< >", "Движение влево/вправо"),
            ("^", "Поворот фигуры"),
            ("|", "Ускоренное падение"),
            ("ПРОБЕЛ", "Мгновенное падение"),
            ("P", "Пауза"),
            ("ESC", "Выход в меню"),
            ("R", "Начать заново (после конца игры)"),
        ]
        key_font = pygame.font.Font(None, 30)
        desc_font = pygame.font.Font(None, 28)

        for i, (key, desc) in enumerate(controls):
            y = panel_y + 110 + i * 38
            key_rect = pygame.Rect(panel_x + 30, y - 5, 120, 30)
            pygame.draw.rect(screen, self.colors['key_bg'], key_rect, border_radius=6)
            pygame.draw.rect(screen, self.colors['border'], key_rect, 2, border_radius=6)
            key_text = key_font.render(key, True, self.colors['key_text'])
            screen.blit(key_text, key_text.get_rect(center=key_rect.center))
            desc_text = desc_font.render(desc, True, self.colors['text'])
            screen.blit(desc_text, (panel_x + 170, y))

        self.game_back_button.draw(screen)

    # ---------- Игровой цикл и обработка событий ----------
    def update(self):
        if self.game_over or self.paused or self.show_controls:
            return
        self.particles = [p for p in self.particles if p.life > 0]
        for p in self.particles:
            p.update()
        self.floating_texts = [t for t in self.floating_texts if t.life > 0]
        for t in self.floating_texts:
            t.update()
        if self.shake_time > 0:
            self.shake_time -= 1
        if self.flash_alpha > 0:
            self.flash_alpha -= 2
        if self.bonus_text_timer > 0:
            self.bonus_text_timer -= 1

        self.fall_time += self.clock.get_rawtime()
        self.clock.tick()
        if self.fall_time >= self.fall_speed:
            self.fall_time = 0
            if self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                self.current_piece['y'] += 1
            else:
                self.place_piece()
                self.check_lines()
                self.current_piece = self.next_piece
                self.next_piece = self.new_piece()
                if not self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y']):
                    self.game_over = True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 'quit'

            # Обработка кнопок в зависимости от режима
            if self.show_controls:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.show_controls = False
                    continue
                if self.game_back_button.handle_event(event):
                    self.show_controls = False
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not self.game_over:
                    return 'menu'
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.__init__(self.speed_setting, self.dark_theme)
                    elif event.key == pygame.K_ESCAPE:
                        return 'menu'
                else:
                    if event.key == pygame.K_p:
                        self.paused = not self.paused
                    if not self.paused:
                        if event.key == pygame.K_LEFT:
                            if self.valid_move(self.current_piece, self.current_piece['x'] - 1, self.current_piece['y']):
                                self.current_piece['x'] -= 1
                        elif event.key == pygame.K_RIGHT:
                            if self.valid_move(self.current_piece, self.current_piece['x'] + 1, self.current_piece['y']):
                                self.current_piece['x'] += 1
                        elif event.key == pygame.K_DOWN:
                            if self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                                self.current_piece['y'] += 1
                                self.score += 1
                        elif event.key == pygame.K_UP:
                            self.rotate_piece()
                        elif event.key == pygame.K_SPACE:
                            while self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y'] + 1):
                                self.current_piece['y'] += 1
                                self.score += 2
                            self.place_piece()
                            self.check_lines()
                            self.current_piece = self.next_piece
                            self.next_piece = self.new_piece()
                            if not self.valid_move(self.current_piece, self.current_piece['x'], self.current_piece['y']):
                                self.game_over = True
                            self.fall_time = 0

            # Кнопки интерфейса
            if self.menu_button.handle_event(event):
                return 'menu'
            if self.theme_button.handle_event(event):
                self.switch_theme()
            if self.controls_button.handle_event(event):
                self.show_controls = True

        return 'continue'

    def draw(self):
        # Эффект тряски
        shake_x = random.randint(-3, 3) if self.shake_time > 0 else 0
        shake_y = random.randint(-3, 3) if self.shake_time > 0 else 0

        game_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        game_surf.fill(self.colors['bg'])
        pygame.draw.rect(game_surf, self.colors['border'],
                         (GRID_X - 3, GRID_Y - 3, GRID_WIDTH + 6, GRID_HEIGHT + 6), 3)
        self.draw_grid(game_surf)
        if not self.game_over:
            self.draw_piece(game_surf, self.current_piece)
        self.draw_next_piece(game_surf)
        self.draw_info(game_surf)
        self.draw_collection(game_surf)

        self.menu_button.draw(game_surf)
        self.theme_button.draw(game_surf)
        self.controls_button.draw(game_surf)

        for p in self.particles:
            p.draw(game_surf)
        for t in self.floating_texts:
            t.draw(game_surf)

        self.screen.blit(game_surf, (shake_x, shake_y))

        # Вспышка
        if self.flash_alpha > 0:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            flash.set_alpha(int(self.flash_alpha))
            flash.fill((255, 255, 255))
            self.screen.blit(flash, (0, 0))

        # Наложения
        if self.paused:
            ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            ov.set_alpha(128)
            ov.fill(self.colors['overlay'])
            self.screen.blit(ov, (0, 0))
            pause_text = self.big_font.render("ПАУЗА", True, self.colors['text'])
            self.screen.blit(pause_text, pause_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50)))

        if self.game_over:
            ov = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            ov.set_alpha(180)
            ov.fill(self.colors['overlay'])
            self.screen.blit(ov, (0, 0))
            go_text = self.big_font.render("ИГРА ОКОНЧЕНА", True, self.colors['pieces'][6])
            score_text = self.font.render(f"Итоговый счет: {self.score}", True, self.colors['text'])
            restart_text = self.font.render("R - заново | ESC - меню", True, self.colors['text'])
            self.screen.blit(go_text, (SCREEN_WIDTH//2 - go_text.get_width()//2, SCREEN_HEIGHT//2 - 60))
            self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2))
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 40))

        if self.show_controls:
            self.draw_controls_overlay(self.screen)

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            action = self.handle_events()
            if action == 'quit':
                return 'quit'
            elif action == 'menu':
                return 'menu'
            self.update()
            self.draw()
        return 'quit'

# ===================== Главная функция и музыка =====================
def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Тетрис - Коллекционная версия")

    # Фоновая музыка
    music_file = "tetris_theme.mp3"   # файл должен лежать в папке с игрой
    try:
        pygame.mixer.music.load(music_file)
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)   # зациклить
    except pygame.error:
        print(f"Не удалось загрузить музыку {music_file}, игра будет без звука.")

    colors = DARK_COLORS
    dark_theme = True
    speed_setting = 5
    menu = StartMenu(screen, colors)

    current_screen = 'menu'
    game = None

    running = True
    while running:
        if current_screen == 'menu':
            menu.draw()
            action, speed, theme = menu.handle_events()

            if theme is not None:
                dark_theme = theme
            if speed is not None:
                speed_setting = speed

            if action == 'start':
                game = Tetris(speed_setting, dark_theme)
                current_screen = 'game'
            elif action == 'quit':
                running = False

        elif current_screen == 'game':
            action = game.run()
            if action == 'menu':
                colors = DARK_COLORS if dark_theme else LIGHT_COLORS
                menu = StartMenu(screen, colors)
                menu.speed_slider.value = speed_setting
                menu.speed_slider.update_handle()
                current_screen = 'menu'
            elif action == 'quit':
                running = False

    pygame.mixer.music.stop()
    pygame.quit()

if __name__ == "__main__":
    main()