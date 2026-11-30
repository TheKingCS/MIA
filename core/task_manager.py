"""
core.task_manager
====================

A single Task under a core.project_manager.Project — one concrete
to-do item, checked off when done. Same persisted-JSON pattern as
core/trip_manager.py, minus that module's photo/journal/gear
extensions, which don't apply to a plain task list.
"""

from __future__ import annotations

from core.data_root import DATA_DIR

import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from core.app_context import AppContext
from core import life_events
from core.logger import get_logger
from core.at_rest import open_text
from core.atomic_write import atomic_write_text
from core.data_recovery import notify_data_corruption

log = get_logger(__name__)

_DATA_DIR = DATA_DIR
_TASKS_FILE = _DATA_DIR / "tasks.json"


@dataclass
class Task:
    """One task under a project: its title, whether it's done, due date and notes."""
    task_id: str
    project_id: str
    title: str
    done: bool = False
    due_date: str = ""  # ISO date
    notes: str = ""
    created_at: str = ""  # ISO datetime
    updated_at: str = ""  # ISO datetime

    def to_dict(self) -> dict:
        """The record as the plain dict saved in its JSON file."""
        return {
            "task_id": self.task_id,
            "project_id": self.project_id,
            "title": self.title,
            "done": self.done,
            "due_date": self.due_date,
            "notes": self.notes,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @staticmethod
    def from_dict(data: dict) -> "Task":
        """A record from its saved dict; a missing field takes its default, so older files load."""
        return Task(
            task_id=data.get("task_id", uuid.uuid4().hex[:10]),
            project_id=data.get("project_id", ""),
            title=data.get("title", ""),
            done=bool(data.get("done", False)),
            due_date=data.get("due_date", ""),
            notes=data.get("notes", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


class TaskManager:
    """The household's tasks (tasks.json, written through atomic_write_text so undo can restore it)."""
    def __init__(self, context: AppContext, data_dir: Optional[Path] = None) -> None:
        # Whose data: a household's own folder (core/personal_data.py), or data/ by default.
        """Points at the household's file (data/ by default) and loads it."""
        self.data_dir = Path(data_dir) if data_dir is not None else _DATA_DIR
        self._tasks_file = self.data_dir / "tasks.json" if data_dir is not None else _TASKS_FILE
        self.context = context
        self._tasks: list[Task] = []
        self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Reads the tasks; a damaged file is logged, reported and starts empty. Sealed at rest: read through open_text (WP-04)."""
        if not self._tasks_file.exists():
            self._tasks = []
            return
        try:
            raw = json.loads(open_text(self._tasks_file))
            self._tasks = [Task.from_dict(d) for d in raw]
        except (ValueError, OSError):
            log.exception("Failed to load tasks.json — starting with an empty list.")
            notify_data_corruption(self.context, "tasks.json")
            self._tasks = []

    def _save(self) -> None:
        """Writes every task atomically."""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(self._tasks_file,
            json.dumps([t.to_dict() for t in self._tasks], indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------
    # Writing
    # ------------------------------------------------------------------

    def add_task(
        self,
        project_id: str,
        title: str,
        due_date: str = "",
        notes: str = "",
    ) -> Task:
        """Adds a task to a project."""
        now = datetime.now().isoformat(timespec="seconds")
        task = Task(
            task_id=uuid.uuid4().hex[:10],
            project_id=project_id,
            title=title,
            due_date=due_date,
            notes=notes,
            created_at=now,
            updated_at=now,
        )
        self._tasks.append(task)
        self._save()
        log.info("Task added: '%s'", title)
        return task

    def update_task(self, task_id: str, **fields) -> Task:
        """Changes a task's fields and stamps updated_at (ValueError for an unknown task or field, or created_at); a task
        newly done is recorded in the history and published (task.completed).
        """
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No task with id '{task_id}'.")
        was_done = task.done
        for key, value in fields.items():
            if key == "created_at":
                raise ValueError("'created_at' can't be set through update_task().")
            if not hasattr(task, key):
                raise ValueError(f"Task has no field '{key}'.")
            setattr(task, key, value)
        task.updated_at = datetime.now().isoformat(timespec="seconds")
        self._save()
        if task.done and not was_done:
            life_events.record(self, "task_done", f"Done: {task.title}",
                               [f"task:{task.task_id}"] + ([f"project:{task.project_id}"] if task.project_id else []))
            events = getattr(self.context, "events", None)
            if events is not None:  # a mission whose last step this was is said ready (core/adventures.py)
                events.publish("task.completed", task_id=task.task_id)
        return task

    def toggle_done(self, task_id: str) -> Task:
        """Flips a task between done and not done."""
        task = self.get_task(task_id)
        if task is None:
            raise ValueError(f"No task with id '{task_id}'.")
        return self.update_task(task_id, done=not task.done)

    def delete_task(self, task_id: str) -> None:
        """Deletes a task."""
        self._tasks = [t for t in self._tasks if t.task_id != task_id]
        self._save()

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def get_task(self, task_id: str) -> Optional[Task]:
        """The task with this id, or None."""
        for task in self._tasks:
            if task.task_id == task_id:
                return task
        return None

    def tasks_for_project(self, project_id: str) -> list[Task]:
        """One project's tasks."""
        return [t for t in self._tasks if t.project_id == project_id]

    def all_tasks(self) -> list[Task]:
        """Every task."""
        return list(self._tasks)
