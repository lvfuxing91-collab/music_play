import pygame
import sys

def main():
    pygame.init()
    pygame.font.init()
    
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("简单按键测试")
    clock = pygame.time.Clock()
    
    font = pygame.font.Font(None, 36)
    
    print("=" * 60)
    print("简单按键测试")
    print("请切换到英文输入法！")
    print("按任意键都会显示信息，按ESC退出")
    print("=" * 60)
    
    last_key = "无"
    last_key_code = 0
    
    running = True
    while running:
        screen.fill((30, 30, 30))
        
        # 绘制提示
        tips = [
            "请先切换到英文输入法！",
            "",
            "按任意键进行测试",
            "",
            f"最后按键: {last_key}",
            f"KeyCode: {last_key_code}"
        ]
        
        y = 50
        for tip in tips:
            text = font.render(tip, True, (255, 255, 255))
            screen.blit(text, (50, y))
            y += 40
        
        # 绘制测试用的按键提示
        test_keys = [
            ("S (小写)", pygame.K_s),
            ("D (小写)", pygame.K_d),
            ("F (小写)", pygame.K_f),
            ("J (小写)", pygame.K_j),
            ("K (小写)", pygame.K_k),
            ("L (小写)", pygame.K_l),
            ("S (大写)", pygame.K_s),  # 其实pygame不区分大小写
        ]
        
        y = 350
        text = font.render("测试按键:", True, (200, 200, 100))
        screen.blit(text, (50, y))
        y += 40
        
        for name, key_code in test_keys[:6]:
            text = font.render(f"{name} - KeyCode: {key_code}", True, (200, 200, 200))
            screen.blit(text, (50, y))
            y += 30
        
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                last_key_code = event.key
                last_key = pygame.key.name(event.key)
                
                print(f"\n[KEYDOWN]")
                print(f"  按键名称: {last_key}")
                print(f"  KeyCode: {event.key}")
                print(f"  Unicode: {event.unicode if event.unicode else '无'}")
                print(f"  是否是S键: {event.key == pygame.K_s}")
                print(f"  是否是s键: {event.key == 115}")  # s的ASCII码
                
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
