#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web Server for Schedule Widget
Serves a responsive modern floating UI on http://localhost:8765
"""

import http.server
import socketserver
import json
import os
import urllib.parse
from datetime import datetime

PORT = 8765
APP_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(APP_DIR, "schedule.json")

HTML_PAGE = """<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Расписание | Always-on-top Widget</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #181926;
            --surface: #24273a;
            --surface-hover: #2e324a;
            --border: #363a4f;
            --text: #cad3f5;
            --text-dim: #8087a2;
            --text-done: #6e738d;
            --accent: #8aadf4;
            --accent-hover: #7dc4e4;
            --success: #a6da95;
            --danger: #ed8796;
            --header-bg: #1e2030;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            user-select: none;
        }

        body {
            background-color: transparent;
            min-height: 100vh;
            display: flex;
            justify-content: flex-end;
            align-items: flex-start;
            padding: 24px;
        }

        .widget-card {
            width: 380px;
            max-width: 100%;
            background: rgba(24, 25, 38, 0.95);
            backdrop-filter: blur(16px);
            border: 1px solid var(--border);
            border-radius: 16px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.45);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            transition: all 0.25s ease;
        }

        .widget-header {
            background: var(--header-bg);
            padding: 14px 18px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--border);
        }

        .header-title {
            display: flex;
            align-items: center;
            gap: 8px;
            color: var(--text);
            font-weight: 600;
            font-size: 14px;
        }

        .header-actions {
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .icon-btn {
            background: transparent;
            border: none;
            color: var(--text-dim);
            cursor: pointer;
            width: 28px;
            height: 28px;
            border-radius: 6px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 13px;
            transition: all 0.15s ease;
        }

        .icon-btn:hover {
            background: var(--surface-hover);
            color: var(--text);
        }

        .icon-btn.danger:hover {
            background: var(--danger);
            color: #11111b;
        }

        .progress-section {
            padding: 12px 18px;
            background: var(--surface);
            border-bottom: 1px solid var(--border);
        }

        .progress-meta {
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: var(--text-dim);
            margin-bottom: 6px;
            font-weight: 500;
        }

        .progress-bar-bg {
            height: 6px;
            background: var(--border);
            border-radius: 3px;
            overflow: hidden;
        }

        .progress-bar-fill {
            height: 100%;
            background: var(--success);
            border-radius: 3px;
            transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .filter-tabs {
            display: flex;
            padding: 8px 14px 0 14px;
            gap: 4px;
        }

        .filter-tab {
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            color: var(--text-dim);
            cursor: pointer;
            transition: all 0.15s ease;
        }

        .filter-tab.active {
            background: var(--surface);
            color: var(--accent);
        }

        .task-list {
            padding: 10px 14px;
            display: flex;
            flex-direction: column;
            gap: 8px;
            max-height: 340px;
            overflow-y: auto;
        }

        .task-list::-webkit-scrollbar {
            width: 4px;
        }

        .task-list::-webkit-scrollbar-thumb {
            background: var(--border);
            border-radius: 2px;
        }

        .task-item {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 10px 12px;
            display: flex;
            align-items: center;
            gap: 10px;
            cursor: pointer;
            transition: all 0.15s ease;
        }

        .task-item:hover {
            background: var(--surface-hover);
            border-color: #494d64;
        }

        .task-item.completed {
            opacity: 0.65;
        }

        .custom-checkbox {
            width: 20px;
            height: 20px;
            border-radius: 6px;
            border: 2px solid var(--text-dim);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            color: transparent;
            transition: all 0.15s ease;
            flex-shrink: 0;
        }

        .task-item.completed .custom-checkbox {
            background: var(--success);
            border-color: var(--success);
            color: #181926;
            font-weight: bold;
        }

        .time-tag {
            background: rgba(138, 173, 244, 0.15);
            color: var(--accent);
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
            flex-shrink: 0;
        }

        .task-item.completed .time-tag {
            background: rgba(110, 115, 141, 0.2);
            color: var(--text-done);
        }

        .task-text {
            color: var(--text);
            font-size: 13px;
            flex-grow: 1;
            line-height: 1.4;
            transition: all 0.15s ease;
            word-break: break-word;
        }

        .task-item.completed .task-text {
            text-decoration: line-through;
            color: var(--text-done);
        }

        .btn-delete-task {
            background: transparent;
            border: none;
            color: var(--text-dim);
            opacity: 0.4;
            cursor: pointer;
            font-size: 14px;
            padding: 2px 6px;
            border-radius: 4px;
            transition: all 0.15s ease;
        }

        .task-item:hover .btn-delete-task {
            opacity: 1;
        }

        .btn-delete-task:hover {
            color: var(--danger);
            background: rgba(237, 135, 150, 0.15);
        }

        .add-box {
            padding: 10px 14px;
            background: var(--surface);
            border-top: 1px solid var(--border);
            display: flex;
            gap: 8px;
        }

        .add-time {
            width: 65px;
            background: var(--bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 8px;
            color: var(--accent);
            font-size: 12px;
            font-weight: 600;
            text-align: center;
            outline: none;
        }

        .add-input {
            flex-grow: 1;
            background: var(--bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 8px 12px;
            color: var(--text);
            font-size: 13px;
            outline: none;
            transition: border-color 0.15s ease;
        }

        .add-input:focus, .add-time:focus {
            border-color: var(--accent);
        }

        .btn-add {
            background: var(--accent);
            border: none;
            border-radius: 8px;
            color: #11111b;
            font-weight: bold;
            font-size: 16px;
            width: 36px;
            cursor: pointer;
            transition: background 0.15s ease;
        }

        .btn-add:hover {
            background: var(--accent-hover);
        }

        .footer-bar {
            padding: 8px 14px;
            background: var(--header-bg);
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: var(--text-dim);
            border-top: 1px solid var(--border);
        }

        .footer-action {
            cursor: pointer;
            transition: color 0.15s ease;
        }

        .footer-action:hover {
            color: var(--text);
        }

        .compact-view {
            display: none;
        }
    </style>
</head>
<body>
    <div class="widget-card" id="widget">
        <div class="widget-header">
            <div class="header-title">
                <span>📅</span>
                <span id="title-text">Расписание на день</span>
            </div>
            <div class="header-actions">
                <button class="icon-btn" onclick="toggleCompact()" title="Свернуть">⎯</button>
                <button class="icon-btn danger" onclick="closeWidget()" title="Закрыть">✕</button>
            </div>
        </div>

        <div class="progress-section" id="progress-sec">
            <div class="progress-meta">
                <span id="progress-text">0 из 0 выполнено</span>
                <span id="progress-pct">0%</span>
            </div>
            <div class="progress-bar-bg">
                <div class="progress-bar-fill" id="progress-fill" style="width: 0%"></div>
            </div>
        </div>

        <div class="filter-tabs" id="filter-sec">
            <div class="filter-tab active" onclick="setFilter('all')">Все</div>
            <div class="filter-tab" onclick="setFilter('active')">Активные</div>
            <div class="filter-tab" onclick="setFilter('done')">Сделано</div>
        </div>

        <div class="task-list" id="task-list"></div>

        <div class="add-box" id="add-sec">
            <input type="text" id="new-time" class="add-time" placeholder="09:00">
            <input type="text" id="new-text" class="add-input" placeholder="Новая задача..." onkeydown="if(event.key==='Enter') addTask()">
            <button class="btn-add" onclick="addTask()">＋</button>
        </div>

        <div class="footer-bar" id="footer-sec">
            <span class="footer-action" onclick="clearCompleted()">🧹 Очистить сделанное</span>
            <span class="footer-action" onclick="resetAll()">🔄 Сбросить все</span>
        </div>
    </div>

    <script>
        let scheduleData = { tasks: [] };
        let currentFilter = 'all';
        let isCompact = false;

        async function loadData() {
            try {
                const res = await fetch('/api/tasks');
                scheduleData = await res.json();
                render();
            } catch (e) {
                console.error(e);
            }
        }

        async function saveToServer() {
            try {
                await fetch('/api/tasks', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(scheduleData)
                });
            } catch (e) {
                console.error(e);
            }
        }

        function render() {
            const listEl = document.getElementById('task-list');
            listEl.innerHTML = '';

            const tasks = scheduleData.tasks || [];
            const total = tasks.length;
            const done = tasks.filter(t => t.completed).length;
            const pct = total > 0 ? Math.round((done / total) * 100) : 0;

            document.getElementById('progress-text').innerText = `${done} из ${total} выполнено`;
            document.getElementById('progress-pct').innerText = `${pct}%`;
            document.getElementById('progress-fill').style.width = `${pct}%`;

            const filtered = tasks.filter(t => {
                if (currentFilter === 'active') return !t.completed;
                if (currentFilter === 'done') return t.completed;
                return true;
            });

            if (filtered.length === 0) {
                listEl.innerHTML = '<div style="text-align:center; padding: 24px; color: var(--text-dim); font-size: 13px;">Все задачи выполнены! 🎉</div>';
                return;
            }

            filtered.forEach(task => {
                const item = document.createElement('div');
                item.className = `task-item ${task.completed ? 'completed' : ''}`;
                
                item.innerHTML = `
                    <div class="custom-checkbox">${task.completed ? '✔' : ''}</div>
                    ${task.time ? `<span class="time-tag">${task.time}</span>` : ''}
                    <span class="task-text">${task.text}</span>
                    <button class="btn-delete-task" title="Удалить" onclick="event.stopPropagation(); deleteTask(${task.id})">✕</button>
                `;

                item.onclick = () => toggleTask(task.id);
                listEl.appendChild(item);
            });
        }

        function setFilter(mode) {
            currentFilter = mode;
            document.querySelectorAll('.filter-tab').forEach((tab, idx) => {
                tab.classList.toggle('active', 
                    (mode === 'all' && idx === 0) || 
                    (mode === 'active' && idx === 1) || 
                    (mode === 'done' && idx === 2)
                );
            });
            render();
        }

        function toggleTask(id) {
            const t = scheduleData.tasks.find(x => x.id === id);
            if (t) {
                t.completed = !t.completed;
                render();
                saveToServer();
            }
        }

        function deleteTask(id) {
            scheduleData.tasks = scheduleData.tasks.filter(x => x.id !== id);
            render();
            saveToServer();
        }

        function addTask() {
            const textInput = document.getElementById('new-text');
            const timeInput = document.getElementById('new-time');
            const text = textInput.value.trim();
            const time = timeInput.value.trim();

            if (!text) return;

            const maxId = scheduleData.tasks.reduce((m, t) => Math.max(m, t.id || 0), 0);
            scheduleData.tasks.push({
                id: maxId + 1,
                time: time,
                text: text,
                completed: false
            });

            textInput.value = '';
            render();
            saveToServer();
        }

        function clearCompleted() {
            scheduleData.tasks = scheduleData.tasks.filter(t => !t.completed);
            render();
            saveToServer();
        }

        function resetAll() {
            scheduleData.tasks.forEach(t => t.completed = false);
            render();
            saveToServer();
        }

        function toggleCompact() {
            isCompact = !isCompact;
            const elements = ['progress-sec', 'filter-sec', 'task-list', 'add-sec', 'footer-sec'];
            elements.forEach(id => {
                document.getElementById(id).style.display = isCompact ? 'none' : '';
            });
        }

        function closeWidget() {
            document.getElementById('widget').style.display = 'none';
        }

        // Set default time in input
        const now = new Date();
        document.getElementById('new-time').value = `${String(now.getHours()).padStart(2, '0')}:${String(now.getMinutes()).padStart(2, '0')}`;

        loadData();
    </script>
</body>
</html>
"""

class ScheduleHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/" or parsed.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))
        elif parsed.path == "/api/tasks":
            data = {}
            if os.path.exists(JSON_PATH):
                try:
                    with open(JSON_PATH, "r", encoding="utf-8") as f:
                        data = json.load(f)
                except Exception:
                    pass
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))
        else:
            self.send_error(404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/tasks":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)
            try:
                data = json.loads(body.decode("utf-8"))
                with open(JSON_PATH, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"status": "ok"}')
            except Exception as e:
                self.send_error(500, str(e))
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


def run_server():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), ScheduleHandler) as httpd:
        print(f"Schedule Web Widget running at http://127.0.0.1:{PORT}")
        httpd.serve_forever()


if __name__ == "__main__":
    run_server()
