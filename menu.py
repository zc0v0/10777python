import pygame
import math
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, TITLE,
    WHITE, BLACK, HIGH_FREQ_COLOR, LOW_FREQ_COLOR,
    DIFFICULTIES, get_font
)
from levels import get_total_levels, get_level


class Button:
    """按钮类"""
    
    def __init__(self, x, y, width, height, text, color, hover_color, 
                 text_color=WHITE, font_size=36, callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = get_font(font_size)
        self.callback = callback
        self.hovered = False
    
    def update(self, mouse_pos):
        """更新按钮状态"""
        self.hovered = self.rect.collidepoint(mouse_pos)
    
    def draw(self, surface):
        """绘制按钮"""
        color = self.hover_color if self.hovered else self.color
        
        # 按钮背景
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        # 边框
        pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=10)
        
        # 文字 - 支持多行文本
        lines = self.text.split('\n')
        total_height = len(lines) * self.font.get_linesize()
        start_y = self.rect.centery - total_height // 2
        
        for i, line in enumerate(lines):
            if line.strip():
                text_surface = self.font.render(line, True, self.text_color)
                text_rect = text_surface.get_rect(
                    centerx=self.rect.centerx,
                    y=start_y + i * self.font.get_linesize()
                )
                surface.blit(text_surface, text_rect)
    
    def handle_click(self):
        """处理点击"""
        if self.hovered and self.callback:
            self.callback()


class Menu:
    """主菜单类"""
    
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.running = True
        self.state = "main"  # main, level_select, difficulty_select, about
        
        # 选中的关卡和难度
        self.selected_level = 1
        self.selected_difficulty = "normal"
        
        # 回调结果
        self.result = None
        
        # 字体
        self.font_title = get_font(80)
        self.font_large = get_font(56)
        self.font_medium = get_font(40)
        self.font_small = get_font(28)
        
        # 装饰效果
        self.wave_phase = 0
        self.particles = []
        
        # 初始化按钮
        self._init_buttons()
    
    def _init_buttons(self):
        """初始化所有按钮"""
        button_width = 250
        button_height = 60
        button_x = WINDOW_WIDTH // 2 - button_width // 2
        
        # 主菜单按钮
        self.main_buttons = [
            Button(
                button_x, 300, button_width, button_height,
                "开始游戏", (70, 130, 180), (100, 160, 210),
                callback=lambda: self._set_state("level_select")
            ),
            Button(
                button_x, 380, button_width, button_height,
                "选择难度", (80, 180, 100), (110, 210, 130),
                callback=lambda: self._set_state("difficulty_select")
            ),
            Button(
                button_x, 460, button_width, button_height,
                "游戏说明", (180, 130, 80), (210, 160, 110),
                callback=lambda: self._set_state("about")
            ),
            Button(
                button_x, 540, button_width, button_height,
                "退出游戏", (180, 80, 80), (210, 110, 110),
                callback=lambda: self._quit_game()
            )
        ]
        
        # 关卡选择按钮
        self.level_buttons = []
        total_levels = get_total_levels()
        cols = 3
        start_x = WINDOW_WIDTH // 2 - (cols * 120) // 2 + 30
        
        for i in range(total_levels):
            level_num = i + 1
            col = i % cols
            row = i // cols
            btn_x = start_x + col * 130
            btn_y = 280 + row * 90
            
            level = get_level(level_num)
            level_name = level.name if level else f"关卡 {level_num}"
            
            self.level_buttons.append(Button(
                btn_x, btn_y, 110, 70,
                f"{level_num}\n{level_name[:6]}", 
                (70, 130, 180), (100, 160, 210),
                font_size=24,
                callback=lambda l=level_num: self._select_level(l)
            ))
        
        # 关卡选择返回按钮
        self.level_back_button = Button(
            WINDOW_WIDTH // 2 - 100, 520, 200, 50,
            "返回", (100, 100, 100), (130, 130, 130),
            callback=lambda: self._set_state("main")
        )
        
        # 难度选择按钮
        self.difficulty_buttons = []
        difficulties = list(DIFFICULTIES.items())
        diff_width = 160
        diff_start_x = WINDOW_WIDTH // 2 - (len(difficulties) * diff_width) // 2
        
        for i, (key, diff_data) in enumerate(difficulties):
            btn_x = diff_start_x + i * (diff_width + 20)
            is_selected = key == self.selected_difficulty
            
            self.difficulty_buttons.append(Button(
                btn_x, 320, diff_width, 80,
                diff_data["name"],
                (70, 130, 180) if is_selected else (80, 80, 80),
                (100, 160, 210) if is_selected else (110, 110, 110),
                font_size=32,
                callback=lambda k=key: self._select_difficulty(k)
            ))
        
        # 难度选择返回按钮
        self.diff_back_button = Button(
            WINDOW_WIDTH // 2 - 100, 460, 200, 50,
            "确定", (80, 180, 100), (110, 210, 130),
            callback=lambda: self._set_state("main")
        )
        
        # 关于页面返回按钮
        self.about_back_button = Button(
            WINDOW_WIDTH // 2 - 100, 550, 200, 50,
            "返回", (100, 100, 100), (130, 130, 130),
            callback=lambda: self._set_state("main")
        )
    
    def _set_state(self, state):
        """设置菜单状态"""
        self.state = state
    
    def _select_level(self, level_num):
        """选择关卡并开始游戏"""
        self.selected_level = level_num
        self.result = ("start_game", level_num, self.selected_difficulty)
        self.running = False
    
    def _select_difficulty(self, difficulty):
        """选择难度"""
        self.selected_difficulty = difficulty
        # 更新按钮显示
        for btn, (key, _) in zip(self.difficulty_buttons, DIFFICULTIES.items()):
            if key == difficulty:
                btn.color = (70, 130, 180)
                btn.hover_color = (100, 160, 210)
            else:
                btn.color = (80, 80, 80)
                btn.hover_color = (110, 110, 110)
    
    def _quit_game(self):
        """退出游戏"""
        self.result = ("quit",)
        self.running = False
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.result = ("quit",)
                self.running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # 左键
                    self._handle_click()
    
    def _handle_click(self):
        """处理点击事件"""
        mouse_pos = pygame.mouse.get_pos()
        
        if self.state == "main":
            for btn in self.main_buttons:
                if btn.rect.collidepoint(mouse_pos) and btn.callback:
                    btn.callback()
        
        elif self.state == "level_select":
            for btn in self.level_buttons:
                if btn.rect.collidepoint(mouse_pos) and btn.callback:
                    btn.callback()
            if self.level_back_button.rect.collidepoint(mouse_pos) and self.level_back_button.callback:
                self.level_back_button.callback()
        
        elif self.state == "difficulty_select":
            for btn in self.difficulty_buttons:
                if btn.rect.collidepoint(mouse_pos) and btn.callback:
                    btn.callback()
            if self.diff_back_button.rect.collidepoint(mouse_pos) and self.diff_back_button.callback:
                self.diff_back_button.callback()
        
        elif self.state == "about":
            if self.about_back_button.rect.collidepoint(mouse_pos) and self.about_back_button.callback:
                self.about_back_button.callback()
    
    def update(self):
        """更新菜单状态"""
        mouse_pos = pygame.mouse.get_pos()
        
        # 更新按钮悬停状态
        if self.state == "main":
            for btn in self.main_buttons:
                btn.update(mouse_pos)
        
        elif self.state == "level_select":
            for btn in self.level_buttons:
                btn.update(mouse_pos)
            self.level_back_button.update(mouse_pos)
        
        elif self.state == "difficulty_select":
            for btn in self.difficulty_buttons:
                btn.update(mouse_pos)
            self.diff_back_button.update(mouse_pos)
        
        elif self.state == "about":
            self.about_back_button.update(mouse_pos)
        
        # 更新装饰效果
        self.wave_phase += 0.05
        self._update_particles()
    
    def _update_particles(self):
        """更新粒子效果"""
        # 偶尔添加新粒子
        import random
        if random.random() < 0.1:
            x = random.randint(0, WINDOW_WIDTH)
            y = random.randint(0, WINDOW_HEIGHT)
            speed_x = random.uniform(-1, 1)
            speed_y = random.uniform(-0.5, -2)
            color = HIGH_FREQ_COLOR if random.random() < 0.5 else LOW_FREQ_COLOR
            self.particles.append({
                "x": x, "y": y,
                "speed_x": speed_x, "speed_y": speed_y,
                "color": color,
                "size": random.randint(3, 6),
                "life": 100
            })
        
        # 更新粒子
        for p in self.particles[:]:
            p["x"] += p["speed_x"]
            p["y"] += p["speed_y"]
            p["life"] -= 1
            if p["life"] <= 0 or p["y"] < -10:
                self.particles.remove(p)
    
    def draw(self):
        """绘制菜单"""
        # 背景
        self._draw_background()
        
        # 装饰效果
        self._draw_wave_decoration()
        self._draw_particles()
        
        # 根据状态绘制不同内容
        if self.state == "main":
            self._draw_main_menu()
        
        elif self.state == "level_select":
            self._draw_level_select()
        
        elif self.state == "difficulty_select":
            self._draw_difficulty_select()
        
        elif self.state == "about":
            self._draw_about()
    
    def _draw_background(self):
        """绘制背景"""
        # 深色渐变背景
        for y in range(WINDOW_HEIGHT):
            color_intensity = 30 + y // 20
            pygame.draw.line(
                self.screen,
                (color_intensity // 2, color_intensity // 2, color_intensity),
                (0, y), (WINDOW_WIDTH, y)
            )
    
    def _draw_wave_decoration(self):
        """绘制波形装饰"""
        # 底部波形装饰
        for x in range(0, WINDOW_WIDTH, 5):
            # 高频波形（蓝色）
            y1 = WINDOW_HEIGHT - 50 + math.sin(self.wave_phase + x * 0.05) * 15
            pygame.draw.circle(self.screen, HIGH_FREQ_COLOR + (100,), 
                              (x, int(y1)), 3)
            
            # 低频波形（红色）
            y2 = WINDOW_HEIGHT - 80 + math.sin(self.wave_phase * 0.7 + x * 0.03) * 20
            pygame.draw.circle(self.screen, LOW_FREQ_COLOR + (100,), 
                              (x, int(y2)), 4)
    
    def _draw_particles(self):
        """绘制粒子"""
        for p in self.particles:
            alpha = int(p["life"] / 100 * 255)
            color = p["color"] + (alpha,)
            pygame.draw.circle(self.screen, color, 
                              (int(p["x"]), int(p["y"])), p["size"])
    
    def _draw_main_menu(self):
        """绘制主菜单"""
        # 标题
        title_surface = self.font_title.render(TITLE, True, WHITE)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 120))
        self.screen.blit(title_surface, title_rect)
        
        # 副标题
        subtitle = self.font_medium.render(
            "高频啸叫 & 低频底噪 - 声波共振冒险", 
            True, (200, 200, 200)
        )
        subtitle_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, 190))
        self.screen.blit(subtitle, subtitle_rect)
        
        # 角色图标
        high_icon = self.font_small.render("●", True, HIGH_FREQ_COLOR)
        low_icon = self.font_small.render("●", True, LOW_FREQ_COLOR)
        self.screen.blit(high_icon, (WINDOW_WIDTH // 2 - 120, 220))
        self.screen.blit(low_icon, (WINDOW_WIDTH // 2 + 100, 220))
        
        # 当前难度提示
        diff_text = self.font_small.render(
            f"当前难度: {DIFFICULTIES[self.selected_difficulty]['name']}", 
            True, (150, 150, 150)
        )
        diff_rect = diff_text.get_rect(center=(WINDOW_WIDTH // 2, 250))
        self.screen.blit(diff_text, diff_rect)
        
        # 按钮
        for btn in self.main_buttons:
            btn.draw(self.screen)
    
    def _draw_level_select(self):
        """绘制关卡选择"""
        # 标题
        title_surface = self.font_large.render("选择关卡", True, WHITE)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_surface, title_rect)
        
        # 说明
        hint_text = self.font_small.render(
            "点击关卡开始游戏", 
            True, (180, 180, 180)
        )
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, 170))
        self.screen.blit(hint_text, hint_rect)
        
        # 关卡按钮
        for btn in self.level_buttons:
            btn.draw(self.screen)
        
        # 返回按钮
        self.level_back_button.draw(self.screen)
    
    def _draw_difficulty_select(self):
        """绘制难度选择"""
        # 标题
        title_surface = self.font_large.render("选择难度", True, WHITE)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_surface, title_rect)
        
        # 说明
        hint_text = self.font_small.render(
            "选择适合你的难度级别", 
            True, (180, 180, 180)
        )
        hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, 170))
        self.screen.blit(hint_text, hint_rect)
        
        # 难度按钮
        for btn in self.difficulty_buttons:
            btn.draw(self.screen)
        
        # 难度说明
        diff_descriptions = {
            "easy": "移动速度快，重力小，波形强",
            "normal": "标准游戏体验",
            "hard": "移动速度慢，重力大，波形弱"
        }
        
        y_pos = 430
        for key, desc in diff_descriptions.items():
            text = self.font_tiny.render(f"{DIFFICULTIES[key]['name']}: {desc}", True, (150, 150, 150))
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, y_pos))
            self.screen.blit(text, text_rect)
            y_pos += 30
        
        # 确定按钮
        self.diff_back_button.draw(self.screen)
    
    def _draw_about(self):
        """绘制关于页面"""
        # 标题
        title_surface = self.font_large.render("游戏说明", True, WHITE)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 80))
        self.screen.blit(title_surface, title_rect)
        
        # 说明文本
        instructions = [
            "【游戏角色】",
            "",
            "高频啸叫（蓝色）- 方向键控制",
            "  - 可以穿透薄墙",
            "  - 发射高频声波激活高处开关",
            "",
            "低频底噪（红色）- WASD控制",
            "  - 发射低频声波引起重物共振",
            "",
            "【游戏机制】",
            "",
            "波形叠加：当高频和低频声波交汇时，",
            "         会产生驻波，可以激活特殊开关！",
            "",
            "【操作说明】",
            "J键 - 高频啸叫发射声波",
            "K键 - 低频底噪发射声波",
            "R键 - 重新开始当前关卡",
            "ESC键 - 暂停游戏",
            "",
            "【游戏目标】",
            "两位玩家同时到达金色目标区域即可过关！"
        ]
        
        y_pos = 140
        for line in instructions:
            if line.startswith("【"):
                # 标题行
                text = self.font_medium.render(line, True, (255, 215, 0))
            elif "高频" in line and "蓝色" in line:
                text = self.font_small.render(line, True, HIGH_FREQ_COLOR)
            elif "低频" in line and "红色" in line:
                text = self.font_small.render(line, True, LOW_FREQ_COLOR)
            else:
                text = self.font_tiny.render(line, True, (200, 200, 200))
            
            text_rect = text.get_rect(x=100, y=y_pos)
            self.screen.blit(text, text_rect)
            y_pos += 28 if line else 15
        
        # 返回按钮
        self.about_back_button.draw(self.screen)
    
    def run(self):
        """运行菜单主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return self.result
