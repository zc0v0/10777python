import pygame
import math
from config import (
    PLAYER_SIZE, PLAYER_SPEED, GRAVITY, JUMP_FORCE,
    HIGH_FREQ_COLOR, LOW_FREQ_COLOR,
    HIGH_FREQ_WAVELENGTH, LOW_FREQ_WAVELENGTH,
    WAVE_SPEED, WAVE_AMPLITUDE
)


class Player(pygame.sprite.Sprite):
    """玩家基类"""
    
    def __init__(self, x, y, color, name):
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
        self.color = color
        self.name = name
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 移动属性
        self.velocity_x = 0
        self.velocity_y = 0
        self.on_ground = False
        
        # 玩家搭载/踩踏属性
        self.carrying = None  # 当前搭载的玩家（站在我身上的玩家）
        self.riding = None    # 当前站在哪个玩家身上
        self.carried_by = None  # 被谁搭载
        
        # 波形发射属性
        self.wave_timer = 0
        self.wave_cooldown = 30
        self.waves = []
        
        # 绘制角色
        self._draw_player()
    
    def _draw_player(self):
        """绘制角色外观"""
        # 主体圆形
        pygame.draw.ellipse(self.image, self.color, (0, 0, PLAYER_SIZE, PLAYER_SIZE))
        # 发光效果
        pygame.draw.ellipse(self.image, self.color + (128,), 
                           (-5, -5, PLAYER_SIZE + 10, PLAYER_SIZE + 10), 5)
    
    def update(self, walls, thin_walls, level):
        """更新角色状态"""
        # 应用重力
        self.velocity_y += GRAVITY
        
        # 水平移动
        self.rect.x += self.velocity_x
        self._check_horizontal_collision(walls, thin_walls)
        
        # 垂直移动
        self.rect.y += self.velocity_y
        self._check_vertical_collision(walls, thin_walls)
        
        # 边界检查
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > level.width:
            self.rect.right = level.width
        if self.rect.bottom > level.height:
            self.rect.bottom = level.height
            self.velocity_y = 0
            self.on_ground = True
        
        # 更新波形冷却
        if self.wave_timer > 0:
            self.wave_timer -= 1
    
    def _check_horizontal_collision(self, walls, thin_walls):
        """检查水平碰撞"""
        # 检查普通墙壁
        for wall in walls:
            if self.rect.colliderect(wall):
                if self.velocity_x > 0:
                    self.rect.right = wall.left
                elif self.velocity_x < 0:
                    self.rect.left = wall.right
                self.velocity_x = 0
        
        # 检查薄墙 - 不同角色有不同行为
        self._check_thin_wall_collision(thin_walls)
    
    def _check_thin_wall_collision(self, thin_walls):
        """检查薄墙碰撞 - 基类不处理"""
        for wall in thin_walls:
            if self.rect.colliderect(wall):
                if self.velocity_x > 0:
                    self.rect.right = wall.left
                elif self.velocity_x < 0:
                    self.rect.left = wall.right
                self.velocity_x = 0
    
    def _check_vertical_collision(self, walls, thin_walls):
        """检查垂直碰撞"""
        self.on_ground = False
        
        # 检查普通墙壁
        for wall in walls:
            if self.rect.colliderect(wall):
                if self.velocity_y > 0:
                    self.rect.bottom = wall.top
                    self.on_ground = True
                elif self.velocity_y < 0:
                    self.rect.top = wall.bottom
                self.velocity_y = 0
        
        # 检查薄墙
        for wall in thin_walls:
            if self.rect.colliderect(wall):
                if self.velocity_y > 0:
                    self.rect.bottom = wall.top
                    self.on_ground = True
                elif self.velocity_y < 0:
                    self.rect.top = wall.bottom
                self.velocity_y = 0
    
    def move_left(self, speed):
        """向左移动"""
        self.velocity_x = -speed
    
    def move_right(self, speed):
        """向右移动"""
        self.velocity_x = speed
    
    def stop(self):
        """停止移动"""
        self.velocity_x = 0
    
    def jump(self):
        """跳跃"""
        if self.on_ground:
            # 如果正在被搭载，先解除关系
            if self.riding and self.carried_by:
                self.carried_by.carrying = None
                self.riding = False
                self.carried_by = None
                # 从另一个玩家身上跳起来可以获得额外的跳跃力
                self.velocity_y = JUMP_FORCE * 1.2
            else:
                self.velocity_y = JUMP_FORCE
            self.on_ground = False
    
    def emit_wave(self, direction):
        """发射声波 - 由子类实现"""
        pass
    
    def update_waves(self, screen_rect):
        """更新声波"""
        for wave in self.waves[:]:
            wave.update()
            if not wave.active or not wave.rect.colliderect(screen_rect):
                self.waves.remove(wave)
    
    def draw_waves(self, surface):
        """绘制声波"""
        for wave in self.waves:
            wave.draw(surface)


class HighFreqPlayer(Player):
    """高频啸叫 - 能穿透薄墙，激活高处开关"""
    
    def __init__(self, x, y):
        super().__init__(x, y, HIGH_FREQ_COLOR, "高频啸叫")
        self.frequency = "high"
    
    def _check_thin_wall_collision(self, thin_walls):
        """高频角色可以穿透薄墙"""
        # 高频角色不与薄墙发生水平碰撞（可以穿透）
        pass
    
    def emit_wave(self, direction):
        """发射高频声波 - 波长短，频率高"""
        if self.wave_timer <= 0:
            wave = SoundWave(
                self.rect.centerx,
                self.rect.centery,
                direction,
                HIGH_FREQ_WAVELENGTH,
                WAVE_AMPLITUDE * 0.8,
                WAVE_SPEED * 1.2,
                HIGH_FREQ_COLOR,
                "high"
            )
            self.waves.append(wave)
            self.wave_timer = self.wave_cooldown


class LowFreqPlayer(Player):
    """低频底噪 - 能引起重物共振"""
    
    def __init__(self, x, y):
        super().__init__(x, y, LOW_FREQ_COLOR, "低频底噪")
        self.frequency = "low"
    
    def emit_wave(self, direction):
        """发射低频声波 - 波长长，振幅大"""
        if self.wave_timer <= 0:
            wave = SoundWave(
                self.rect.centerx,
                self.rect.centery,
                direction,
                LOW_FREQ_WAVELENGTH,
                WAVE_AMPLITUDE * 1.5,
                WAVE_SPEED * 0.8,
                LOW_FREQ_COLOR,
                "low"
            )
            self.waves.append(wave)
            self.wave_timer = self.wave_cooldown


class SoundWave:
    """声波类 - 实现波形物理"""
    
    def __init__(self, x, y, direction, wavelength, amplitude, speed, color, freq_type):
        self.x = x
        self.y = y
        self.direction = direction  # 1 = 右, -1 = 左
        self.wavelength = wavelength
        self.amplitude = amplitude
        self.speed = speed
        self.color = color
        self.freq_type = freq_type  # "high" or "low"
        
        self.phase = 0
        self.active = True
        self.lifetime = 0
        self.max_lifetime = 120
        
        # 碰撞检测
        self.rect = pygame.Rect(x - wavelength, y - amplitude * 2, 
                                wavelength * 2, amplitude * 4)
    
    def update(self):
        """更新声波状态"""
        self.x += self.direction * self.speed
        self.phase += 0.2
        self.lifetime += 1
        
        # 更新碰撞矩形
        self.rect.centerx = self.x
        self.rect.centery = self.y
        
        # 检查生命周期
        if self.lifetime >= self.max_lifetime:
            self.active = False
    
    def draw(self, surface):
        """绘制声波 - 使用正弦波形"""
        points = []
        for i in range(-int(self.wavelength), int(self.wavelength), 5):
            # 正弦函数计算波的形状
            wave_y = self.y + self.amplitude * math.sin(
                (self.phase + i * 2 * math.pi / self.wavelength)
            )
            points.append((self.x + i * self.direction, wave_y))
        
        if len(points) >= 2:
            # 绘制波形线
            pygame.draw.lines(surface, self.color, False, points, 3)
            
            # 绘制发光效果
            for point in points[::3]:
                pygame.draw.circle(surface, self.color + (100,), 
                                  (int(point[0]), int(point[1])), 5)
    
    def get_wave_value_at(self, x, y):
        """计算指定位置的波形值（用于叠加）"""
        dx = x - self.x
        distance = abs(dx)
        
        if distance > self.wavelength * 2:
            return 0
        
        # 计算相位偏移
        phase_offset = dx * 2 * math.pi / self.wavelength
        # 振幅随距离衰减
        attenuation = max(0, 1 - distance / (self.wavelength * 2))
        
        return self.amplitude * attenuation * math.sin(self.phase + phase_offset)
