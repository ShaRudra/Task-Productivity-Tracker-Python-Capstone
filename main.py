"""Task & Productivity Tracker: a menu-driven CLI application."""
from __future__ import annotations
import json
from pathlib import Path
from datetime import datetime, date
from typing import Any
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA_FILE = Path(__file__).with_name("tasks.json")
CHART_DIR = Path(__file__).with_name("charts")
CATEGORIES = {"Study", "Work", "Personal", "Health", "Other"}
PRIORITIES = {"Low": 1, "Medium": 2, "High": 3}

class TaskStore:
    """JSON-backed task repository with validation and CRUD operations."""
    def __init__(self, path: Path = DATA_FILE):
        self.path = Path(path)
        self.tasks = self.load()

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                raise ValueError("Task file must contain a JSON list.")
            for item in data:
                self._validate(item, loading=True)
            return data
        except (json.JSONDecodeError, OSError, TypeError) as exc:
            raise ValueError(f"Unable to read task storage: {exc}") from exc

    @staticmethod
    def _validate(task: dict[str, Any], loading: bool = False) -> None:
        required = {"id", "title", "category", "priority", "due_date", "status", "created_at"}
        if not isinstance(task, dict) or not required.issubset(task):
            raise ValueError("Task record is missing required fields.")
        if not str(task["title"]).strip():
            raise ValueError("Title cannot be empty.")
        if task["category"] not in CATEGORIES:
            raise ValueError("Invalid category.")
        if task["priority"] not in PRIORITIES:
            raise ValueError("Invalid priority.")
        if task["status"] not in {"Pending", "Completed"}:
            raise ValueError("Invalid status.")
        try:
            date.fromisoformat(task["due_date"])
        except (ValueError, TypeError):
            raise ValueError("Due date must use YYYY-MM-DD format.")

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        temp.write_text(json.dumps(self.tasks, indent=2), encoding="utf-8")
        temp.replace(self.path)

    def add(self, title: str, category: str, priority: str, due_date: str) -> dict:
        task = {"id": max((t["id"] for t in self.tasks), default=0) + 1,
                "title": title.strip(), "category": category, "priority": priority,
                "due_date": due_date, "status": "Pending",
                "created_at": datetime.now().isoformat(timespec="seconds")}
        self._validate(task)
        self.tasks.append(task); self.save()
        return task

    def update(self, task_id: int, **changes) -> dict:
        task = self._get(task_id)
        candidate = {**task, **{k:v for k,v in changes.items() if v is not None}}
        self._validate(candidate)
        task.update(candidate); self.save()
        return task

    def delete(self, task_id: int) -> None:
        task = self._get(task_id)
        self.tasks.remove(task); self.save()

    def _get(self, task_id: int) -> dict:
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        raise KeyError(f"No task found with ID {task_id}.")

    def search(self, keyword: str) -> list[dict]:
        term = keyword.casefold().strip()
        return [t for t in self.tasks if term in t["title"].casefold()
                or term in t["category"].casefold()]

    def complete(self, task_id: int) -> dict:
        return self.update(task_id, status="Completed")

def analyze_tasks(tasks: list[dict], chart_dir: Path = CHART_DIR) -> dict:
    """Create Pandas summaries and labelled charts from task records."""
    chart_dir.mkdir(parents=True, exist_ok=True)
    columns = ["id","title","category","priority","due_date","status","created_at"]
    df = pd.DataFrame(tasks, columns=columns)
    if df.empty:
        metrics = {"total_tasks": 0, "completed": 0, "pending": 0,
                   "completion_rate": 0.0, "overdue": 0}
        df.to_csv(chart_dir.parent / "task_analysis.csv", index=False)
        return metrics
    df["due_date"] = pd.to_datetime(df["due_date"], errors="coerce")
    today = pd.Timestamp(date.today())
    completed = int((df["status"] == "Completed").sum())
    pending = int((df["status"] == "Pending").sum())
    metrics = {"total_tasks": int(len(df)), "completed": completed, "pending": pending,
               "completion_rate": round(completed / len(df) * 100, 1),
               "overdue": int(((df["status"] == "Pending") & (df["due_date"] < today)).sum())}
    df.to_csv(chart_dir.parent / "task_analysis.csv", index=False)
    for name, values, title, xlabel, ylabel in [
        ("completion_status.png", df["status"].value_counts().reindex(["Completed","Pending"], fill_value=0),
         "Task Completion Status", "Status", "Number of tasks"),
        ("category_breakdown.png", df["category"].value_counts().sort_index(),
         "Tasks by Category", "Category", "Number of tasks"),
        ("priority_breakdown.png", df["priority"].value_counts().reindex(["Low","Medium","High"], fill_value=0),
         "Tasks by Priority", "Priority", "Number of tasks")]:
        fig, ax = plt.subplots(figsize=(7,4))
        values.plot(kind="bar", ax=ax)
        ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
        ax.tick_params(axis="x", rotation=0); fig.tight_layout()
        fig.savefig(chart_dir/name, dpi=140); plt.close(fig)
    return metrics

def print_tasks(tasks: list[dict]) -> None:
    if not tasks:
        print("No tasks found."); return
    print(f'{"ID":<4} {"TITLE":<26} {"CATEGORY":<12} {"PRIORITY":<9} {"DUE":<12} STATUS')
    print("-" * 83)
    for t in tasks:
        print(f'{t["id"]:<4} {t["title"][:25]:<26} {t["category"]:<12} '
              f'{t["priority"]:<9} {t["due_date"]:<12} {t["status"]}')

def ask_date(prompt="Due date (YYYY-MM-DD): ") -> str:
    value = input(prompt).strip()
    date.fromisoformat(value)
    return value

def run():
    store = TaskStore()
    while True:
        print("\nTASK & PRODUCTIVITY TRACKER")
        print("1 Add  2 Update  3 Delete  4 Search  5 Display")
        print("6 Complete  7 Analyse  8 Exit")
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                title = input("Task title: ").strip()
                category = input(f"Category {sorted(CATEGORIES)}: ").strip().title()
                priority = input("Priority (Low/Medium/High): ").strip().title()
                due = ask_date()
                task = store.add(title, category, priority, due)
                print(f"Added task #{task['id']}.")
            elif choice == "2":
                task_id = int(input("Task ID: "))
                title = input("New title (blank keeps current): ").strip()
                priority = input("New priority (blank keeps current): ").strip().title()
                due = input("New due date YYYY-MM-DD (blank keeps current): ").strip()
                store.update(task_id, title=title or None, priority=priority or None,
                             due_date=due or None)
                print("Task updated.")
            elif choice == "3":
                store.delete(int(input("Task ID: "))); print("Task deleted.")
            elif choice == "4":
                print_tasks(store.search(input("Search title/category: ")))
            elif choice == "5":
                print_tasks(store.tasks)
            elif choice == "6":
                store.complete(int(input("Task ID: "))); print("Task marked completed.")
            elif choice == "7":
                metrics = analyze_tasks(store.tasks)
                print("PRODUCTIVITY SUMMARY")
                for key, value in metrics.items(): print(f"{key.replace('_',' ').title()}: {value}")
                print(f"Charts saved in: {CHART_DIR}")
            elif choice == "8":
                print("Goodbye."); break
            else:
                print("Invalid menu choice. Enter a number from 1 to 8.")
        except (ValueError, KeyError) as exc:
            print(f"Input/operation error: {exc}")
        except OSError as exc:
            print(f"Storage error: {exc}")

if __name__ == "__main__":
    run()
