import pygame

# 游戏窗口设置
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
FPS = 60
TITLE = "声波共振 - 森林冰火人风格游戏"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)

# 角色颜色
HIGH_FREQ_COLOR = (0, 191, 255)  # 亮蓝色 - 高频啸叫
LOW_FREQ_COLOR = (255, 99, 71)   # 珊瑚色 - 低频底噪

# 关卡元素颜色
WALL_COLOR = (139, 69, 19)        # 棕色 - 普通墙
THIN_WALL_COLOR = (210, 180, 140) # 浅棕色 - 薄墙
SWITCH_COLOR = (50, 205, 50)      # 绿色 - 开关
HEAVY_OBJECT_COLOR = (70, 130, 180)  # 钢蓝色 - 重物
DOOR_COLOR = (255, 215, 0)        # 金色 - 门

# 波形颜色
HIGH_WAVE_COLOR = (0, 191, 255, 128)
LOW_WAVE_COLOR = (255, 99, 71, 128)
STANDING_WAVE_COLOR = (255, 255, 0, 200)

# 角色设置
PLAYER_SIZE = 40
PLAYER_SPEED = 5
GRAVITY = 0.5
JUMP_FORCE = -12

# 波形设置
WAVE_SPEED = 10
WAVE_AMPLITUDE = 20
HIGH_FREQ_WAVELENGTH = 50
LOW_FREQ_WAVELENGTH = 100

# 关卡设置
TILE_SIZE = 50
MAX_LEVELS = 5

# 难度设置
DIFFICULTIES = {
    "easy": {
        "name": "简单",
        "player_speed": 6,
        "gravity": 0.4,
        "wave_strength": 1.5
    },
    "normal": {
        "name": "普通",
        "player_speed": 5,
        "gravity": 0.5,
        "wave_strength": 1.0
    },
    "hard": {
        "name": "困难",
        "player_speed": 4,
        "gravity": 0.6,
        "wave_strength": 0.8
    }
}

# 字体设置
def get_font(size):
    """获取支持中文的字体"""
    # 尝试使用系统中文字体
    chinese_fonts = [
        "microsoftyahei",      # Windows 微软雅黑
        "simhei",              # Windows 黑体
        "simsun",              # Windows 宋体
        "meiryo",              # Windows Meiryo
        "pingfang",            # Mac PingFang
        "hiraginosansgb",      # Mac Hiragino
        "notosanscjk",         # Noto Sans CJK
        "wqy-microhei",        # Linux 文泉驿微米黑
        "wqy-zenhei",          # Linux 文泉驿正黑
    ]
    
    for font_name in chinese_fonts:
        try:
            font = pygame.font.SysFont(font_name, size)
            # 测试是否能渲染中文
            test_surface = font.render("测试", True, (255, 255, 255))
            if test_surface.get_width() > 0:
                return font
        except:
            continue
    
    # 如果找不到中文字体，使用默认字体并添加警告
    print("警告: 未找到中文字体，中文可能显示为乱码")
    return pygame.font.Font(None, size)
