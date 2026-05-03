import pygame
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, TITLE,
    PLAYER_SPEED, DIFFICULTIES,
    WHITE, BLACK, HIGH_FREQ_COLOR, LOW_FREQ_COLOR,
    get_font
)
from characters import HighFreqPlayer, LowFreqPlayer
from physics import WavePhysics, ResonanceSystem, SwitchActivator
from levels import get_level, get_total_levels


class Game:
    """游戏主类"""
    
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock
        self.running = True
        self.paused = False
        self.game_over = False
        self.level_complete = False
        
        # 当前关卡信息
        self.current_level_id = 1
        self.difficulty = "normal"
        self.level = None
        
        # 玩家
        self.high_freq_player = None
        self.low_freq_player = None
        
        # 物理系统
        self.wave_physics = WavePhysics()
        self.resonance_system = ResonanceSystem()
        self.switch_activator = SwitchActivator()
        
        # 游戏状态
        self.state = "menu"  # menu, playing, paused, level_complete, game_over
        
        # 按键状态
        self.keys_pressed = {}
        
        # 界面元素
        self.font_large = get_font(72)
        self.font_medium = get_font(48)
        self.font_small = get_font(32)
        self.font_tiny = get_font(24)
        
        # 关卡完成计时器
        self.complete_timer = 0
        
    def start_game(self, level_id, difficulty="normal"):
        """开始游戏"""
        self.current_level_id = level_id
        self.difficulty = difficulty
        self.level = get_level(level_id, difficulty)
        
        if not self.level:
            return
        
        # 根据难度调整设置
        diff_settings = DIFFICULTIES[difficulty]
        self.player_speed = diff_settings["player_speed"]
        
        # 创建玩家
        hx, hy = self.level.high_freq_start
        lx, ly = self.level.low_freq_start
        
        self.high_freq_player = HighFreqPlayer(hx, hy)
        self.low_freq_player = LowFreqPlayer(lx, ly)
        
        # 重置物理系统
        self.wave_physics = WavePhysics()
        self.resonance_system = ResonanceSystem()
        self.switch_activator = SwitchActivator()
        
        # 重置游戏状态
        self.state = "playing"
        self.paused = False
        self.game_over = False
        self.level_complete = False
        self.complete_timer = 0
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                self.state = "quit"
            
            elif event.type == pygame.KEYDOWN:
                self.keys_pressed[event.key] = True
                
                # 暂停/继续
                if event.key == pygame.K_ESCAPE:
                    if self.state == "playing":
                        self.state = "paused"
                    elif self.state == "paused":
                        self.state = "playing"
                
                # 关卡完成后按任意键返回菜单
                elif self.state == "level_complete":
                    self.state = "menu"
                
                # 高频玩家发射声波 (J键)
                elif event.key == pygame.K_j and self.state == "playing":
                    direction = 1 if self.high_freq_player.velocity_x >= 0 else -1
                    self.high_freq_player.emit_wave(direction)
                
                # 低频玩家发射声波 (K键)
                elif event.key == pygame.K_k and self.state == "playing":
                    direction = 1 if self.low_freq_player.velocity_x >= 0 else -1
                    self.low_freq_player.emit_wave(direction)
                
                # 重新开始当前关卡 (R键)
                elif event.key == pygame.K_r and self.state in ["playing", "paused"]:
                    self.start_game(self.current_level_id, self.difficulty)
            
            elif event.type == pygame.KEYUP:
                if event.key in self.keys_pressed:
                    del self.keys_pressed[event.key]
    
    def update(self):
        """更新游戏状态"""
        if self.state != "playing":
            return
        
        if not self.level:
            return
        
        # 处理玩家输入
        self._handle_player_input()
        
        # 保存玩家移动前的位置
        old_high_x = self.high_freq_player.rect.x
        old_low_x = self.low_freq_player.rect.x
        
        # 更新玩家
        wall_rects = self.level.get_wall_rects()
        thin_wall_rects = self.level.get_thin_wall_rects()
        
        self.high_freq_player.update(wall_rects, thin_wall_rects, self.level)
        self.low_freq_player.update(wall_rects, thin_wall_rects, self.level)
        
        # 检查玩家之间的踩踏/搭载
        self._check_player_collision()
        
        # 处理搭载移动（下方玩家移动时，上方玩家也跟着移动）
        self._handle_carriage_movement(old_high_x, old_low_x)
        
        # 更新关卡元素
        self.level.update()
        
        # 更新声波
        screen_rect = self.screen.get_rect()
        self.high_freq_player.update_waves(screen_rect)
        self.low_freq_player.update_waves(screen_rect)
        
        # 物理系统更新
        self._update_physics()
        
        # 检查关卡完成
        self._check_level_complete()
        
        # 检查游戏结束（玩家掉落等）
        self._check_game_over()
    
    def _handle_player_input(self):
        """处理玩家输入"""
        # 高频玩家控制（箭头键）
        if pygame.K_LEFT in self.keys_pressed:
            self.high_freq_player.move_left(self.player_speed)
        elif pygame.K_RIGHT in self.keys_pressed:
            self.high_freq_player.move_right(self.player_speed)
        else:
            if self.high_freq_player.velocity_x != 0:
                self.high_freq_player.stop()
        
        if pygame.K_UP in self.keys_pressed:
            self.high_freq_player.jump()
        
        # 低频玩家控制（WASD键）
        if pygame.K_a in self.keys_pressed:
            self.low_freq_player.move_left(self.player_speed)
        elif pygame.K_d in self.keys_pressed:
            self.low_freq_player.move_right(self.player_speed)
        else:
            if self.low_freq_player.velocity_x != 0:
                self.low_freq_player.stop()
        
        if pygame.K_w in self.keys_pressed:
            self.low_freq_player.jump()
    
    def _update_physics(self):
        """更新物理系统"""
        # 获取所有波形
        high_waves = self.high_freq_player.waves
        low_waves = self.low_freq_player.waves
        
        # 检查波形叠加产生驻波
        self.wave_physics.check_wave_overlap(high_waves, low_waves)
        
        # 检查低频波与重物共振
        self.resonance_system.check_resonance(low_waves, self.level.heavy_objects)
        self.resonance_system.update_resonating_objects()
        
        # 检查高频波激活开关
        self.switch_activator.check_switch_activation(
            high_waves, 
            self.level.high_switches
        )
        
        # 检查驻波激活特殊开关
        self.switch_activator.check_standing_wave_activation(
            self.wave_physics,
            self.level.standing_switches
        )
        
        # 检查普通开关（玩家触摸）
        self._check_switch_touch()
    
    def _check_switch_touch(self):
        """检查玩家是否触摸开关"""
        for switch in self.level.switches:
            if switch.activated:
                continue
            
            # 高频玩家触摸
            if self.high_freq_player.rect.colliderect(switch.rect):
                if switch.switch_type in ["normal", "high_only"]:
                    switch.activate()
                    if switch.linked_object:
                        switch.linked_object.activate()
            
            # 低频玩家触摸
            if self.low_freq_player.rect.colliderect(switch.rect):
                if switch.switch_type == "normal":
                    switch.activate()
                    if switch.linked_object:
                        switch.linked_object.activate()
    
    def _check_level_complete(self):
        """检查关卡是否完成"""
        # 两位玩家都需要到达目标区域
        goal_rect = pygame.Rect(self.level.goal_rect)
        
        high_at_goal = self.high_freq_player.rect.colliderect(goal_rect)
        low_at_goal = self.low_freq_player.rect.colliderect(goal_rect)
        
        if high_at_goal and low_at_goal:
            self.complete_timer += 1
            if self.complete_timer > 60:  # 1秒后确认完成
                self.level_complete = True
                self.state = "level_complete"
        else:
            self.complete_timer = 0
    
    def _check_player_collision(self):
        """检查玩家之间的碰撞，处理踩踏/搭载关系"""
        p1 = self.high_freq_player
        p2 = self.low_freq_player
        
        # 清除之前的搭载关系（如果玩家不再接触）
        if p1.carrying:
            # 检查是否还在搭载范围内
            if not self._is_above_player(p1.carrying, p1):
                p1.carrying.riding = None
                p1.carrying.carried_by = None
                p1.carrying = None
        
        if p2.carrying:
            if not self._is_above_player(p2.carrying, p2):
                p2.carrying.riding = None
                p2.carrying.carried_by = None
                p2.carrying = None
        
        # 检查新的碰撞
        if p1.rect.colliderect(p2.rect):
            # 检查垂直方向的位置关系
            if self._is_above_player(p1, p2) and p1.velocity_y >= 0:
                # p1 在 p2 上方且正在下落 - p1 站在 p2 身上
                if p2.carrying is None and p1.riding is None:
                    p1.rect.bottom = p2.rect.top
                    p1.velocity_y = 0
                    p1.on_ground = True
                    p1.riding = True
                    p1.carried_by = p2
                    p2.carrying = p1
            
            elif self._is_above_player(p2, p1) and p2.velocity_y >= 0:
                # p2 在 p1 上方且正在下落 - p2 站在 p1 身上
                if p1.carrying is None and p2.riding is None:
                    p2.rect.bottom = p1.rect.top
                    p2.velocity_y = 0
                    p2.on_ground = True
                    p2.riding = True
                    p2.carried_by = p1
                    p1.carrying = p2
    
    def _is_above_player(self, player_above, player_below):
        """检查一个玩家是否在另一个玩家上方"""
        # 检查垂直位置和水平重叠
        vertical_check = player_above.rect.bottom <= player_below.rect.centery + 10
        horizontal_overlap = (player_above.rect.right > player_below.rect.left and 
                             player_above.rect.left < player_below.rect.right)
        return vertical_check and horizontal_overlap
    
    def _handle_carriage_movement(self, old_high_x, old_low_x):
        """处理搭载移动 - 下方玩家移动时，上方玩家也跟着移动"""
        p1 = self.high_freq_player
        p2 = self.low_freq_player
        
        # 计算玩家的水平位移
        high_delta = p1.rect.x - old_high_x
        low_delta = p2.rect.x - old_low_x
        
        # 如果 p1 搭载着 p2
        if p1.carrying == p2:
            # p1 移动时，p2 也跟着移动（保持在 p1 头顶）
            p2.rect.x += high_delta
            p2.rect.bottom = p1.rect.top
        
        # 如果 p2 搭载着 p1
        if p2.carrying == p1:
            # p2 移动时，p1 也跟着移动（保持在 p2 头顶）
            p1.rect.x += low_delta
            p1.rect.bottom = p2.rect.top
    
    def _check_game_over(self):
        """检查游戏是否结束"""
        # 检查玩家是否掉出屏幕底部
        if self.high_freq_player.rect.bottom > self.level.height + 100:
            self.start_game(self.current_level_id, self.difficulty)
        
        if self.low_freq_player.rect.bottom > self.level.height + 100:
            self.start_game(self.current_level_id, self.difficulty)
    
    def draw(self):
        """绘制游戏"""
        # 背景
        self.screen.fill((30, 30, 50))
        
        if self.state == "playing" or self.state == "paused":
            self._draw_gameplay()
        
        if self.state == "paused":
            self._draw_pause_overlay()
        
        if self.state == "level_complete":
            self._draw_level_complete()
        
        # UI信息
        if self.state in ["playing", "paused"]:
            self._draw_ui()
    
    def _draw_gameplay(self):
        """绘制游戏画面"""
        if not self.level:
            return
        
        # 绘制关卡
        self.level.draw(self.screen)
        
        # 绘制驻波效果（在玩家下方）
        self.wave_physics.draw_standing_waves(self.screen)
        
        # 绘制声波
        self.high_freq_player.draw_waves(self.screen)
        self.low_freq_player.draw_waves(self.screen)
        
        # 绘制玩家
        self.screen.blit(self.high_freq_player.image, self.high_freq_player.rect)
        self.screen.blit(self.low_freq_player.image, self.low_freq_player.rect)
        
        # 绘制关卡提示
        if self.level.hint:
            hint_surface = self.font_tiny.render(self.level.hint, True, (200, 200, 200))
            hint_rect = hint_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30))
            # 背景框
            bg_rect = pygame.Rect(hint_rect.x - 10, hint_rect.y - 5, 
                                  hint_rect.width + 20, hint_rect.height + 10)
            pygame.draw.rect(self.screen, (0, 0, 0, 128), bg_rect)
            self.screen.blit(hint_surface, hint_rect)
    
    def _draw_pause_overlay(self):
        """绘制暂停覆盖层"""
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        # 暂停文字
        pause_text = self.font_large.render("暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, pause_rect)
        
        # 提示文字
        resume_text = self.font_small.render("按 ESC 继续", True, (200, 200, 200))
        resume_rect = resume_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 20))
        self.screen.blit(resume_text, resume_rect)
        
        restart_text = self.font_small.render("按 R 重新开始", True, (200, 200, 200))
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 60))
        self.screen.blit(restart_text, restart_rect)
    
    def _draw_level_complete(self):
        """绘制关卡完成画面"""
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((30, 30, 60))
        self.screen.blit(overlay, (0, 0))
        
        # 完成文字
        complete_text = self.font_large.render("关卡完成！", True, (255, 215, 0))
        complete_rect = complete_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 80))
        self.screen.blit(complete_text, complete_rect)
        
        # 关卡名称
        level_text = self.font_medium.render(
            f"第 {self.current_level_id} 关: {self.level.name}", 
            True, WHITE
        )
        level_rect = level_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(level_text, level_rect)
        
        # 提示文字
        next_text = self.font_small.render("按任意键返回主菜单", True, (200, 200, 200))
        next_rect = next_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 80))
        self.screen.blit(next_text, next_rect)
        
        # 如果有下一关，显示提示
        if self.current_level_id < get_total_levels():
            hint_text = self.font_tiny.render(
                f"下一关: 第 {self.current_level_id + 1} 关", 
                True, (150, 255, 150)
            )
            hint_rect = hint_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 120))
            self.screen.blit(hint_text, hint_rect)
    
    def _draw_ui(self):
        """绘制UI信息"""
        # 左上角关卡信息
        level_info = self.font_small.render(
            f"关卡 {self.current_level_id}: {self.level.name if self.level else ''}", 
            True, WHITE
        )
        self.screen.blit(level_info, (20, 20))
        
        # 难度信息
        diff_info = self.font_tiny.render(
            f"难度: {DIFFICULTIES[self.difficulty]['name']}", 
            True, (180, 180, 180)
        )
        self.screen.blit(diff_info, (20, 55))
        
        # 右上角玩家标识
        high_label = self.font_tiny.render("高频啸叫 (方向键)", True, HIGH_FREQ_COLOR)
        self.screen.blit(high_label, (WINDOW_WIDTH - 200, 20))
        
        low_label = self.font_tiny.render("低频底噪 (WASD)", True, LOW_FREQ_COLOR)
        self.screen.blit(low_label, (WINDOW_WIDTH - 200, 45))
        
        # 操作提示
        controls_text = self.font_tiny.render(
            "J: 高频声波 | K: 低频声波 | R: 重新开始 | ESC: 暂停", 
            True, (150, 150, 150)
        )
        controls_rect = controls_text.get_rect(center=(WINDOW_WIDTH // 2, 20))
        self.screen.blit(controls_text, controls_rect)
    
    def run(self):
        """运行游戏主循环"""
        while self.running and self.state != "menu" and self.state != "quit":
            self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        
        return self.state
