# ⏱️ ChronoOverlay

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Tkinter / PyQt](https://img.shields.io/badge/GUI-Tkinter%20%7C%20PyQt6-blue?style=for-the-badge&logo=qt&logoColor=white)](https://docs.python.org/3/library/tkinter.html)
[![Markdown Sync](https://img.shields.io/badge/Sync-Markdown%20%7C%20JSON-brightgreen?style=for-the-badge&logo=markdown&logoColor=white)](https://github.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

> **Ultra-Lightweight, Floating Always-on-Top Schedule & Task Overlay for Developers & Focus Sprints.**

---

## 📖 Overview

**ChronoOverlay** is a distraction-free, floating desktop widget that pins your daily sprint schedule and tasks to the top-right corner of your screen—staying visible above all active windows (IDE, terminal, browser).

It features **real-time bi-directional synchronization with Markdown tables & checklists (`schedule.md`)**, instant progress calculations, compact docked mode, and draggable window positioning.

```text
┌────────────────────────────────────────────────────────┐
│  📅  Daily Sprint Schedule                   📌  ⎯  ✕  │
├────────────────────────────────────────────────────────┤
│  3 of 6 tasks completed (50%)                          │
│  [████████████████████░░░░░░░░░░░░░░░░░░░░]            │
├────────────────────────────────────────────────────────┤
│  [ All ]  [ Active ]  [ Done ]                         │
├────────────────────────────────────────────────────────┤
│  [✔]  09:00 - Bug Bounty Recon (BI.ZONE)               │
│  [✔]  10:00 - FastAPI Microservice Development         │
│  [✔]  12:30 - Code Review & Pull Request Verification  │
│  [ ]  13:30 - Lunch & Rest Break                       │
│  [ ]  15:00 - Automated Penetration Testing Run        │
│  [ ]  17:30 - Wrap-up & Tomorrow Planning              │
├────────────────────────────────────────────────────────┤
│  [ 18:00 ] [ New task description...        ]  [ ＋ ]  │
├────────────────────────────────────────────────────────┤
│  🧹 Clear Completed             🔄 Reset All Checkmarks│
└────────────────────────────────────────────────────────┘
```

---

## ✨ Key Features

- 📌 **Always-on-Top Floating Window:** Remains effortlessly accessible above IDEs, debuggers, and browsers without stealing active window focus.
- 📝 **Markdown-First Persistence:** Automatically reads and writes Markdown task tables and standard task lists (`- [ ]`).
- 📊 **Dynamic Visual Progress Bar:** Live completion counter and percentage progress bar.
- 🪟 **Frameless & Draggable:** Sleek Catppuccin / Deep Slate dark theme with draggable header bar.
- ⎯ **Dockable Mini-Mode:** Collapses to a minimalist single-line status bar when screen real estate is needed.
- 🌐 **Embedded Web Server:** Optional background web-view mode accessible via local browser on `http://localhost:8765`.

---

## 🚀 Quick Start

```bash
# Clone repository
git clone https://github.com/your-username/chrono-overlay.git
cd chrono-overlay

# Launch Desktop Widget
python3 schedule_overlay.py
```
