# 6-Track Rhythm Game - 技术文档

## 项目概述

这是一个基于 **Python + Pygame** 开发的纯 Python 6轨音乐节奏游戏。游戏支持自定义音频文件、自动生成节奏感谱面、记录游戏成绩等功能。

## 技术栈

- **编程语言**: Python 3.x
- **游戏引擎**: Pygame 2.x
- **数据格式**: JSON
- **音频支持**: MP3, WAV, OGG, FLAC, M4A

## 项目结构

```
MusicPlay/
├── main.py                    # 主程序文件（包含所有游戏逻辑）
├── requirements.txt           # Python依赖列表
├── README.md                  # 用户使用说明
├── TECHNICAL_DOCUMENTATION.md # 本技术文档
├── game_data.json             # 游戏数据存储（自动生成）
└── audio/                     # 音频文件存放目录
    ├── 1(2).mp3
    ├── 2(2).MP3
    ├── 3(2).MP3
    ├── 4(2).MP3
    └── 5(2).MP3
```

## 核心配置常量

### 屏幕与UI配置
```python
SCREEN_WIDTH = 900         # 屏幕宽度（像素）
SCREEN_HEIGHT = 600        # 屏幕高度（像素）
FPS = 60                    # 帧率
TRACK_COUNT = 6             # 轨道数量
TRACK_WIDTH = 85            # 单轨道宽度
START_X = 195               # 轨道起始X坐标
HIT_LINE_Y = 480            # 判定线Y坐标
FALL_SPEED = 0.45           # 音符下落速度（像素/毫秒）
```

### 判定窗口配置
```python
JUDGE_PERFECT = 80          # Perfect判定窗口（±80ms）
JUDGE_GREAT = 150           # Great判定窗口（±150ms）
JUDGE_GOOD = 250            # Good判定窗口（±250ms）
```

### 分数配置
```python
SCORE_PERFECT = 100         # Perfect得分
SCORE_GREAT = 70            # Great得分
SCORE_GOOD = 30             # Good得分
```

### 按键映射
```python
KEY_MAP = {
    pygame.K_s: 0,   # S键 → 轨道0
    pygame.K_d: 1,   # D键 → 轨道1
    pygame.K_f: 2,   # F键 → 轨道2
    pygame.K_j: 3,   # J键 → 轨道3
    pygame.K_k: 4,   # K键 → 轨道4
    pygame.K_l: 5    # L键 → 轨道5
}
```

## 核心类设计

### 1. GameData 类（数据管理）

**职责**: 管理游戏数据的持久化存储与加载

**主要方法**:
- `load()` - 从 game_data.json 加载游戏数据
- `save()` - 将游戏数据保存到 game_data.json
- `add_song(song)` - 添加新歌曲
- `add_record(record)` - 添加游戏记录

**数据结构**:
```json
{
  "songs": [
    {
      "id": 1,
      "name": "歌曲名称",
      "artist": "艺术家",
      "difficulty": "normal",
      "audioFile": "audio/1(2).mp3",
      "notes": [
        {"track": 0, "time": 2000},
        {"track": 2, "time": 2500}
      ]
    }
  ],
  "records": [
    {
      "songName": "歌曲名",
      "score": 12500,
      "perfect": 50,
      "great": 30,
      "good": 10,
      "miss": 5,
      "wrongKey": 3,
      "maxCombo": 60,
      "date": "2024-05-29 15:30:00"
    }
  ]
}
```

### 2. Game 类（游戏主逻辑）

**职责**: 管理游戏状态、渲染、输入处理、游戏逻辑

**游戏状态机**:
```
menu → song_select → playing → result
  ↑                        ↓
  └────────── records ←─────┘
  └────────── song_creator ←┘
```

**主要方法**:
- `draw_menu()` - 绘制主菜单
- `draw_song_select()` - 绘制歌曲选择界面
- `draw_playing(current_time)` - 绘制游戏进行画面
- `draw_result()` - 绘制结算画面
- `draw_records()` - 绘制记录画面
- `draw_song_creator()` - 绘制歌曲创建界面
- `judge_note(track, current_time)` - 音符判定逻辑
- `generate_chart(duration, difficulty)` - 自动生成谱面
- `play_audio(song)` - 播放音频
- `start_game()` - 开始游戏
- `end_game()` - 结束游戏

## 核心算法

### 1. 谱面生成算法 (`generate_chart`)

**设计目标**: 生成符合音乐节奏的谱面

**难度参数**:
| 难度 | BPM | 音符间隔 | 双押概率 | 三押概率 |
|------|-----|----------|----------|----------|
| Easy | 100 | 500, 1000ms | 8% | 5% |
| Normal | 120 | 250, 500, 750ms | 18% | 12% |
| Hard | 140 | 125, 250, 375, 500ms | 28% | 22% |

**节奏模式库**:
```python
rhythm_patterns = [
    [0, 2, 4],      # 左-中-右
    [0, 1, 2],      # 连续左
    [3, 4, 5],      # 连续右
    [0, 5, 0],      # 交叉
    [1, 4, 1],      # 交叉
    [0, 3],         # 左右对开
    [2, 3],         # 中间对开
    [1, 2, 3, 4]    # 滚动
]
```

**生成流程**:
1. 选择节奏模式
2. 按模式生成音符序列
3. 随机添加双押、三押
4. 模式间间隔 500-1000ms
5. 按时间排序返回

### 2. 音符判定算法 (`judge_note`)

**判定流程**:
1. 查找该轨道最近的未击中音符
2. 计算时间差 `diff = |note.time - current_time|`
3. 根据时间差判断类型:
   - diff ≤ 80ms → Perfect (+100分)
   - diff ≤ 150ms → Great (+70分)
   - diff ≤ 250ms → Good (+30分)
   - 无音符可击 → Wrong (-50分, 连击清零)

### 3. 音符位置计算

**下落公式**:
```
note_y = HIT_LINE_Y - (note.time - current_time) * FALL_SPEED
```

## 渲染逻辑

### 游戏进行画面 (`draw_playing`)

渲染顺序（从后到前）:
1. 背景色
2. 节拍指示器（脉冲圆圈+拍子数字）
3. 轨道背景
4. 判定线
5. 音符（根据判定状态变色）
6. 按键状态显示
7. 判定反馈文字
8. 分数、连击等UI信息

### 节拍指示器

**视觉效果**:
- 金色脉冲圆圈（半径随节拍进度变化）
- 显示当前拍子（1-2-3-4循环）
- BPM: 120

**计算公式**:
```python
beat_duration = 60000 / bpm  # 500ms per beat at 120BPM
beat_index = floor(current_time / beat_duration)
beat_progress = (current_time % beat_duration) / beat_duration
beat_radius = 15 + 5 * (1 - beat_progress)
```

## 状态管理

### 游戏状态变量
```python
# 核心计数
self.score = 0              # 总分数
self.combo = 0              # 当前连击
self.max_combo = 0          # 最大连击
self.perfect = 0            # Perfect数
self.great = 0              # Great数
self.good = 0               # Good数
self.miss = 0               # Miss数
self.wrong_key = 0          # 错误按键数

# 游戏数据
self.notes = []             # 音符列表
self.start_time = 0         # 游戏开始时间
self.judgements = []        # 判定反馈列表
self.selected_song = None   # 选中的歌曲索引

# 歌曲创建器
self.creator_difficulty = 'normal'
self.creator_length = 30
self.creator_audio_file = None
```

## 事件处理

### 输入处理流程

```
main loop:
  ├─ get events
  │   ├─ KEYDOWN
  │   │   ├─ ESC → 返回/退出
  │   │   └─ S/D/F/J/K/L → 触发判定
  │   ├─ KEYUP
  │   └─ MOUSEBUTTONDOWN → 按钮点击
  ├─ update game logic
  └─ render
```

### 判定反馈显示

每个判定创建一个临时对象:
```python
{
    'track': 轨道索引,
    'text': 'PERFECT'/'GREAT'/'GOOD'/'MISS'/'WRONG',
    'color': 对应颜色,
    'y': 初始Y坐标,
    'alpha': 初始透明度
}
```

每帧更新:
- `y` 上移 1 像素
- `alpha` 减少 4
- 透明度归零后移除

## 音频播放

### 音频文件格式

支持的音频格式:
- `.mp3` - 最常用（推荐）
- `.wav` - 无损音频
- `.ogg` - 开源格式
- `.flac` - 无损压缩
- `.m4a` - Apple格式

### 音频播放流程

1. 检测 audio 文件夹
2. 加载支持的音频文件
3. 游戏开始时播放音频
4. 游戏结束时停止音频

```python
def play_audio(self, song):
    audio_file = song.get('audioFile')
    if audio_file and os.path.exists(audio_file):
        try:
            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Failed to play audio: {e}")
```

## 数据持久化

### JSON 存储格式

```json
{
  "songs": [
    {
      "id": 1,
      "name": "Test Song",
      "artist": "Test",
      "difficulty": "normal",
      "audioFile": "audio/1(2).mp3",
      "notes": [
        {"track": 0, "time": 2000},
        {"track": 3, "time": 2600}
      ]
    }
  ],
  "records": [
    {
      "songName": "Test Song",
      "score": 8500,
      "perfect": 40,
      "great": 25,
      "good": 8,
      "miss": 3,
      "wrongKey": 2,
      "maxCombo": 55,
      "date": "2024-05-29 14:30:00"
    }
  ]
}
```

### 数据验证

加载时验证:
- 歌曲必须包含 `name` 和 `notes`
- 记录数量最多保存 50 条
- 损坏的JSON文件会重置为空数据

## 性能优化

### 渲染优化
- 只更新变化的区域
- 使用透明度表面实现淡入淡出
- 60 FPS 帧率锁定

### 内存管理
- 判定反馈对象自动回收
- 音频资源及时释放
- 游戏状态重置时清理数据

## 扩展与二次开发

### 添加新判定类型
1. 在 `judge_note` 中添加判定逻辑
2. 在 `add_judgement` 中添加显示
3. 更新结算和记录界面

### 自定义谱面生成
修改 `generate_chart` 中的:
- `difficulty_settings` - 难度参数
- `rhythm_patterns` - 节奏模式
- 音符生成逻辑

### 添加新功能
建议的扩展方向:
- 谱面编辑器
- 在线排行榜
- 更多游戏模式
- 自定义皮肤支持

## 常见问题

### Q: 按键检测不灵敏？
A: 确保输入法为英文，Pygame在中文输入法下可能检测延迟。

### Q: 如何调整难度？
A: 修改 `generate_chart` 中的 difficulty_settings。

### Q: 音频不播放？
A: 检查音频文件是否在 audio 文件夹，格式是否支持。

## 开发环境配置

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行游戏
```bash
python main.py
```

### 依赖列表
- pygame>=2.0.0

## 版权与许可

此项目仅供学习和个人使用。

---

文档版本: 1.0
最后更新: 2024-05-29
