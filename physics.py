import pygame
import math
from config import (
    STANDING_WAVE_COLOR, HIGH_FREQ_COLOR, LOW_FREQ_COLOR,
    HIGH_FREQ_WAVELENGTH, LOW_FREQ_WAVELENGTH
)


class WavePhysics:
    """波形物理系统 - 处理波形叠加和驻波"""
    
    def __init__(self):
        self.standing_waves = []
        self.standing_wave_nodes = []
    
    def check_wave_overlap(self, high_waves, low_waves):
        """检查高频和低频波形是否重叠，产生驻波"""
        self.standing_waves = []
        self.standing_wave_nodes = []
        
        for high_wave in high_waves:
            for low_wave in low_waves:
                # 检查波形是否在空间上重叠
                if self._waves_overlap(high_wave, low_wave):
                    # 计算驻波区域
                    standing_wave = self._calculate_standing_wave(high_wave, low_wave)
                    if standing_wave:
                        self.standing_waves.append(standing_wave)
                        # 计算驻波节点
                        nodes = self._calculate_nodes(standing_wave)
                        self.standing_wave_nodes.extend(nodes)
    
    def _waves_overlap(self, wave1, wave2):
        """检查两个波形是否重叠"""
        # 简单的矩形碰撞检测
        return wave1.rect.colliderect(wave2.rect)
    
    def _calculate_standing_wave(self, high_wave, low_wave):
        """计算驻波参数"""
        # 计算重叠区域
        overlap_left = max(high_wave.x - high_wave.wavelength, 
                          low_wave.x - low_wave.wavelength)
        overlap_right = min(high_wave.x + high_wave.wavelength, 
                           low_wave.x + low_wave.wavelength)
        
        if overlap_right <= overlap_left:
            return None
        
        # 计算驻波的中心位置和振幅
        center_x = (overlap_left + overlap_right) / 2
        center_y = (high_wave.y + low_wave.y) / 2
        
        # 驻波振幅是两波振幅的叠加
        amplitude = high_wave.amplitude + low_wave.amplitude
        
        return {
            "x": center_x,
            "y": center_y,
            "left": overlap_left,
            "right": overlap_right,
            "amplitude": amplitude,
            "high_wave": high_wave,
            "low_wave": low_wave,
            "phase": (high_wave.phase + low_wave.phase) / 2
        }
    
    def _calculate_nodes(self, standing_wave):
        """计算驻波的节点位置（波谷和波峰）"""
        nodes = []
        wavelength = min(HIGH_FREQ_WAVELENGTH, LOW_FREQ_WAVELENGTH)
        
        # 在重叠区域内计算节点
        left = standing_wave["left"]
        right = standing_wave["right"]
        
        # 每半个波长一个节点
        x = left
        while x <= right:
            # 计算该位置的波形值
            wave_value = self._get_combined_wave_value(
                standing_wave["high_wave"], 
                standing_wave["low_wave"], 
                x, standing_wave["y"]
            )
            
            nodes.append({
                "x": x,
                "y": standing_wave["y"],
                "value": wave_value,
                "is_antinode": abs(wave_value) > standing_wave["amplitude"] * 0.8
            })
            
            x += wavelength / 2
        
        return nodes
    
    def _get_combined_wave_value(self, wave1, wave2, x, y):
        """计算两个波形在指定位置的叠加值"""
        value1 = wave1.get_wave_value_at(x, y)
        value2 = wave2.get_wave_value_at(x, y)
        return value1 + value2
    
    def get_wave_intensity_at(self, x, y, high_waves, low_waves):
        """获取指定位置的波形强度"""
        total_intensity = 0
        
        for wave in high_waves + low_waves:
            value = wave.get_wave_value_at(x, y)
            total_intensity += abs(value)
        
        return total_intensity
    
    def is_standing_wave_at(self, x, y, threshold=0.5):
        """检查指定位置是否存在驻波"""
        for node in self.standing_wave_nodes:
            distance = math.sqrt((x - node["x"])**2 + (y - node["y"])**2)
            if distance < 50 and node["is_antinode"]:
                return True
        return False
    
    def draw_standing_waves(self, surface):
        """绘制驻波效果"""
        for sw in self.standing_waves:
            # 绘制驻波区域
            left = int(sw["left"])
            right = int(sw["right"])
            center_y = int(sw["y"])
            amplitude = int(sw["amplitude"])
            
            # 绘制驻波波形
            points = []
            for x in range(left, right + 1, 5):
                wave_value = self._get_combined_wave_value(
                    sw["high_wave"], sw["low_wave"], x, center_y
                )
                points.append((x, center_y + wave_value))
            
            if len(points) >= 2:
                # 绘制主波形
                pygame.draw.lines(surface, STANDING_WAVE_COLOR, False, points, 4)
                
                # 绘制发光效果
                for point in points[::2]:
                    pygame.draw.circle(surface, (255, 255, 200), 
                                      (int(point[0]), int(point[1])), 6)
        
        # 绘制节点
        for node in self.standing_wave_nodes:
            if node["is_antinode"]:
                # 波腹（能量最强点）- 绘制闪烁的亮点
                pygame.draw.circle(surface, (255, 255, 0), 
                                  (int(node["x"]), int(node["y"])), 10, 2)
                pygame.draw.circle(surface, (255, 255, 200), 
                                  (int(node["x"]), int(node["y"])), 5)


class ResonanceSystem:
    """共振系统 - 处理低频波与重物的共振"""
    
    def __init__(self):
        self.resonating_objects = []
    
    def check_resonance(self, low_waves, heavy_objects):
        """检查低频波是否与重物产生共振"""
        self.resonating_objects = []
        
        for wave in low_waves:
            for obj in heavy_objects:
                if self._check_wave_object_overlap(wave, obj):
                    # 检查是否满足共振条件
                    if self._is_resonant_frequency(wave, obj):
                        if obj not in self.resonating_objects:
                            self.resonating_objects.append(obj)
                            obj.start_resonance()
    
    def _check_wave_object_overlap(self, wave, obj):
        """检查波形是否与物体重叠"""
        return wave.rect.colliderect(obj.rect)
    
    def _is_resonant_frequency(self, wave, obj):
        """检查波形频率是否与物体固有频率匹配"""
        # 简化模型：低频波能与所有重物产生共振
        # 可以基于波长和物体大小来判断
        size_match = obj.rect.width >= wave.wavelength * 0.5
        return wave.freq_type == "low" and size_match
    
    def update_resonating_objects(self):
        """更新共振中的物体"""
        for obj in self.resonating_objects[:]:
            obj.update_resonance()
            if not obj.is_resonating:
                self.resonating_objects.remove(obj)


class SwitchActivator:
    """开关激活系统 - 处理高频波与开关的交互"""
    
    def __init__(self):
        self.activated_switches = []
    
    def check_switch_activation(self, high_waves, switches):
        """检查高频波是否激活了开关"""
        self.activated_switches = []
        
        for wave in high_waves:
            for switch in switches:
                if switch.activated:
                    continue
                
                # 检查波形是否与开关重叠
                if wave.rect.colliderect(switch.rect):
                    # 检查是否满足激活条件
                    if self._can_activate_switch(wave, switch):
                        switch.activate()
                        self.activated_switches.append(switch)
    
    def _can_activate_switch(self, wave, switch):
        """检查波形是否能激活开关"""
        # 高频波可以激活高处的开关
        # 检查开关位置是否足够高
        is_high_position = switch.rect.y < 400  # 简单判断高处
        return wave.freq_type == "high" and is_high_position
    
    def check_standing_wave_activation(self, wave_physics, special_switches):
        """检查驻波是否激活了特殊开关"""
        for switch in special_switches:
            if switch.activated:
                continue
            
            # 检查开关位置是否在驻波节点
            if wave_physics.is_standing_wave_at(switch.rect.centerx, switch.rect.centery):
                switch.activate()
                self.activated_switches.append(switch)
