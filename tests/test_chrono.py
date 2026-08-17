import pytest
from chrono.manager import ScheduleManager

def test_manager_toggle():
    manager = ScheduleManager()
    assert len(manager.data["tasks"]) > 0
    first_id = manager.data["tasks"][0]["id"]
    initial_status = manager.data["tasks"][0]["completed"]
    manager.toggle_task(first_id)
    assert manager.data["tasks"][0]["completed"] != initial_status

def test_manager_add_and_clear():
    manager = ScheduleManager()
    init_count = len(manager.data["tasks"])
    manager.add_task("Test task", "14:00")
    assert len(manager.data["tasks"]) == init_count + 1
    
    # Toggle and clear
    manager.data["tasks"][-1]["completed"] = True
    manager.clear_completed()
    assert len(manager.data["tasks"]) == init_count
