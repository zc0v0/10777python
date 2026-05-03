import pygame
import math
from config import (
    WALL_COLOR, THIN_WALL_COLOR, SWITCH_COLOR, 
    HEAVY_OBJECT_COLOR, DOOR_COLOR, TILE_SIZE
)


class Wall(pygame.sprite.Sprite):
    """普通墙壁 - 所有角色都不能穿透"""
    
    def __init__(self, x, y, width, height):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.image.fill(WALL_COLOR)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 添加边框效果
        pygame.draw.rect(self.image, (100, 50, 10), (0, 0, width, height), 2)


class ThinWall(pygame.sprite.Sprite):
    """薄墙 - 高频角色可以穿透"""
    
    def __init__(self, x, y, width, height):
        super().__init__()
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 绘制半透明薄墙
        self.image.fill(THIN_WALL_COLOR + (180,))
        # 添加虚线边框表示可穿透
        self._draw_dashed_border(width, height)
    
    def _draw_dashed_border(self, width, height):
        """绘制虚线边框"""
        color = (150, 120, 90)
        dash_length = 10
        # 水平虚线
        for x in range(0, width, dash_length * 2):
            pygame.draw.line(self.image, color, (x, 0), (x + dash_length, 0), 2)
            pygame.draw.line(self.image, color, (x, height - 2), (x + dash_length, height - 2), 2)
        # 垂直虚线
        for y in range(0, height, dash_length * 2):
            pygame.draw.line(self.image, color, (0, y), (0, y + dash_length), 2)
            pygame.draw.line(self.image, color, (width - 2, y), (width - 2, y + dash_length), 2)


class Switch(pygame.sprite.Sprite):
    """开关 - 可以被高频波或驻波激活"""
    
    def __init__(self, x, y, switch_type="normal", linked_object=None):
        super().__init__()
        self.width = 40
        self.height = 40
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.switch_type = switch_type  # "normal", "high_only", "standing_only"
        self.linked_object = linked_object  # 链接的门或其他物体
        self.activated = False
        self.activation_time = 0
        self.pulse_phase = 0
        
        self._draw_switch()
    
    def _draw_switch(self):
        """绘制开关外观"""
        self.image.fill((0, 0, 0, 0))
        
        # 底座
        pygame.draw.rect(self.image, (80, 80, 80), (5, 30, 30, 10))
        
        # 开关主体
        if self.activated:
            # 激活状态 - 亮绿色
            color = (100, 255, 100)
            glow_color = (150, 255, 150, 100)
        else:
            # 未激活状态 - 暗绿色
            color = (50, 150, 50)
            glow_color = (70, 180, 70, 50)
        
        pygame.draw.circle(self.image, color, (20, 20), 15)
        pygame.draw.circle(self.image, glow_color, (20, 20), 20, 3)
        
        # 根据类型添加标记
        if self.switch_type == "high_only":
            # 高频开关 - 添加蓝色标记
            pygame.draw.circle(self.image, (0, 191, 255), (20, 20), 8, 2)
        elif self.switch_type == "standing_only":
            # 驻波开关 - 添加黄色标记
            pygame.draw.circle(self.image, (255, 255, 0), (20, 20), 8, 2)
            # 绘制驻波符号
            pygame.draw.arc(self.image, (255, 255, 0), (8, 8, 24, 24), 0, math.pi, 2)
            pygame.draw.arc(self.image, (255, 255, 0), (8, 8, 24, 24), math.pi, 2 * math.pi, 2)
    
    def activate(self):
        """激活开关"""
        if not self.activated:
            self.activated = True
            self.activation_time = pygame.time.get_ticks()
            self._draw_switch()
            # 激活链接的物体
            if self.linked_object:
                self.linked_object.activate()
    
    def deactivate(self):
        """取消激活"""
        if self.activated:
            self.activated = False
            self._draw_switch()
            # 取消激活链接的物体
            if self.linked_object:
                self.linked_object.deactivate()
    
    def update(self):
        """更新开关动画"""
        self.pulse_phase += 0.1
        if self.activated:
            # 激活状态下的脉冲效果
            self._draw_switch()


class HeavyObject(pygame.sprite.Sprite):
    """重物 - 可以被低频波共振移动"""
    
    def __init__(self, x, y, width, height, move_direction=None, move_distance=0):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.original_x = x
        self.original_y = y
        self.move_direction = move_direction  # "horizontal", "vertical"
        self.move_distance = move_distance
        self.target_x = x
        self.target_y = y
        
        self.is_resonating = False
        self.resonance_intensity = 0
        self.resonance_timer = 0
        self.has_moved = False
        
        self._draw_object()
    
    def _draw_object(self):
        """绘制重物外观"""
        # 主体颜色
        self.image.fill(HEAVY_OBJECT_COLOR)
        
        # 添加纹理效果
        width = self.rect.width
        height = self.rect.height
        
        # 边框
        pygame.draw.rect(self.image, (50, 100, 150), (0, 0, width, height), 3)
        
        # 内部纹理线条
        for i in range(0, width, 20):
            pygame.draw.line(self.image, (60, 110, 160), (i, 0), (i, height), 1)
        for i in range(0, height, 20):
            pygame.draw.line(self.image, (60, 110, 160), (0, i), (width, i), 1)
        
        # 如果正在共振，添加特殊效果
        if self.is_resonating:
            # 添加红色共振光晕
            s = pygame.Surface((width, height), pygame.SRCALPHA)
            pygame.draw.rect(s, (255, 100, 100, 100), (0, 0, width, height))
            self.image.blit(s, (0, 0))
    
    def start_resonance(self):
        """开始共振"""
        if not self.is_resonating:
            self.is_resonating = True
            self.resonance_intensity = 0
            self.resonance_timer = 0
    
    def update_resonance(self):
        """更新共振状态"""
        if not self.is_resonating:
            return
        
        self.resonance_timer += 1
        self.resonance_intensity = min(1.0, self.resonance_intensity + 0.02)
        
        # 共振一段时间后移动
        if self.resonance_timer > 60 and not self.has_moved:
            self._move_object()
        
        # 共振效果逐渐消失
        if self.resonance_timer > 180:
            self.is_resonating = False
            self.resonance_intensity = 0
        
        self._draw_object()
    
    def _move_object(self):
        """移动重物"""
        if self.move_direction and self.move_distance > 0 and not self.has_moved:
            if self.move_direction == "horizontal":
                self.target_x = self.original_x + self.move_distance
            elif self.move_direction == "vertical":
                self.target_y = self.original_y + self.move_distance
            self.has_moved = True
    
    def update(self):
        """更新物体位置"""
        # 平滑移动到目标位置
        if self.rect.x < self.target_x:
            self.rect.x = min(self.rect.x + 2, self.target_x)
        elif self.rect.x > self.target_x:
            self.rect.x = max(self.rect.x - 2, self.target_x)
        
        if self.rect.y < self.target_y:
            self.rect.y = min(self.rect.y + 2, self.target_y)
        elif self.rect.y > self.target_y:
            self.rect.y = max(self.rect.y - 2, self.target_y)


class Door(pygame.sprite.Sprite):
    """门 - 需要激活开关才能打开"""
    
    def __init__(self, x, y, width, height, door_type="normal"):
        super().__init__()
        self.width = width
        self.height = height
        self.image = pygame.Surface((width, height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        self.door_type = door_type  # "normal", "both_players"
        self.is_open = False
        self.open_progress = 0  # 0 = 关闭, 1 = 完全打开
        self.required_switches = []
        
        self._draw_door()
    
    def _draw_door(self):
        """绘制门外观"""
        self.image.fill((0, 0, 0, 0))
        
        if not self.is_open or self.open_progress < 1:
            # 绘制关闭的门
            door_width = int(self.width * (1 - self.open_progress))
            if door_width > 0:
                # 门框
                pygame.draw.rect(self.image, (180, 150, 0), 
                               (0, 0, door_width, self.height))
                # 门板
                pygame.draw.rect(self.image, DOOR_COLOR, 
                               (5, 5, door_width - 10, self.height - 10))
                # 门把手
                if door_width > 30:
                    pygame.draw.circle(self.image, (200, 170, 0), 
                                      (door_width - 15, self.height // 2), 5)
        else:
            # 绘制打开的门（只是边框）
            pygame.draw.rect(self.image, (180, 150, 0, 100), 
                           (0, 0, self.width, self.height), 3)
    
    def add_required_switch(self, switch):
        """添加需要激活的开关"""
        self.required_switches.append(switch)
        switch.linked_object = self
    
    def activate(self):
        """激活门（检查所有开关是否激活）"""
        all_activated = all(s.activated for s in self.required_switches)
        if all_activated and not self.is_open:
            self.is_open = True
    
    def deactivate(self):
        """取消激活门"""
        self.is_open = False
    
    def update(self):
        """更新门的开启动画"""
        if self.is_open and self.open_progress < 1:
            self.open_progress = min(1, self.open_progress + 0.05)
        elif not self.is_open and self.open_progress > 0:
            self.open_progress = max(0, self.open_progress - 0.05)
        
        self._draw_door()
    
    def is_blocking(self):
        """检查门是否阻挡移动"""
        return self.open_progress < 0.9


class Level:
    """关卡类 - 包含关卡的所有元素"""
    
    def __init__(self, level_id, name, difficulty="normal"):
        self.level_id = level_id
        self.name = name
        self.difficulty = difficulty
        
        # 关卡尺寸
        self.width = 1200
        self.height = 700
        
        # 游戏元素组
        self.walls = pygame.sprite.Group()
        self.thin_walls = pygame.sprite.Group()
        self.switches = pygame.sprite.Group()
        self.heavy_objects = pygame.sprite.Group()
        self.doors = pygame.sprite.Group()
        self.high_switches = pygame.sprite.Group()  # 只能用高频激活的开关
        self.standing_switches = pygame.sprite.Group()  # 只能用驻波激活的开关
        
        # 玩家起始位置
        self.high_freq_start = (100, 600)
        self.low_freq_start = (200, 600)
        
        # 关卡完成目标
        self.goal_rect = pygame.Rect(1100, 100, 60, 60)
        
        # 关卡提示
        self.hint = ""
    
    def add_wall(self, x, y, width, height):
        """添加普通墙壁"""
        wall = Wall(x, y, width, height)
        self.walls.add(wall)
        return wall
    
    def add_thin_wall(self, x, y, width, height):
        """添加薄墙"""
        wall = ThinWall(x, y, width, height)
        self.thin_walls.add(wall)
        return wall
    
    def add_switch(self, x, y, switch_type="normal"):
        """添加开关"""
        switch = Switch(x, y, switch_type)
        self.switches.add(switch)
        if switch_type == "high_only":
            self.high_switches.add(switch)
        elif switch_type == "standing_only":
            self.standing_switches.add(switch)
        return switch
    
    def add_heavy_object(self, x, y, width, height, move_direction=None, move_distance=0):
        """添加重物"""
        obj = HeavyObject(x, y, width, height, move_direction, move_distance)
        self.heavy_objects.add(obj)
        return obj
    
    def add_door(self, x, y, width, height, door_type="normal"):
        """添加门"""
        door = Door(x, y, width, height, door_type)
        self.doors.add(door)
        return door
    
    def get_wall_rects(self):
        """获取所有墙壁的矩形列表（用于碰撞检测）"""
        rects = [wall.rect for wall in self.walls]
        # 添加阻挡的门
        for door in self.doors:
            if door.is_blocking():
                rects.append(door.rect)
        return rects
    
    def get_thin_wall_rects(self):
        """获取所有薄墙的矩形列表"""
        return [wall.rect for wall in self.thin_walls]
    
    def update(self):
        """更新关卡所有元素"""
        self.switches.update()
        self.heavy_objects.update()
        self.doors.update()
    
    def draw(self, surface):
        """绘制关卡所有元素"""
        self.walls.draw(surface)
        self.thin_walls.draw(surface)
        self.doors.draw(surface)
        self.heavy_objects.draw(surface)
        self.switches.draw(surface)
        
        # 绘制目标点
        pygame.draw.rect(surface, (255, 215, 0), self.goal_rect, 4)
        pygame.draw.rect(surface, (255, 255, 200, 100), 
                        (self.goal_rect.x + 10, self.goal_rect.y + 10, 
                         40, 40))
