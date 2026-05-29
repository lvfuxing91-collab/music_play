import pygame
import sys
import json
import os
import random
from datetime import datetime

# 配置
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
FPS = 60
TRACK_COUNT = 6
TRACK_WIDTH = 85
START_X = (SCREEN_WIDTH - (TRACK_COUNT * TRACK_WIDTH)) // 2
HIT_LINE_Y = 480
FALL_SPEED = 0.45

# 判定窗口
JUDGE_PERFECT = 80
JUDGE_GREAT = 150
JUDGE_GOOD = 250

# 分数
SCORE_PERFECT = 100
SCORE_GREAT = 70
SCORE_GOOD = 30

# 颜色
COLOR_BG = (26, 26, 46)
COLOR_TRACK_BG = (22, 33, 62)
COLOR_LINE = (255, 255, 255)
COLOR_NOTE = (0, 212, 255)
COLOR_PERFECT = (255, 215, 0)
COLOR_GREAT = (0, 255, 0)
COLOR_GOOD = (255, 165, 0)
COLOR_MISS = (255, 0, 0)
COLOR_WRONG = (255, 100, 100)  # 新增：错误按键颜色
COLOR_KEY = (45, 45, 68)
COLOR_KEY_PRESSED = (0, 212, 255)

# 按键映射
KEY_MAP = {
    pygame.K_s: 0,
    pygame.K_d: 1,
    pygame.K_f: 2,
    pygame.K_j: 3,
    pygame.K_k: 4,
    pygame.K_l: 5
}
KEY_LABELS = ['S', 'D', 'F', 'J', 'K', 'L']

# 数据文件
DATA_FILE = 'game_data.json'

class GameData:
    def __init__(self):
        self.songs = []
        self.records = []
        self.load()
    
    def load(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.songs = data.get('songs', [])
                    self.records = data.get('records', [])
                    # 验证歌曲数据
                    valid_songs = []
                    for song in self.songs:
                        if isinstance(song, dict) and 'name' in song and 'notes' in song:
                            valid_songs.append(song)
                    self.songs = valid_songs
            except Exception as e:
                print(f"Error loading data: {e}")
                self.songs = []
                self.records = []
    
    def save(self):
        data = {
            'songs': self.songs,
            'records': self.records
        }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def add_song(self, song):
        song['id'] = len(self.songs) + 1
        self.songs.append(song)
        self.save()
    
    def add_record(self, record):
        self.records.insert(0, record)
        if len(self.records) > 50:
            self.records = self.records[:50]
        self.save()

class Game:
    def __init__(self):
        pygame.init()
        pygame.font.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('6-Track Rhythm Game')
        self.clock = pygame.time.Clock()
        
        # Try to load a Chinese-supporting font, fall back to default
        try:
            self.font_large = pygame.font.SysFont('microsoftyahei', 48)
            self.font_medium = pygame.font.SysFont('microsoftyahei', 36)
            self.font_small = pygame.font.SysFont('microsoftyahei', 28)
            self.font_key = pygame.font.SysFont('arial', 32)
        except:
            self.font_large = pygame.font.Font(None, 48)
            self.font_medium = pygame.font.Font(None, 36)
            self.font_small = pygame.font.Font(None, 28)
            self.font_key = pygame.font.Font(None, 32)
        
        self.data = GameData()
        self.state = 'menu'  # menu, song_select, playing, result, records, song_creator
        self.selected_song = None
        self.key_pressed = [False] * 6
        
        # 游戏状态
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.perfect = 0
        self.great = 0
        self.good = 0
        self.miss = 0
        self.wrong_key = 0  # 新增：错误按键计数
        self.notes = []
        self.start_time = 0
        self.judgements = []
        
        # 歌曲创建器状态
        self.creator_difficulty = 'normal'
        self.creator_length = 30
        self.creator_name = 'My Song'
        self.creator_name_input = ''  # 用于输入歌曲名
        self.creator_audio_file = None
        self.available_audio_files = self.get_available_audio_files()
        self.creator_audio_index = -1
        
        # 节拍播放状态
        self.current_bpm = 120
        self.beat_interval = 60000 / self.current_bpm
        self.last_beat_time = 0
    
    def add_test_song(self):
        test_notes = [
            {'track': 0, 'time': 2000},
            {'track': 1, 'time': 2600},
            {'track': 2, 'time': 3200},
            {'track': 3, 'time': 3800},
            {'track': 4, 'time': 4400},
            {'track': 5, 'time': 5000},
            {'track': 0, 'time': 5600},
            {'track': 2, 'time': 5600},
            {'track': 3, 'time': 6200},
            {'track': 5, 'time': 6200},
        ]
        song = {
            'name': 'Test Song',
            'artist': 'Test',
            'difficulty': 'normal',
            'notes': test_notes
        }
        self.data.add_song(song)
        print('Test song added!')
    
    def generate_chart(self, duration_seconds, difficulty='normal'):
        """自动生成有节奏感的谱面
        """
        # 定义节奏感的音符间隔（基于常见的节拍：4/4拍）
        # 比如 120BPM，一个四分音符是 500ms
        difficulty_settings = {
            'easy': {
                'bpm': 100,
                'intervals': [500, 1000],  # 八分、四分音符
                'double_chance': 0.08,
                'chord_chance': 0.05,
            },
            'normal': {
                'bpm': 120,
                'intervals': [250, 500, 750],  # 十六分、八分、三连音
                'double_chance': 0.18,
                'chord_chance': 0.12,
            },
            'hard': {
                'bpm': 140,
                'intervals': [125, 250, 375, 500],  # 更短的间隔
                'double_chance': 0.28,
                'chord_chance': 0.22,
            }
        }
        
        settings = difficulty_settings.get(difficulty, difficulty_settings['normal'])
        notes = []
        current_time = 2000  # 2秒开始
        end_time = duration_seconds * 1000
        
        # 用于产生有节奏的模式
        rhythm_patterns = [
            [0, 2, 4],  # 左-中-右
            [0, 1, 2],  # 连续左
            [3, 4, 5],  # 连续右
            [0, 5, 0],  # 交叉
            [1, 4, 1],  # 交叉
            [0, 3],     # 左右对开
            [2, 3],     # 中间对开
            [1, 2, 3, 4],  # 滚动
        ]
        
        pattern_index = 0
        
        while current_time < end_time - 1000:
            # 选择一个节奏模式
            pattern = rhythm_patterns[pattern_index % len(rhythm_patterns)]
            pattern_index += 1
            
            # 按照模式生成音符
            for i, track in enumerate(pattern):
                note_time = current_time + i * random.choice(settings['intervals'])
                if note_time >= end_time - 1000:
                    break
                notes.append({'track': track, 'time': note_time})
                
                # 随机添加双押
                if random.random() < settings['double_chance']:
                    other_track = random.randint(0, 5)
                    while other_track == track:
                        other_track = random.randint(0, 5)
                    notes.append({'track': other_track, 'time': note_time})
                
                # 随机添加三押
                if random.random() < settings['chord_chance']:
                    other_track = random.randint(0, 5)
                    while other_track == track:
                        other_track = random.randint(0, 5)
                    third_track = random.randint(0, 5)
                    while third_track == track or third_track == other_track:
                        third_track = random.randint(0, 5)
                    notes.append({'track': other_track, 'time': note_time})
                    notes.append({'track': third_track, 'time': note_time})
            
            # 模式之间的间隔
            current_time += random.choice([500, 750, 1000])
        
        # 按时间排序
        notes.sort(key=lambda x: x['time'])
        return notes
    
    def get_available_audio_files(self):
        """获取audio文件夹中的可用音频文件"""
        audio_folder = os.path.join(os.path.dirname(__file__), 'audio')
        audio_files = []
        
        if os.path.exists(audio_folder):
            for filename in os.listdir(audio_folder):
                if filename.endswith(('.mp3', '.wav', '.ogg', '.flac', '.m4a')):
                    audio_files.append({
                        'name': filename,
                        'path': os.path.join(audio_folder, filename)
                    })
        
        return audio_files
    
    def delete_song(self, index):
        """删除指定索引的歌曲"""
        if 0 <= index < len(self.data.songs):
            del self.data.songs[index]
            self.data.save()
            return True
        return False
    
    def draw_menu(self):
        self.screen.fill(COLOR_BG)
        
        # 标题
        title = self.font_large.render('6-Track Rhythm Game', True, COLOR_PERFECT)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 80))
        
        # 菜单按钮
        buttons = [
            ('Play', 160, 'song_select'),
            ('Create Song', 230, 'song_creator'),
            ('Add Test Song', 300, 'add_test'),
            ('Records', 370, 'records'),
            ('Clear All Songs', 440, 'clear_data'),
            ('Quit', 510, 'quit')
        ]
        
        mouse_pos = pygame.mouse.get_pos()
        
        for text, y, action in buttons:
            btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 140, y, 280, 60)
            hover = btn_rect.collidepoint(mouse_pos)
            
            color = (102, 126, 234) if hover else (60, 60, 80)
            pygame.draw.rect(self.screen, color, btn_rect, border_radius=10)
            
            text_surf = self.font_medium.render(text, True, (255, 255, 255))
            self.screen.blit(text_surf, (SCREEN_WIDTH//2 - text_surf.get_width()//2, y + 10))
    
    def draw_song_select(self):
        self.screen.fill(COLOR_BG)
        
        title = self.font_large.render('Select Song', True, (255, 255, 255))
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 40))
        
        if not self.data.songs:
            msg = self.font_medium.render('No songs. Add a test song first!', True, (150, 150, 150))
            self.screen.blit(msg, (SCREEN_WIDTH//2 - msg.get_width()//2, 300))
        else:
            y = 100
            for i, song in enumerate(self.data.songs):
                # 歌曲按钮
                btn_rect = pygame.Rect(100, y, SCREEN_WIDTH - 300, 70)
                mouse_pos = pygame.mouse.get_pos()
                hover = btn_rect.collidepoint(mouse_pos)
                selected = self.selected_song == i
                
                color = (0, 100, 150) if selected else (22, 33, 62)
                if hover and not selected:
                    color = (30, 50, 90)
                
                pygame.draw.rect(self.screen, color, btn_rect, border_radius=10)
                if selected:
                    pygame.draw.rect(self.screen, COLOR_NOTE, btn_rect, 3, border_radius=10)
                
                try:
                    song_name = song.get('name', 'Unknown')
                    note_count = len(song.get('notes', []))
                except:
                    song_name = 'Unknown'
                    note_count = 0
                
                name = self.font_medium.render(song_name, True, (255, 255, 255))
                info = self.font_small.render(f'{note_count} notes', True, (150, 150, 150))
                self.screen.blit(name, (120, y + 10))
                self.screen.blit(info, (120, y + 40))
                
                # 删除按钮
                del_rect = pygame.Rect(SCREEN_WIDTH - 190, y + 10, 90, 50)
                del_hover = del_rect.collidepoint(mouse_pos)
                del_color = (200, 50, 50) if del_hover else (150, 40, 40)
                pygame.draw.rect(self.screen, del_color, del_rect, border_radius=8)
                del_text = self.font_small.render('Delete', True, (255, 255, 255))
                self.screen.blit(del_text, (SCREEN_WIDTH - 165, y + 22))
                
                y += 90
        
        # 返回和开始按钮
        back_rect = pygame.Rect(100, SCREEN_HEIGHT - 90, 180, 50)
        pygame.draw.rect(self.screen, (60, 60, 80), back_rect, border_radius=8)
        back_text = self.font_medium.render('Back', True, (255, 255, 255))
        self.screen.blit(back_text, (160, SCREEN_HEIGHT - 80))
        
        if self.selected_song is not None:
            start_rect = pygame.Rect(SCREEN_WIDTH - 280, SCREEN_HEIGHT - 90, 180, 50)
            pygame.draw.rect(self.screen, (102, 126, 234), start_rect, border_radius=8)
            start_text = self.font_medium.render('Start', True, (255, 255, 255))
            self.screen.blit(start_text, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 80))
    
    def draw_playing(self, current_time):
        self.screen.fill(COLOR_BG)
        
        # 节拍指示器 - 增强节奏感
        bpm = 120  # 标准BPM
        beat_duration = 60000 / bpm  # 一个拍子的毫秒数
        beat_index = int(current_time / beat_duration)
        beat_progress = (current_time % beat_duration) / beat_duration
        
        # 节拍脉冲效果
        beat_radius = 15 + 5 * (1 - beat_progress)  # 脉冲大小
        beat_alpha = int(255 * (1 - beat_progress))
        
        beat_surface = pygame.Surface((100, 100), pygame.SRCALPHA)
        pygame.draw.circle(beat_surface, (255, 215, 0, beat_alpha), (50, 50), int(beat_radius))
        pygame.draw.circle(beat_surface, (255, 255, 255, beat_alpha//2), (50, 50), 10)
        self.screen.blit(beat_surface, (20, 20))
        
        # 显示当前拍子
        beat_text = self.font_small.render(f"{(beat_index % 4) + 1}", True, (255, 215, 0))
        self.screen.blit(beat_text, (60 - beat_text.get_width()//2, 60 - beat_text.get_height()//2))
        
        # 轨道
        for i in range(TRACK_COUNT):
            x = START_X + i * TRACK_WIDTH
            pygame.draw.rect(self.screen, COLOR_TRACK_BG, (x, 0, TRACK_WIDTH, SCREEN_HEIGHT))
            if i > 0:
                pygame.draw.line(self.screen, (50, 50, 70), (x, 0), (x, SCREEN_HEIGHT), 2)
        
        # 判定线
        pygame.draw.line(self.screen, (100, 100, 100), (START_X, HIT_LINE_Y), 
                        (START_X + TRACK_COUNT * TRACK_WIDTH, HIT_LINE_Y), 8)
        pygame.draw.line(self.screen, COLOR_LINE, (START_X, HIT_LINE_Y), 
                        (START_X + TRACK_COUNT * TRACK_WIDTH, HIT_LINE_Y), 4)
        
        # 按键显示
        for i in range(TRACK_COUNT):
            x = START_X + i * TRACK_WIDTH + 5
            key_color = COLOR_KEY_PRESSED if self.key_pressed[i] else COLOR_KEY
            key_rect = pygame.Rect(x, HIT_LINE_Y + 30, TRACK_WIDTH - 10, 70)
            pygame.draw.rect(self.screen, key_color, key_rect, border_radius=8)
            if self.key_pressed[i]:
                pygame.draw.rect(self.screen, (255, 255, 255), key_rect, 2, border_radius=8)
            
            label = self.font_key.render(KEY_LABELS[i], True, (255, 255, 255))
            self.screen.blit(label, (x + TRACK_WIDTH//2 - label.get_width()//2, HIT_LINE_Y + 50))
        
        # 音符
        for note in self.notes:
            if note['hit']:
                continue
            time_diff = note['time'] - current_time
            y = HIT_LINE_Y - time_diff * FALL_SPEED
            
            if -50 < y < SCREEN_HEIGHT + 50:
                x = START_X + note['track'] * TRACK_WIDTH + 10
                note_rect = pygame.Rect(x, y - 15, TRACK_WIDTH - 20, 30)
                note_color = (255, 255, 100) if abs(time_diff) < JUDGE_GOOD else COLOR_NOTE
                pygame.draw.rect(self.screen, note_color, note_rect, border_radius=5)
                pygame.draw.rect(self.screen, (255, 255, 255), note_rect, 2, border_radius=5)
            
            if time_diff < -JUDGE_GOOD:
                note['hit'] = True
                self.miss += 1
                self.combo = 0
                self.add_judgement(note['track'], 'miss')
        
        # 判定文字
        for j in self.judgements[:]:
            j['y'] -= 2
            j['alpha'] -= 3
            if j['alpha'] <= 0:
                self.judgements.remove(j)
                continue
            
            text = self.font_medium.render(j['text'].upper(), True, j['color'])
            text.set_alpha(j['alpha'])
            x = START_X + j['track'] * TRACK_WIDTH + TRACK_WIDTH//2 - text.get_width()//2
            self.screen.blit(text, (x, j['y']))
        
        # 分数和连击
        score_text = self.font_medium.render(f'Score: {self.score}', True, (255, 255, 255))
        combo_text = self.font_medium.render(f'Combo: {self.combo}', True, COLOR_PERFECT)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(combo_text, (20, 60))
        
        # 退出提示
        esc_text = self.font_small.render('ESC to quit', True, (150, 150, 150))
        self.screen.blit(esc_text, (SCREEN_WIDTH - 110, 20))
    
    def add_judgement(self, track, type_str):
        colors = {
            'perfect': COLOR_PERFECT,
            'great': COLOR_GREAT,
            'good': COLOR_GOOD,
            'miss': COLOR_MISS,
            'wrong': COLOR_WRONG  # 新增错误类型
        }
        self.judgements.append({
            'track': track,
            'text': type_str.upper(),
            'color': colors[type_str],
            'y': HIT_LINE_Y - 40,
            'alpha': 255
        })
    
    def judge_note(self, track, current_time):
        closest_note = None
        closest_diff = float('inf')
        
        # 查找最近的未击中音符
        for note in self.notes:
            if note['hit'] or note['track'] != track:
                continue
            diff = abs(note['time'] - current_time)
            if diff < closest_diff:
                closest_diff = diff
                closest_note = note
        
        # 检查是否有可击中的音符
        if closest_note and closest_diff <= JUDGE_GOOD:
            # 正常击中
            closest_note['hit'] = True
            if closest_diff <= JUDGE_PERFECT:
                self.score += SCORE_PERFECT
                self.perfect += 1
                self.add_judgement(track, 'perfect')
            elif closest_diff <= JUDGE_GREAT:
                self.score += SCORE_GREAT
                self.great += 1
                self.add_judgement(track, 'great')
            else:
                self.score += SCORE_GOOD
                self.good += 1
                self.add_judgement(track, 'good')
            self.combo += 1
            self.max_combo = max(self.max_combo, self.combo)
        else:
            # 错误按键 - 该轨道没有可击中的音符
            self.wrong_key += 1
            self.combo = 0  # 打断连击
            # 扣一点分数（比如 50分）
            self.score = max(0, self.score - 50)
            self.add_judgement(track, 'wrong')
    
    def draw_result(self):
        self.screen.fill(COLOR_BG)
        
        title = self.font_large.render('Game Over!', True, COLOR_PERFECT)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 60))
        
        stats = [
            (f'Total Score: {self.score}', (255, 255, 255)),
            (f'Max Combo: {self.max_combo}', COLOR_PERFECT),
            (f'Perfect: {self.perfect}', COLOR_PERFECT),
            (f'Great: {self.great}', COLOR_GREAT),
            (f'Good: {self.good}', COLOR_GOOD),
            (f'Miss: {self.miss}', COLOR_MISS),
            (f'Wrong Keys: {self.wrong_key}', COLOR_WRONG),  # 新增
        ]
        
        y = 150
        for text, color in stats:
            surf = self.font_medium.render(text, True, color)
            self.screen.blit(surf, (SCREEN_WIDTH//2 - surf.get_width()//2, y))
            y += 50
        
        back_rect = pygame.Rect(SCREEN_WIDTH//2 - 140, SCREEN_HEIGHT - 100, 280, 60)
        pygame.draw.rect(self.screen, (102, 126, 234), back_rect, border_radius=10)
        back_text = self.font_medium.render('Back to Menu', True, (255, 255, 255))
        self.screen.blit(back_text, (SCREEN_WIDTH//2 - back_text.get_width()//2, SCREEN_HEIGHT - 85))
    
    def draw_records(self):
        self.screen.fill(COLOR_BG)
        
        title = self.font_large.render('Game Records', True, (255, 255, 255))
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 40))
        
        if not self.data.records:
            msg = self.font_medium.render('No records yet!', True, (150, 150, 150))
            self.screen.blit(msg, (SCREEN_WIDTH//2 - msg.get_width()//2, 300))
        else:
            y = 100
            for i, record in enumerate(self.data.records[:8]):
                rect = pygame.Rect(100, y, SCREEN_WIDTH - 200, 70)
                pygame.draw.rect(self.screen, COLOR_TRACK_BG, rect, border_radius=10)
                
                try:
                    song_name = record.get('songName', 'Unknown')
                    score = record.get('score', 0)
                    perfect = record.get('perfect', 0)
                    great = record.get('great', 0)
                    good = record.get('good', 0)
                    miss = record.get('miss', 0)
                    wrong = record.get('wrongKey', 0)  # 新增
                    max_combo = record.get('maxCombo', 0)
                except:
                    song_name = 'Unknown'
                    score = 0
                    perfect = great = good = miss = wrong = max_combo = 0
                
                name = self.font_medium.render(song_name, True, (255, 255, 255))
                score_text = self.font_medium.render(f'{score} pts', True, COLOR_PERFECT)
                info = self.font_small.render(f'P:{perfect} G:{great} Go:{good} M:{miss} W:{wrong} Combo:{max_combo}', True, (150, 150, 150))
                
                self.screen.blit(name, (120, y + 8))
                self.screen.blit(score_text, (SCREEN_WIDTH - 170, y + 8))
                self.screen.blit(info, (120, y + 38))
                y += 80
        
        back_rect = pygame.Rect(SCREEN_WIDTH//2 - 140, SCREEN_HEIGHT - 90, 280, 60)
        pygame.draw.rect(self.screen, (60, 60, 80), back_rect, border_radius=10)
        back_text = self.font_medium.render('Back', True, (255, 255, 255))
        self.screen.blit(back_text, (SCREEN_WIDTH//2 - back_text.get_width()//2, SCREEN_HEIGHT - 75))
    
    def start_game(self):
        if self.selected_song is None or self.selected_song >= len(self.data.songs):
            return
            
        song = self.data.songs[self.selected_song]
        self.state = 'playing'
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.perfect = 0
        self.great = 0
        self.good = 0
        self.miss = 0
        self.wrong_key = 0  # 重置错误按键计数
        
        notes_data = song.get('notes', [])
        self.notes = []
        for n in notes_data:
            try:
                self.notes.append({'track': n['track'], 'time': n['time'], 'hit': False})
            except:
                pass
                
        self.judgements = []
        self.key_pressed = [False] * 6
        self.start_time = pygame.time.get_ticks()
        
        # 播放音频
        self.play_audio(song)
        # 重置节拍时间
        self.last_beat_time = 0
    
    def play_audio(self, song):
        """播放音频文件"""
        audio_file = song.get('audio_file')
        if audio_file and os.path.exists(audio_file):
            try:
                pygame.mixer.music.load(audio_file)
                pygame.mixer.music.play()
            except Exception as e:
                print(f"Failed to play audio: {e}")
        else:
            # 尝试查找audio文件夹中的同名文件
            audio_folder = os.path.join(os.path.dirname(__file__), 'audio')
            if os.path.exists(audio_folder):
                song_name = song.get('name', '').lower()
                for filename in os.listdir(audio_folder):
                    if song_name in filename.lower() and filename.endswith(('.mp3', '.wav', '.ogg', '.flac')):
                        audio_path = os.path.join(audio_folder, filename)
                        try:
                            pygame.mixer.music.load(audio_path)
                            pygame.mixer.music.play()
                            print(f"Playing: {filename}")
                            break
                        except Exception as e:
                            print(f"Failed to play audio: {e}")
                            break
    
    def end_game(self):
        # 停止音乐
        try:
            pygame.mixer.music.stop()
        except:
            pass
            
        if self.selected_song is not None:
            record = {
                'songName': self.data.songs[self.selected_song]['name'],
                'score': self.score,
                'perfect': self.perfect,
                'great': self.great,
                'good': self.good,
                'miss': self.miss,
                'wrongKey': self.wrong_key,  # 新增
                'maxCombo': self.max_combo,
                'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            self.data.add_record(record)
        self.state = 'result'
    
    def handle_menu_click(self, pos):
        buttons = [
            (160, 220, 'song_select'),
            (230, 290, 'song_creator'),
            (300, 360, 'add_test'),
            (370, 430, 'records'),
            (440, 500, 'clear_data'),
            (510, 570, 'quit')
        ]
        for y1, y2, action in buttons:
            if SCREEN_WIDTH//2 - 140 <= pos[0] <= SCREEN_WIDTH//2 + 140 and y1 <= pos[1] <= y2:
                if action == 'add_test':
                    self.add_test_song()
                elif action == 'quit':
                    pygame.quit()
                    sys.exit()
                elif action == 'clear_data':
                    # 清除所有歌曲和记录
                    self.data.songs = []
                    self.data.records = []
                    self.data.save()
                    self.selected_song = None
                else:
                    self.state = action
                    # 如果是歌曲创建界面，刷新音频文件列表
                    if action == 'song_creator':
                        self.available_audio_files = self.get_available_audio_files()
                        self.creator_audio_index = -1
                        self.creator_name = 'My Song'
                return
    
    def handle_song_select_click(self, pos):
        # 返回按钮
        if 100 <= pos[0] <= 280 and SCREEN_HEIGHT - 90 <= pos[1] <= SCREEN_HEIGHT - 40:
            self.state = 'menu'
            self.selected_song = None
            return
        
        # 开始按钮
        if self.selected_song is not None:
            if SCREEN_WIDTH - 280 <= pos[0] <= SCREEN_WIDTH - 100 and SCREEN_HEIGHT - 90 <= pos[1] <= SCREEN_HEIGHT - 40:
                self.start_game()
                return
        
        # 歌曲选择或删除
        y = 100
        for i, _ in enumerate(self.data.songs):
            # 歌曲选择
            if 100 <= pos[0] <= SCREEN_WIDTH - 300 and y <= pos[1] <= y + 70:
                self.selected_song = i
                return
            
            # 删除按钮
            if SCREEN_WIDTH - 190 <= pos[0] <= SCREEN_WIDTH - 100 and y + 10 <= pos[1] <= y + 60:
                self.delete_song(i)
                if self.selected_song == i:
                    self.selected_song = None
                elif self.selected_song is not None and self.selected_song > i:
                    self.selected_song -= 1
                return
            
            y += 90
    
    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.state == 'playing':
                            self.end_game()
                        else:
                            self.state = 'menu'
                            self.selected_song = None
                    elif self.state == 'playing' and event.key in KEY_MAP:
                        track = KEY_MAP[event.key]
                        self.key_pressed[track] = True
                        current_time = pygame.time.get_ticks() - self.start_time
                        self.judge_note(track, current_time)
                
                if event.type == pygame.KEYUP:
                    if event.key in KEY_MAP:
                        self.key_pressed[KEY_MAP[event.key]] = False
                
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.state == 'menu':
                        self.handle_menu_click(event.pos)
                    elif self.state == 'song_select':
                        self.handle_song_select_click(event.pos)
                    elif self.state == 'result':
                        if SCREEN_WIDTH//2 - 140 <= event.pos[0] <= SCREEN_WIDTH//2 + 140 and SCREEN_HEIGHT - 100 <= event.pos[1] <= SCREEN_HEIGHT - 40:
                            self.state = 'menu'
                            self.selected_song = None
                    elif self.state == 'records':
                        if SCREEN_WIDTH//2 - 140 <= event.pos[0] <= SCREEN_WIDTH//2 + 140 and SCREEN_HEIGHT - 90 <= event.pos[1] <= SCREEN_HEIGHT - 30:
                            self.state = 'menu'
                    elif self.state == 'song_creator':
                        self.handle_song_creator_click(event.pos)
            
            if self.state == 'menu':
                self.draw_menu()
            elif self.state == 'song_select':
                self.draw_song_select()
            elif self.state == 'playing':
                current_time = pygame.time.get_ticks() - self.start_time
                self.draw_playing(current_time)
                all_hit = all(n['hit'] for n in self.notes)
                if all_hit and len(self.notes) > 0:
                    pygame.time.wait(500)
                    self.end_game()
            elif self.state == 'result':
                self.draw_result()
            elif self.state == 'records':
                self.draw_records()
            elif self.state == 'song_creator':
                self.draw_song_creator()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()
    
    def draw_song_creator(self):
        self.screen.fill(COLOR_BG)
        
        # 标题
        title = self.font_large.render('Create New Song', True, (255, 255, 255))
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 30))
        
        # 说明
        help_label = self.font_small.render('Select audio and difficulty, then Generate Song!', True, (150, 200, 150))
        self.screen.blit(help_label, (SCREEN_WIDTH//2 - help_label.get_width()//2, 80))
        
        # 音频文件选择（首先显示）
        audio_label = self.font_medium.render('Select Your Music:', True, (200, 200, 200))
        self.screen.blit(audio_label, (150, 120))
        
        if self.available_audio_files:
            # 上一首按钮
            prev_rect = pygame.Rect(150, 150, 60, 50)
            pygame.draw.rect(self.screen, (70, 70, 90), prev_rect, border_radius=8)
            prev_text = self.font_small.render('<', True, (255, 255, 255))
            self.screen.blit(prev_text, (175, 160))
            
            # 音频文件名显示
            audio_box = pygame.Rect(220, 150, 220, 50)
            pygame.draw.rect(self.screen, (40, 40, 60), audio_box, border_radius=8)
            if self.creator_audio_index >= 0 and self.creator_audio_index < len(self.available_audio_files):
                audio_name = self.available_audio_files[self.creator_audio_index]['name']
                # 截断过长文件名
                if len(audio_name) > 25:
                    audio_name = audio_name[:22] + '...'
                audio_text = self.font_small.render(audio_name, True, (200, 255, 200))
                # 同时更新歌曲名
                self.creator_name = audio_name.split('.')[0]
            else:
                audio_text = self.font_small.render('Select ->', True, (150, 150, 150))
            self.screen.blit(audio_text, (230, 162))
            
            # 下一首按钮
            next_rect = pygame.Rect(450, 150, 60, 50)
            pygame.draw.rect(self.screen, (70, 70, 90), next_rect, border_radius=8)
            next_text = self.font_small.render('>', True, (255, 255, 255))
            self.screen.blit(next_text, (475, 160))
        else:
            no_audio = self.font_small.render('Put your music files in the "audio" folder!', True, (255, 150, 150))
            self.screen.blit(no_audio, (SCREEN_WIDTH//2 - no_audio.get_width()//2, 165))
        
        # 难度选择
        diff_label = self.font_medium.render('Difficulty:', True, (200, 200, 200))
        self.screen.blit(diff_label, (150, 230))
        
        diff_options = ['Easy', 'Normal', 'Hard']
        for i, diff in enumerate(diff_options):
            x = 150 + i * 130
            btn_rect = pygame.Rect(x, 260, 120, 40)
            selected = self.creator_difficulty == diff.lower()
            color = (102, 126, 234) if selected else (50, 50, 70)
            pygame.draw.rect(self.screen, color, btn_rect, border_radius=8)
            if selected:
                pygame.draw.rect(self.screen, (150, 150, 180), btn_rect, 2, border_radius=8)
            text = self.font_small.render(diff, True, (255, 255, 255))
            self.screen.blit(text, (x + 60 - text.get_width()//2, 268))
        
        # 时长选择
        length_label = self.font_medium.render('Song Length (seconds):', True, (200, 200, 200))
        self.screen.blit(length_label, (150, 330))
        
        # 减号按钮
        minus_rect = pygame.Rect(150, 360, 50, 50)
        pygame.draw.rect(self.screen, (70, 70, 90), minus_rect, border_radius=8)
        minus_text = self.font_medium.render('-', True, (255, 255, 255))
        self.screen.blit(minus_text, (170, 368))
        
        # 时长显示
        length_box = pygame.Rect(210, 360, 100, 50)
        pygame.draw.rect(self.screen, (40, 40, 60), length_box, border_radius=8)
        length_text = self.font_medium.render(str(self.creator_length), True, (255, 255, 255))
        self.screen.blit(length_text, (260 - length_text.get_width()//2, 368))
        
        # 加号按钮
        plus_rect = pygame.Rect(320, 360, 50, 50)
        pygame.draw.rect(self.screen, (70, 70, 90), plus_rect, border_radius=8)
        plus_text = self.font_medium.render('+', True, (255, 255, 255))
        self.screen.blit(plus_text, (340, 368))
        
        # 歌曲名（自动从音频名获取）
        name_label = self.font_medium.render('Song Name:', True, (200, 200, 200))
        self.screen.blit(name_label, (150, 430))
        name_box = pygame.Rect(150, 460, 360, 40)
        pygame.draw.rect(self.screen, (40, 40, 60), name_box, border_radius=8)
        name_text = self.font_small.render(self.creator_name, True, (255, 255, 255))
        self.screen.blit(name_text, (160, 468))
        
        # 生成按钮
        create_rect = pygame.Rect(SCREEN_WIDTH//2 - 120, 530, 240, 60)
        pygame.draw.rect(self.screen, (102, 126, 234), create_rect, border_radius=10)
        create_text = self.font_medium.render('Generate Song', True, (255, 255, 255))
        self.screen.blit(create_text, (SCREEN_WIDTH//2 - create_text.get_width()//2, 540))
        
        # 返回按钮
        back_rect = pygame.Rect(SCREEN_WIDTH//2 - 120, 610, 240, 50)
        pygame.draw.rect(self.screen, (60, 60, 80), back_rect, border_radius=8)
        back_text = self.font_medium.render('Back', True, (255, 255, 255))
        self.screen.blit(back_text, (SCREEN_WIDTH//2 - back_text.get_width()//2, 618))
    
    def handle_song_creator_click(self, pos):
        # 音频文件选择
        if self.available_audio_files:
            # 上一首按钮
            if 150 <= pos[0] <= 210 and 150 <= pos[1] <= 200:
                if self.creator_audio_index > 0:
                    self.creator_audio_index -= 1
                else:
                    self.creator_audio_index = len(self.available_audio_files) - 1
            
            # 下一首按钮
            elif 450 <= pos[0] <= 510 and 150 <= pos[1] <= 200:
                if self.creator_audio_index < len(self.available_audio_files) - 1:
                    self.creator_audio_index += 1
                else:
                    self.creator_audio_index = 0
        
        # 难度选择
        diff_options = ['easy', 'normal', 'hard']
        for i, diff in enumerate(diff_options):
            x = 150 + i * 130
            if x <= pos[0] <= x + 120 and 260 <= pos[1] <= 300:
                self.creator_difficulty = diff
        
        # 减号按钮
        if 150 <= pos[0] <= 200 and 360 <= pos[1] <= 410:
            if self.creator_length > 10:
                self.creator_length -= 5
        
        # 加号按钮
        elif 320 <= pos[0] <= 370 and 360 <= pos[1] <= 410:
            if self.creator_length < 120:
                self.creator_length += 5
        
        # 生成按钮
        if SCREEN_WIDTH//2 - 120 <= pos[0] <= SCREEN_WIDTH//2 + 120 and 530 <= pos[1] <= 590:
            notes = self.generate_chart(self.creator_length, self.creator_difficulty)
            song = {
                'name': self.creator_name,
                'artist': 'User',
                'difficulty': self.creator_difficulty,
                'notes': notes
            }
            # 添加音频文件路径
            if self.creator_audio_index >= 0 and self.creator_audio_index < len(self.available_audio_files):
                song['audio_file'] = self.available_audio_files[self.creator_audio_index]['path']
            
            self.data.add_song(song)
            self.state = 'menu'
        
        # 返回按钮
        elif SCREEN_WIDTH//2 - 120 <= pos[0] <= SCREEN_WIDTH//2 + 120 and 610 <= pos[1] <= 660:
            self.state = 'menu'

if __name__ == '__main__':
    game = Game()
    game.run()
