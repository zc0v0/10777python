import pygame
from level_elements import Level


def create_level_1(difficulty="normal"):
    """关卡1：基础教学 - 学习基本移动和高频穿墙"""
    level = Level(1, "声波入门", difficulty)
    level.hint = "提示：高频啸叫（蓝色）可以穿透薄墙！使用方向键移动，空格跳跃，J键发射声波"
    
    # 玩家起始位置
    level.high_freq_start = (100, 600)
    level.low_freq_start = (200, 600)
    
    # 地面
    level.add_wall(0, 650, 1200, 50)
    
    # 平台
    level.add_wall(300, 500, 200, 20)
    level.add_wall(600, 400, 150, 20)
    level.add_wall(900, 300, 200, 20)
    
    # 薄墙 - 高频可以穿过
    level.add_thin_wall(500, 400, 20, 250)
    
    # 门和开关
    door1 = level.add_door(800, 550, 20, 100)
    switch1 = level.add_switch(700, 360, "high_only")
    door1.add_required_switch(switch1)
    
    # 目标位置
    level.goal_rect = pygame.Rect(1050, 240, 60, 60)
    
    return level


def create_level_2(difficulty="normal"):
    """关卡2：低频共振 - 学习使用低频波移动重物"""
    level = Level(2, "共振之力", difficulty)
    level.hint = "提示：低频底噪（红色）可以用声波使重物共振！K键发射声波"
    
    # 玩家起始位置
    level.high_freq_start = (100, 600)
    level.low_freq_start = (200, 600)
    
    # 地面
    level.add_wall(0, 650, 1200, 50)
    
    # 平台
    level.add_wall(200, 500, 150, 20)
    level.add_wall(500, 450, 200, 20)
    level.add_wall(850, 350, 200, 20)
    
    # 墙壁
    level.add_wall(700, 450, 20, 200)
    
    # 重物 - 可以被低频波共振移动
    level.add_heavy_object(550, 350, 100, 100, "horizontal", 150)
    
    # 门和开关
    door1 = level.add_door(800, 550, 20, 100)
    switch1 = level.add_switch(750, 410, "normal")
    door1.add_required_switch(switch1)
    
    # 目标位置
    level.goal_rect = pygame.Rect(1000, 290, 60, 60)
    
    return level


def create_level_3(difficulty="normal"):
    """关卡3：驻波入门 - 学习使用两种波形叠加产生驻波"""
    level = Level(3, "驻波初现", difficulty)
    level.hint = "提示：让高频和低频声波在特定位置交汇，产生驻波可以激活特殊开关！"
    
    # 玩家起始位置
    level.high_freq_start = (100, 600)
    level.low_freq_start = (200, 600)
    
    # 地面
    level.add_wall(0, 650, 1200, 50)
    
    # 平台
    level.add_wall(150, 500, 100, 20)
    level.add_wall(400, 450, 150, 20)
    level.add_wall(700, 400, 150, 20)
    level.add_wall(950, 300, 150, 20)
    
    # 薄墙
    level.add_thin_wall(300, 450, 20, 200)
    
    # 墙壁
    level.add_wall(600, 400, 20, 250)
    
    # 特殊开关 - 需要驻波激活
    door1 = level.add_door(900, 550, 20, 100)
    switch1 = level.add_switch(550, 350, "standing_only")
    door1.add_required_switch(switch1)
    
    # 目标位置
    level.goal_rect = pygame.Rect(1000, 240, 60, 60)
    
    return level


def create_level_4(difficulty="normal"):
    """关卡4：综合挑战 - 需要同时使用多种能力"""
    level = Level(4, "双音协奏", difficulty)
    level.hint = "提示：需要两位玩家配合，高频穿墙激活开关，低频共振移动重物，最后共同产生驻波！"
    
    # 玩家起始位置
    level.high_freq_start = (100, 600)
    level.low_freq_start = (200, 600)
    
    # 地面
    level.add_wall(0, 650, 1200, 50)
    
    # 复杂平台结构
    level.add_wall(100, 550, 100, 20)
    level.add_wall(300, 480, 120, 20)
    level.add_wall(500, 400, 100, 20)
    level.add_wall(700, 350, 120, 20)
    level.add_wall(900, 280, 100, 20)
    level.add_wall(1050, 200, 100, 20)
    
    # 薄墙区域
    level.add_thin_wall(250, 480, 20, 170)
    
    # 墙壁
    level.add_wall(450, 400, 20, 250)
    level.add_wall(650, 350, 20, 300)
    
    # 重物
    level.add_heavy_object(550, 500, 80, 80, "horizontal", 100)
    
    # 多个门和开关
    # 门1 - 需要高频开关
    door1 = level.add_door(400, 550, 20, 100)
    switch1 = level.add_switch(350, 440, "high_only")
    door1.add_required_switch(switch1)
    
    # 门2 - 需要驻波开关
    door2 = level.add_door(850, 550, 20, 100)
    switch2 = level.add_switch(600, 300, "standing_only")
    door2.add_required_switch(switch2)
    
    # 门3 - 需要普通开关
    door3 = level.add_door(1000, 450, 20, 100)
    switch3 = level.add_switch(950, 240, "normal")
    door3.add_required_switch(switch3)
    
    # 目标位置
    level.goal_rect = pygame.Rect(1070, 140, 60, 60)
    
    return level


def create_level_5(difficulty="normal"):
    """关卡5：最终挑战 - 复杂的声学机关"""
    level = Level(5, "声波迷宫", difficulty)
    level.hint = "提示：这是最终挑战！需要精确配合，在正确的时机和位置产生驻波！"
    
    # 玩家起始位置
    level.high_freq_start = (80, 600)
    level.low_freq_start = (180, 600)
    
    # 地面
    level.add_wall(0, 650, 1200, 50)
    
    # 复杂的多层平台
    level.add_wall(50, 550, 80, 20)
    level.add_wall(200, 500, 100, 20)
    level.add_wall(380, 450, 80, 20)
    level.add_wall(520, 380, 100, 20)
    level.add_wall(700, 320, 80, 20)
    level.add_wall(850, 260, 100, 20)
    level.add_wall(1020, 200, 120, 20)
    level.add_wall(1020, 400, 80, 20)
    
    # 薄墙（高频可穿越）
    level.add_thin_wall(150, 500, 20, 150)
    level.add_thin_wall(480, 380, 20, 270)
    level.add_thin_wall(800, 260, 20, 390)
    
    # 墙壁
    level.add_wall(320, 450, 20, 200)
    level.add_wall(650, 320, 20, 330)
    level.add_wall(980, 200, 20, 450)
    
    # 多个重物
    level.add_heavy_object(250, 400, 70, 70, "horizontal", 80)
    level.add_heavy_object(580, 280, 70, 70, "vertical", -100)
    
    # 复杂的门和开关系统
    # 门1 - 高频开关
    door1 = level.add_door(300, 550, 20, 100)
    switch1 = level.add_switch(250, 460, "high_only")
    door1.add_required_switch(switch1)
    
    # 门2 - 驻波开关
    door2 = level.add_door(600, 550, 20, 100)
    switch2 = level.add_switch(450, 330, "standing_only")
    door2.add_required_switch(switch2)
    
    # 门3 - 驻波开关
    door3 = level.add_door(950, 500, 20, 100)
    switch3 = level.add_switch(750, 270, "standing_only")
    door3.add_required_switch(switch3)
    
    # 门4 - 普通开关
    door4 = level.add_door(1050, 340, 20, 60)
    switch4 = level.add_switch(900, 220, "normal")
    door4.add_required_switch(switch4)
    
    # 目标位置
    level.goal_rect = pygame.Rect(1050, 140, 60, 60)
    
    return level


# 关卡创建函数字典
LEVEL_CREATORS = {
    1: create_level_1,
    2: create_level_2,
    3: create_level_3,
    4: create_level_4,
    5: create_level_5
}


def get_level(level_id, difficulty="normal"):
    """获取指定关卡"""
    if level_id in LEVEL_CREATORS:
        return LEVEL_CREATORS[level_id](difficulty)
    return None


def get_total_levels():
    """获取总关卡数"""
    return len(LEVEL_CREATORS)
