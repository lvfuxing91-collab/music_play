import pygame

# 屏幕与显示设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 轨道与下落设置
TRACK_COUNT = 6
TRACK_WIDTH = 80
START_X = (SCREEN_WIDTH - (TRACK_COUNT * TRACK_WIDTH)) // 2
HIT_LINE_Y = 500
FALL_SPEED = 0.5

# 判定窗口（毫秒）
JUDGE_PERFECT = 80
JUDGE_GREAT = 150
JUDGE_GOOD = 250

# 分数设置
SCORE_PERFECT = 100
SCORE_GREAT = 70
SCORE_GOOD = 30

# 颜色定义
COLOR_BG = (30, 30, 30)
COLOR_TRACK = (50, 50, 50)
COLOR_LINE = (255, 255, 255)
COLOR_NOTE = (0, 200, 255)
COLOR_PERFECT = (255, 215, 0)
COLOR_GREAT = (0, 255, 0)
COLOR_GOOD = (255, 165, 0)
COLOR_MISS = (255, 0, 0)

# 6轨按键映射 (S, D, F, J, K, L)
# 使用多种方式定义，确保兼容性
KEY_MAP = {
    pygame.K_s: 0, 115: 0,  # s键
    pygame.K_d: 1, 100: 1,  # d键
    pygame.K_f: 2, 102: 2,  # f键
    pygame.K_j: 3, 106: 3,  # j键
    pygame.K_k: 4, 107: 4,  # k键
    pygame.K_l: 5, 108: 5   # l键
}

# 按键名称
KEY_NAMES = ["S", "D", "F", "J", "K", "L"]

# 数据文件路径
DATA_FILE = "game_data.json"
