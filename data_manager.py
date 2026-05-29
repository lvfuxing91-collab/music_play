import json
import os
from config import DATA_FILE
from datetime import datetime

class DataManager:
    def __init__(self):
        self.data = self._load_data()

    def _load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                pass
        return {
            "songs": [],
            "records": []
        }

    def _save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add_song(self, song_name, file_path, artist=None, duration=None, difficulty="NORMAL"):
        song_id = len(self.data["songs"]) + 1
        song = {
            "id": song_id,
            "song_name": song_name,
            "artist": artist or "Unknown",
            "file_path": file_path,
            "duration": duration or 0,
            "difficulty": difficulty,
            "notes": []
        }
        self.data["songs"].append(song)
        self._save_data()
        return song_id

    def add_chart(self, song_id, notes):
        for song in self.data["songs"]:
            if song["id"] == song_id:
                song["notes"] = notes
                self._save_data()
                return True
        return False

    def get_all_songs(self):
        return [
            (song["id"], song["song_name"], song["artist"], 
             song["file_path"], song["duration"], song["difficulty"])
            for song in self.data["songs"]
        ]

    def get_song_by_id(self, song_id):
        for song in self.data["songs"]:
            if song["id"] == song_id:
                return (song["id"], song["song_name"], song["artist"],
                        song["file_path"], song["duration"], song["difficulty"])
        return None

    def get_chart(self, song_id):
        for song in self.data["songs"]:
            if song["id"] == song_id:
                return [{"track": n["track"], "time": n["time_ms"], "hit": False} 
                        for n in song["notes"]]
        return []

    def save_record(self, song_id, song_name, score, perfect, great, good, miss, max_combo):
        record = {
            "song_id": song_id,
            "song_name": song_name,
            "score": score,
            "perfect_count": perfect,
            "great_count": great,
            "good_count": good,
            "miss_count": miss,
            "max_combo": max_combo,
            "play_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.data["records"].append(record)
        self._save_data()
        print(f"成绩已保存: {song_name} - {score}分")
        return True

    def get_records(self, limit=10):
        return sorted(self.data["records"], 
                     key=lambda x: x["play_time"], 
                     reverse=True)[:limit]

    def close(self):
        pass
