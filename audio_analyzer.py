import os
import random
import pygame
from data_manager import DataManager

class AudioAnalyzer:
    def __init__(self):
        self.db = DataManager()

    def analyze_audio(self, file_path, song_name, artist=None, difficulty="NORMAL"):
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            return False

        try:
            pygame.mixer.init()
            sound = pygame.mixer.Sound(file_path)
            duration = int(sound.get_length() * 1000)
            
            song_id = self.db.add_song(song_name, file_path, artist, duration, difficulty)
            if not song_id:
                return False

            notes = self._generate_chart(duration, difficulty)
            self.db.add_chart(song_id, notes)
            print(f"歌曲已添加! ID: {song_id}, 生成 {len(notes)} 个音符")
            return True
        except Exception as e:
            print(f"音频分析失败: {e}")
            return False

    def _generate_chart(self, duration, difficulty):
        notes = []
        
        if difficulty == "EASY":
            interval = 800
        elif difficulty == "NORMAL":
            interval = 500
        else:
            interval = 300

        current_time = 2000
        while current_time < duration - 2000:
            track = random.randint(0, 5)
            notes.append({"track": track, "time_ms": current_time})
            
            if difficulty == "HARD" and random.random() > 0.5:
                track2 = (track + 3) % 6
                notes.append({"track": track2, "time_ms": current_time})
            
            current_time += interval + random.randint(-100, 100)
        
        return notes

    def get_song_list(self):
        return self.db.get_all_songs()

    def get_chart(self, song_id):
        return self.db.get_chart(song_id)

    def close(self):
        self.db.close()

if __name__ == "__main__":
    analyzer = AudioAnalyzer()
    print("音频分析器 - 请在游戏中使用")
    analyzer.close()
