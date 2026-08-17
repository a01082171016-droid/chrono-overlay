#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Schedule Overlay Utility (Плавающее расписание поверх всех окон)
"""

import sys
import os
import re
import json
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, filedialog

# Primary path to user's schedule
USER_MD_PATH = "/home/useruser/schedule.md"
WORK_MD_PATH = "/home/work/schedule.md"
DEFAULT_MD_PATH = USER_MD_PATH if os.path.exists(USER_MD_PATH) else WORK_MD_PATH
DEFAULT_JSON_PATH = "/home/work/schedule.json"

THEME = {
    "bg": "#181926",
    "surface": "#24273a",
    "surface_hover": "#313244",
    "header_bg": "#1e2030",
    "border": "#45475a",
    "text": "#cad3f5",
    "text_dim": "#a6adc8",
    "text_done": "#6c7086",
    "accent": "#89b4fa",
    "accent_hover": "#b4befe",
    "success": "#a6e3a1",
    "danger": "#f38ba8",
    "warning": "#f9e2af",
    "badge_bg": "#313244",
    "badge_text": "#89dceb",
    "progress_bg": "#313244",
    "progress_fg": "#a6e3a1"
}


class ScheduleManager:
    def __init__(self, filepath=DEFAULT_MD_PATH):
        self.filepath = filepath
        self.raw_table_format = False
        self.table_header = []
        self.data = self.load_data()

    def load_data(self):
        if os.path.exists(self.filepath):
            if self.filepath.endswith(".json"):
                try:
                    with open(self.filepath, "r", encoding="utf-8") as f:
                        return json.load(f)
                except Exception as e:
                    print(f"Error loading json: {e}")
            else:
                return self.load_from_markdown(self.filepath)
        return {"title": "Расписание", "tasks": []}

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

                # Markdown table row: | **00:00 - 01:00** | 60 мин | **Bug Bounty** | описание | [ ] |
                if sline.startswith("|") and sline.endswith("|"):
                    parts = [p.strip() for p in sline.split("|")[1:-1]]
                    if not parts or ":---" in sline or "Время" in parts[0]:
                        continue
                    
                    self.raw_table_format = True
                    # Look for checkbox in any column (usually last or second to last)
                    done = False
                    status_idx = -1
                    for idx, part in enumerate(parts):
                        if "[x]" in part.lower() or "[ ]" in part:
                            done = "[x]" in part.lower()
                            status_idx = idx
                            break

                    time_val = parts[0].replace("*", "").strip()
                    duration = parts[1] if len(parts) > 1 else ""
                    task_name = parts[2].replace("*", "").strip() if len(parts) > 2 else ""
                    desc = parts[3].strip() if len(parts) > 3 and status_idx != 3 else ""

                    full_text = f"{task_name}: {desc}" if (task_name and desc) else (task_name or desc or parts[0])
                    tasks.append({
                        "id": task_id,
                        "time": time_val,
                        "duration": duration,
                        "task_name": task_name,
                        "desc": desc,
                        "text": full_text,
                        "completed": done,
                        "raw_parts": parts,
                        "status_idx": status_idx
                    })
                    task_id += 1
                    continue

                # Standard markdown checklist: - [ ] 09:00 - Text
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

            return {
                "title": title,
                "tasks": tasks
            }
        except Exception as e:
            print(f"Error reading MD: {e}")
            return {"title": title, "tasks": []}

    def save_data(self):
        if not self.filepath:
            return

        if self.filepath.endswith(".json"):
            try:
                with open(self.filepath, "w", encoding="utf-8") as f:
                    json.dump(self.data, f, ensure_ascii=False, indent=2)
            except Exception as e:
                print(f"Error saving JSON: {e}")
            return

        # Markdown save
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(f"# {self.data.get('title', 'Расписание')}\n\n")
                if self.raw_table_format:
                    f.write("| Время | Длительность | Задача | Что конкретно сделать | Статус |\n")
                    f.write("| :--- | :--- | :--- | :--- | :--- |\n")
                    for t in self.data.get("tasks", []):
                        st = "[x]" if t.get("completed") else "[ ]"
                        tm = f"**{t.get('time', '')}**"
                        dur = t.get("duration", "")
                        tname = f"**{t.get('task_name', '')}**" if t.get('task_name') else ""
                        desc = t.get("desc", t.get("text", ""))
                        f.write(f"| {tm} | {dur} | {tname} | {desc} | {st} |\n")
                else:
                    for t in self.data.get("tasks", []):
                        st = "x" if t.get("completed") else " "
                        tm = f"**{t['time']}** - " if t.get("time") else ""
                        f.write(f"- [{st}] {tm}{t.get('text', '')}\n")
        except Exception as e:
            print(f"Error saving MD: {e}")

    def toggle_task(self, task_id):
        for t in self.data.get("tasks", []):
            if t["id"] == task_id:
                t["completed"] = not t.get("completed", False)
                break
        self.save_data()

    def delete_task(self, task_id):
        self.data["tasks"] = [t for t in self.data.get("tasks", []) if t["id"] != task_id]
        self.save_data()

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
        self.save_data()

    def clear_completed(self):
        self.data["tasks"] = [t for t in self.data.get("tasks", []) if not t.get("completed")]
        self.save_data()

    def reset_all(self):
        for t in self.data.get("tasks", []):
            t["completed"] = False
        self.save_data()


class ScheduleOverlayApp:
    def __init__(self, root, manager):
        self.root = root
        self.manager = manager
        self.filter_mode = "all"
        self.is_compact = False
        self.is_topmost = True

        self.setup_window()
        self.create_widgets()
        self.refresh_task_list()

    def setup_window(self):
        self.root.title("Расписание | Overlay")
        self.root.configure(bg=THEME["bg"])
        self.root.overrideredirect(True)  # Frameless floating window
        self.root.wm_attributes("-topmost", True)

        self.win_width = 420
        self.win_height = 580
        self.margin_x = 24
        self.margin_y = 36

        screen_w = self.root.winfo_screenwidth()
        pos_x = max(0, screen_w - self.win_width - self.margin_x)
        pos_y = self.margin_y

        self.root.geometry(f"{self.win_width}x{self.win_height}+{pos_x}+{pos_y}")

        self._drag_start_x = 0
        self._drag_start_y = 0

    def start_drag(self, event):
        self._drag_start_x = event.x
        self._drag_start_y = event.y

    def do_drag(self, event):
        x = self.root.winfo_x() + (event.x - self._drag_start_x)
        y = self.root.winfo_y() + (event.y - self._drag_start_y)
        self.root.geometry(f"+{x}+{y}")

    def create_widgets(self):
        self.outer_frame = tk.Frame(self.root, bg=THEME["border"], padx=1, pady=1)
        self.outer_frame.pack(fill=tk.BOTH, expand=True)

        self.main_container = tk.Frame(self.outer_frame, bg=THEME["bg"])
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # 1. Custom Titlebar
        self.titlebar = tk.Frame(self.main_container, bg=THEME["header_bg"], height=40, padx=12, pady=6)
        self.titlebar.pack(fill=tk.X, side=tk.TOP)
        self.titlebar.bind("<ButtonPress-1>", self.start_drag)
        self.titlebar.bind("<B1-Motion>", self.do_drag)

        lbl_drag = tk.Label(self.titlebar, text="📅", font=("DejaVu Sans", 12), bg=THEME["header_bg"], fg=THEME["accent"])
        lbl_drag.pack(side=tk.LEFT, padx=(0, 6))
        lbl_drag.bind("<ButtonPress-1>", self.start_drag)
        lbl_drag.bind("<B1-Motion>", self.do_drag)

        self.lbl_title = tk.Label(
            self.titlebar, 
            text=self.manager.data.get("title", "План на день"), 
            font=("DejaVu Sans", 10, "bold"), 
            bg=THEME["header_bg"], 
            fg=THEME["text"]
        )
        self.lbl_title.pack(side=tk.LEFT)
        self.lbl_title.bind("<ButtonPress-1>", self.start_drag)
        self.lbl_title.bind("<B1-Motion>", self.do_drag)

        # Window Controls
        btn_close = tk.Label(self.titlebar, text=" ✕ ", font=("DejaVu Sans", 11, "bold"), bg=THEME["header_bg"], fg=THEME["danger"], cursor="hand2")
        btn_close.pack(side=tk.RIGHT, padx=(4, 0))
        btn_close.bind("<Button-1>", lambda e: self.root.destroy())

        self.btn_pin = tk.Label(self.titlebar, text=" 📌 ", font=("DejaVu Sans", 10), bg=THEME["header_bg"], fg=THEME["accent"], cursor="hand2")
        self.btn_pin.pack(side=tk.RIGHT, padx=2)
        self.btn_pin.bind("<Button-1>", lambda e: self.toggle_pin())

        self.btn_min = tk.Label(self.titlebar, text=" ⎯ ", font=("DejaVu Sans", 10, "bold"), bg=THEME["header_bg"], fg=THEME["text_dim"], cursor="hand2")
        self.btn_min.pack(side=tk.RIGHT, padx=2)
        self.btn_min.bind("<Button-1>", lambda e: self.toggle_compact())

        # 2. Progress Indicator Bar
        self.progress_frame = tk.Frame(self.main_container, bg=THEME["surface"], padx=14, pady=8)
        self.progress_frame.pack(fill=tk.X)

        self.lbl_progress = tk.Label(
            self.progress_frame,
            text="0 из 0 выполнено (0%)",
            font=("DejaVu Sans", 8, "bold"),
            bg=THEME["surface"],
            fg=THEME["text_dim"]
        )
        self.lbl_progress.pack(anchor="w")

        self.progress_canvas = tk.Canvas(self.progress_frame, height=6, bg=THEME["progress_bg"], highlightthickness=0)
        self.progress_canvas.pack(fill=tk.X, pady=(4, 2))

        # 3. Filter Navigation Tabs
        self.nav_frame = tk.Frame(self.main_container, bg=THEME["bg"], padx=10, pady=4)
        self.nav_frame.pack(fill=tk.X)

        self.tab_all = self.create_nav_button("Все", "all")
        self.tab_active = self.create_nav_button("Активные", "active")
        self.tab_done = self.create_nav_button("Сделано", "done")

        # 4. Scrollable Task Area
        self.tasks_container = tk.Frame(self.main_container, bg=THEME["bg"])
        self.tasks_container.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

        self.canvas = tk.Canvas(self.tasks_container, bg=THEME["bg"], highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.tasks_container, orient="vertical", command=self.canvas.yview)
        self.task_list_frame = tk.Frame(self.canvas, bg=THEME["bg"])

        self.task_list_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.task_list_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width)
        )

        self.root.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.root.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

        # 5. Quick Add Task Input
        self.input_frame = tk.Frame(self.main_container, bg=THEME["surface"], padx=8, pady=8)
        self.input_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.entry_time = tk.Entry(
            self.input_frame,
            width=11,
            font=("DejaVu Sans", 9),
            bg=THEME["bg"],
            fg=THEME["accent"],
            insertbackground=THEME["text"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=THEME["border"],
            highlightcolor=THEME["accent"]
        )
        self.entry_time.pack(side=tk.LEFT, padx=(0, 6), ipady=3)
        self.entry_time.insert(0, datetime.now().strftime("%H:%M"))

        self.entry_text = tk.Entry(
            self.input_frame,
            font=("DejaVu Sans", 9),
            bg=THEME["bg"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground=THEME["border"],
            highlightcolor=THEME["accent"]
        )
        self.entry_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6), ipady=3)
        self.entry_text.bind("<Return>", lambda e: self.on_add_task())

        btn_add = tk.Label(
            self.input_frame,
            text=" ＋ ",
            font=("DejaVu Sans", 11, "bold"),
            bg=THEME["accent"],
            fg="#11111b",
            cursor="hand2",
            padx=6,
            pady=2
        )
        btn_add.pack(side=tk.RIGHT)
        btn_add.bind("<Button-1>", lambda e: self.on_add_task())

        # 6. Bottom Actions Bar
        self.bottom_bar = tk.Frame(self.main_container, bg=THEME["header_bg"], padx=10, pady=6)
        self.bottom_bar.pack(fill=tk.X, side=tk.BOTTOM)

        lbl_clear = tk.Label(
            self.bottom_bar,
            text="🧹 Очистить сделанное",
            font=("DejaVu Sans", 8),
            bg=THEME["header_bg"],
            fg=THEME["text_dim"],
            cursor="hand2"
        )
        lbl_clear.pack(side=tk.LEFT, padx=4)
        lbl_clear.bind("<Button-1>", lambda e: self.on_clear_completed())

        lbl_reset = tk.Label(
            self.bottom_bar,
            text="🔄 Сбросить отметки",
            font=("DejaVu Sans", 8),
            bg=THEME["header_bg"],
            fg=THEME["text_dim"],
            cursor="hand2"
        )
        lbl_reset.pack(side=tk.LEFT, padx=8)
        lbl_reset.bind("<Button-1>", lambda e: self.on_reset_all())

    def create_nav_button(self, label, mode):
        is_active = (self.filter_mode == mode)
        bg_col = THEME["surface"] if is_active else THEME["bg"]
        fg_col = THEME["accent"] if is_active else THEME["text_dim"]

        btn = tk.Label(
            self.nav_frame,
            text=f" {label} ",
            font=("DejaVu Sans", 8, "bold" if is_active else "normal"),
            bg=bg_col,
            fg=fg_col,
            cursor="hand2",
            padx=8,
            pady=3
        )
        btn.pack(side=tk.LEFT, padx=2)
        btn.bind("<Button-1>", lambda e, m=mode: self.set_filter(m))
        return btn

    def set_filter(self, mode):
        self.filter_mode = mode
        for tab, m in [(self.tab_all, "all"), (self.tab_active, "active"), (self.tab_done, "done")]:
            active = (m == mode)
            tab.configure(
                bg=THEME["surface"] if active else THEME["bg"],
                fg=THEME["accent"] if active else THEME["text_dim"],
                font=("DejaVu Sans", 8, "bold" if active else "normal")
            )
        self.refresh_task_list()

    def toggle_pin(self):
        self.is_topmost = not self.is_topmost
        self.root.wm_attributes("-topmost", self.is_topmost)
        self.btn_pin.configure(fg=THEME["accent"] if self.is_topmost else THEME["text_dim"])

    def toggle_compact(self):
        self.is_compact = not self.is_compact
        if self.is_compact:
            self.progress_frame.pack_forget()
            self.nav_frame.pack_forget()
            self.tasks_container.pack_forget()
            self.input_frame.pack_forget()
            self.bottom_bar.pack_forget()
            self.root.geometry(f"{self.win_width}x40")
            self.btn_min.configure(text=" ◻ ")
        else:
            self.root.geometry(f"{self.win_width}x{self.win_height}")
            self.progress_frame.pack(fill=tk.X, after=self.titlebar)
            self.nav_frame.pack(fill=tk.X, after=self.progress_frame)
            self.tasks_container.pack(fill=tk.BOTH, expand=True, after=self.nav_frame)
            self.bottom_bar.pack(fill=tk.X, side=tk.BOTTOM)
            self.input_frame.pack(fill=tk.X, side=tk.BOTTOM)
            self.btn_min.configure(text=" ⎯ ")
            self.refresh_task_list()

    def on_add_task(self):
        text = self.entry_text.get().strip()
        time_str = self.entry_time.get().strip()
        if text:
            self.manager.add_task(text, time_str)
            self.entry_text.delete(0, tk.END)
            self.refresh_task_list()

    def on_clear_completed(self):
        self.manager.clear_completed()
        self.refresh_task_list()

    def on_reset_all(self):
        self.manager.reset_all()
        self.refresh_task_list()

    def refresh_task_list(self):
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        tasks = self.manager.data.get("tasks", [])
        total_tasks = len(tasks)
        done_tasks = sum(1 for t in tasks if t.get("completed", False))

        pct = int((done_tasks / total_tasks * 100)) if total_tasks > 0 else 0
        self.lbl_progress.configure(text=f"{done_tasks} из {total_tasks} выполнено ({pct}%)")

        self.progress_canvas.delete("all")
        width = self.progress_canvas.winfo_width()
        if width <= 1:
            width = self.win_width - 28
        fill_w = int(width * (pct / 100))
        self.progress_canvas.create_rectangle(0, 0, width, 6, fill=THEME["progress_bg"], width=0)
        if fill_w > 0:
            self.progress_canvas.create_rectangle(0, 0, fill_w, 6, fill=THEME["progress_fg"], width=0)

        filtered = []
        for t in tasks:
            if self.filter_mode == "active" and t.get("completed"):
                continue
            if self.filter_mode == "done" and not t.get("completed"):
                continue
            filtered.append(t)

        if not filtered:
            lbl_empty = tk.Label(
                self.task_list_frame,
                text="Все задачи выполнены! 🎉",
                font=("DejaVu Sans", 9),
                bg=THEME["bg"],
                fg=THEME["text_dim"],
                pady=24
            )
            lbl_empty.pack(fill=tk.X)
            return

        for task in filtered:
            task_id = task.get("id")
            completed = task.get("completed", False)
            time_val = task.get("time", "")
            task_name = task.get("task_name", "")
            desc_val = task.get("desc", task.get("text", ""))

            item_card = tk.Frame(
                self.task_list_frame,
                bg=THEME["surface"],
                padx=10,
                pady=8,
                highlightthickness=1,
                highlightbackground=THEME["border"]
            )
            item_card.pack(fill=tk.X, pady=4, padx=2)

            check_char = "✔" if completed else ""
            lbl_check = tk.Label(
                item_card,
                text=check_char,
                font=("DejaVu Sans", 9, "bold"),
                bg=THEME["success"] if completed else THEME["bg"],
                fg="#11111b" if completed else THEME["text_dim"],
                width=2,
                height=1,
                relief=tk.FLAT,
                highlightthickness=1,
                highlightbackground=THEME["success"] if completed else THEME["border"],
                cursor="hand2"
            )
            lbl_check.pack(side=tk.LEFT, padx=(0, 8))
            lbl_check.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            # Middle content container
            content_box = tk.Frame(item_card, bg=THEME["surface"])
            content_box.pack(side=tk.LEFT, fill=tk.X, expand=True)
            content_box.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            # Header row inside card (Time + Task Name)
            header_row = tk.Frame(content_box, bg=THEME["surface"])
            header_row.pack(fill=tk.X, anchor="w")
            header_row.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            if time_val:
                lbl_time = tk.Label(
                    header_row,
                    text=f" {time_val} ",
                    font=("DejaVu Sans", 8, "bold"),
                    bg=THEME["badge_bg"],
                    fg=THEME["badge_text"] if not completed else THEME["text_done"],
                    padx=4,
                    pady=1
                )
                lbl_time.pack(side=tk.LEFT, padx=(0, 6))
                lbl_time.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            if task_name:
                lbl_name = tk.Label(
                    header_row,
                    text=task_name,
                    font=("DejaVu Sans", 9, "bold"),
                    bg=THEME["surface"],
                    fg=THEME["text"] if not completed else THEME["text_done"]
                )
                lbl_name.pack(side=tk.LEFT)
                lbl_name.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            # Description row
            if desc_val and desc_val != task_name:
                display_text = self.format_strikethrough(desc_val) if completed else desc_val
                text_color = THEME["text_done"] if completed else THEME["text_dim"]
                lbl_desc = tk.Label(
                    content_box,
                    text=display_text,
                    font=("DejaVu Sans", 8),
                    bg=THEME["surface"],
                    fg=text_color,
                    anchor="w",
                    justify=tk.LEFT,
                    wraplength=260
                )
                lbl_desc.pack(fill=tk.X, anchor="w", pady=(2, 0))
                lbl_desc.bind("<Button-1>", lambda e, tid=task_id: self.on_toggle(tid))

            # Delete Icon Button
            btn_del = tk.Label(
                item_card,
                text="✕",
                font=("DejaVu Sans", 9, "bold"),
                bg=THEME["surface"],
                fg=THEME["text_dim"],
                cursor="hand2"
            )
            btn_del.pack(side=tk.RIGHT, padx=(6, 0))
            btn_del.bind("<Button-1>", lambda e, tid=task_id: self.on_delete(tid))

    def format_strikethrough(self, text):
        return "".join(c + "\u0336" for c in text)

    def on_toggle(self, task_id):
        self.manager.toggle_task(task_id)
        self.refresh_task_list()

    def on_delete(self, task_id):
        self.manager.delete_task(task_id)
        self.refresh_task_list()


def main():
    manager = ScheduleManager(DEFAULT_MD_PATH)
    root = tk.Tk()
    app = ScheduleOverlayApp(root, manager)
    root.mainloop()


if __name__ == "__main__":
    main()
