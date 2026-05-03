import pygame
import sys

# 初始化pygame
pygame.init()

# 导入游戏模块
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, TITLE
from menu import Menu
from game import Game


def main():
    """主函数"""
    # 创建窗口
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(TITLE)
    
    # 创建时钟
    clock = pygame.time.Clock()
    
    # 游戏主循环
    running = True
    current_state = "menu"
    
    while running:
        if current_state == "menu":
            # 显示菜单
            menu = Menu(screen, clock)
            result = menu.run()
            
            if result and result[0] == "start_game":
                # 开始游戏
                level_id = result[1]
                difficulty = result[2]
                
                game = Game(screen, clock)
                game.start_game(level_id, difficulty)
                game_result = game.run()
                
                if game_result == "quit":
                    running = False
                # 否则返回菜单
            
            elif result and result[0] == "quit":
                running = False
        
        elif current_state == "quit":
            running = False
    
    # 退出游戏
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
