import pygame
import sys
from config import *

def main():
    pygame.init()
    pygame.font.init()
    
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("按键测试")
    clock = pygame.time.Clock()
    
    font_large = pygame.font.Font(None, 48)
    font_medium = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 24)
    
    # 按键状态
    key_pressed = [False] * 6
    key_labels = KEY_NAMES
    hit_count = [0] * 6  # 记录每个键被按下的次数
    last_events = []  # 记录最近的事件
    
    print("=" * 60)
    print("按键测试程序启动")
    print("请确保：")
    print("  1. 已切换到英文输入法")
    print("  2. 游戏窗口处于激活状态（点击一下窗口）")
    print("按 S/D/F/J/K/L 键进行测试")
    print("按 ESC 退出")
    print("=" * 60)
    
    running = True
    while running:
        screen.fill((30, 30, 30))
        
        # 绘制标题
        title = font_large.render("按键测试", True, (255, 255, 255))
        screen.blit(title, (800//2 - title.get_width()//2, 20))
        
        # 绘制警告
        warning = font_small.render("请先切换到英文输入法！", True, (255, 200, 0))
        screen.blit(warning, (800//2 - warning.get_width()//2, 70))
        
        # 绘制按键方块
        track_width = 100
        start_x = (800 - (6 * track_width)) // 2
        
        for i in range(6):
            x = start_x + i * track_width
            y = 120
            
            # 绘制按键背景
            if key_pressed[i]:
                bg_color = (0, 200, 100)  # 按下时绿色
            else:
                bg_color = (60, 60, 60)  # 默认深灰
            
            pygame.draw.rect(screen, bg_color, (x, y, track_width - 10, 100), border_radius=10)
            pygame.draw.rect(screen, (200, 200, 200), (x, y, track_width - 10, 100), 3, border_radius=10)
            
            # 绘制按键标签
            key_text = font_medium.render(key_labels[i], True, (255, 255, 255))
            screen.blit(key_text, (x + (track_width - 10)//2 - key_text.get_width()//2, y + 35))
            
            # 绘制按下次数
            count_text = font_small.render(f"按下: {hit_count[i]}", True, (200, 200, 200))
            screen.blit(count_text, (x + (track_width - 10)//2 - count_text.get_width()//2, y + 110))
        
        # 绘制状态信息
        status_y = 260
        
        # 显示当前按键状态
        status_text = font_small.render("按键状态:", True, (255, 255, 255))
        screen.blit(status_text, (50, status_y))
        
        for i in range(6):
            color = (0, 255, 0) if key_pressed[i] else (100, 100, 100)
            state_text = font_small.render(f"{key_labels[i]}: {'按下' if key_pressed[i] else '松开'}", True, color)
            screen.blit(state_text, (50, status_y + 25 + i * 20))
        
        # 显示事件记录
        event_title = font_small.render("最近事件:", True, (255, 255, 255))
        screen.blit(event_title, (400, status_y))
        
        for i, event_msg in enumerate(last_events[-10:]):
            event_text = font_small.render(event_msg, True, (180, 180, 180))
            screen.blit(event_text, (400, status_y + 25 + i * 18))
        
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                key_name = pygame.key.name(event.key)
                event_msg = f"DOWN: {key_name} (code={event.key})"
                last_events.append(event_msg)
                print(f"[KEYDOWN] {event_msg}")
                
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in KEY_MAP:
                    track_index = KEY_MAP[event.key]
                    key_pressed[track_index] = True
                    hit_count[track_index] += 1
                    success_msg = f"  ✓ 检测到 {key_labels[track_index]} 键！"
                    last_events.append(success_msg)
                    print(success_msg)
                else:
                    fail_msg = f"  ✗ 未在KEY_MAP中找到此键"
                    last_events.append(fail_msg)
                    print(fail_msg)
            
            if event.type == pygame.KEYUP:
                key_name = pygame.key.name(event.key)
                event_msg = f"UP:   {key_name} (code={event.key})"
                last_events.append(event_msg)
                print(f"[KEYUP]   {event_msg}")
                
                if event.key in KEY_MAP:
                    track_index = KEY_MAP[event.key]
                    key_pressed[track_index] = False
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
