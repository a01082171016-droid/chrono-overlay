import os
import re
import json
from datetime import datetime

class ScheduleManager:
    def __init__(self, filepath="schedule.md"):
        self.filepath = filepath
        self.raw_table_format = False
        self.data = self.load_data()

    def load_data(self):
        if os.path.exists(self.filepath):
            if self.filepath.endswith(".json"):
                try:
                    with open(self.filepath, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception:
                    pass
            else:
                return self.load_from_markdown(self.filepath)
        return {
            "title": "Daily Sprint Schedule",
            "tasks": [
                {"id": 1, "time": "09:00", "task_name": "Sprint Planning", "desc": "Review issues & priorities", "text": "Sprint Planning: Review issues & priorities", "completed": False},
                {"id": 2, "time": "10:00", "task_name": "Deep Work", "desc": "Core engineering & development", "text": "Deep Work: Core engineering & development", "completed": False},
                {"id": 3, "time": "13:00", "task_name": "Lunch & Rest", "desc": "Recharge", "text": "Lunch & Rest", "completed": False}
            ]
        }

    def load_from_markdown(self, path):
        tasks = []
        task_id = 1
        title = "Расписание на день"
        self.raw_table_format = False

        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            for line in lines:
                sline = line.strip()
                if sline.startswith("# "):
                    title = sline.lstrip("# ").strip()
                    continue

                if sline.startswith("|") and sline.endswith("|"):
                    parts = [p.strip() for p in sline.split("|")[1:-1]]
                    if not parts or ":---" in sline or "Время" in parts[0]:
                        continue
                    
                    self.raw_table_format = True
                    done = any("[x]" in p.lower() for p in parts)
                    time_val = parts[0].replace("*", "").strip()
                    duration = parts[1] if len(parts) > 1 else ""
                    task_name = parts[2].replace("*", "").strip() if len(parts) > 2 else ""
                    desc = parts[3].strip() if len(parts) > 3 else ""

                    full_text = f"{task_name}: {desc}" if (task_name and desc) else (task_name or desc or parts[0])
                    tasks.append({
                        "id": task_id,
                        "time": time_val,
                        "duration": duration,
                        "task_name": task_name,
                        "desc": desc,
                        "text": full_text,
                        "completed": done
                    })
                    task_id += 1
                    continue

                match = re.match(r'^[-\*]\s*\[([ xX])\]\s*(?:\*{1,2}(.*?)\*{1,2}\s*[-–:]\s*)?(.*)$', sline)
                if match:
                    done = match.group(1).lower() == 'x'
                    time_str = (match.group(2) or "").strip()
                    text_str = match.group(3).strip()
                    tasks.append({
                        "id": task_id,
                        "time": time_str,
                        "text": text_str,
                        "completed": done
                    })
                    task_id += 1

            return {"title": title, "tasks": tasks}
        except Exception:
            return {"title": title, "tasks": []}

    def toggle_task(self, task_id):
        for t in self.data.get("tasks", []):
            if t["id"] == task_id:
                t["completed"] = not t.get("completed", False)
                break

    def add_task(self, text, time_str=""):
        if not text.strip():
            return
        max_id = max([t.get("id", 0) for t in self.data.get("tasks", [])], default=0)
        self.data["tasks"].append({
            "id": max_id + 1,
            "time": time_str.strip(),
            "task_name": "",
            "desc": text.strip(),
            "text": text.strip(),
            "completed": False
        })

    def clear_completed(self):
        self.data["tasks"] = [t for t in self.data.get("tasks", []) if not t.get("completed")]
