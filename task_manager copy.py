import argparse
import csv
import json
import os
import time
from dataclasses import asdict, dataclass
from typing import Any, Optional


DEFAULT_DB = "tasks.json"


@dataclass
class Task:
    id: int
    title: str
    priority: str
    done: bool
    created_at: int
    due_date: Optional[str] = None


def load_tasks(path: str = DEFAULT_DB) -> list[Task]:
    if not os.path.exists(path):
        return []

    with open(path, "r", encoding="utf-8") as file:
        data: list[dict[str, Any]] = json.load(file)

    return [Task(**item) for item in data]


def save_tasks(tasks: list[Task], path: str = DEFAULT_DB) -> None:
    with open(path, "w", encoding="utf-8") as file:
        json.dump([asdict(task) for task in tasks], file, ensure_ascii=False, indent=2)


def next_task_id(tasks: list[Task]) -> int:
    if not tasks:
        return 1
    return max(task.id for task in tasks) + 1


def add_task(title: str, priority: str, due_date: Optional[str], path: str = DEFAULT_DB) -> Task:
    tasks = load_tasks(path)
    task = Task(
        id=next_task_id(tasks),
        title=title.strip(),
        priority=priority,
        done=False,
        created_at=int(time.time()),
        due_date=due_date,
    )
    tasks.append(task)
    save_tasks(tasks, path)
    return task


def list_tasks(include_done: bool = False, path: str = DEFAULT_DB) -> list[Task]:
    tasks = load_tasks(path)
    if include_done:
        return tasks
    return [task for task in tasks if not task.done]


def mark_done(task_id: int, path: str = DEFAULT_DB) -> Task:
    tasks = load_tasks(path)
    for task in tasks:
        if task.id == task_id:
            task.done = True
            save_tasks(tasks, path)
            return task
    raise ValueError(f"Task {task_id} was not found")


def delete_task(task_id: int, path: str = DEFAULT_DB) -> None:
    tasks = load_tasks(path)
    remaining = [task for task in tasks if task.id != task_id]
    save_tasks(remaining, path)


def export_tasks(csv_path: str, path: str = DEFAULT_DB) -> int:
    tasks = load_tasks(path)
    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["id", "title", "priority", "done", "created_at", "due_date"])
        writer.writeheader()
        for task in tasks:
            writer.writerow(asdict(task))
    return len(tasks)


def print_tasks(tasks: list[Task]) -> None:
    if not tasks:
        print("No tasks found.")
        return

    for task in tasks:
        status = "done" if task.done else "todo"
        due = f", due={task.due_date}" if task.due_date else ""
        print(f"{task.id}. [{status}] {task.title} priority={task.priority}{due}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Simple task manager for code review testing")
    parser.add_argument("--db", default=DEFAULT_DB, help="Path to the JSON task database")

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title")
    add_parser.add_argument("--priority", default="medium")
    add_parser.add_argument("--due-date")

    list_parser = subparsers.add_parser("list", help="List tasks")
    list_parser.add_argument("--all", action="store_true", help="Include completed tasks")

    done_parser = subparsers.add_parser("done", help="Mark a task as done")
    done_parser.add_argument("task_id", type=int)

    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("task_id", type=int)

    export_parser = subparsers.add_parser("export", help="Export tasks to CSV")
    export_parser.add_argument("csv_path")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "add":
            task = add_task(args.title, args.priority, args.due_date, args.db)
            print(f"Created task {task.id}")
        elif args.command == "list":
            print_tasks(list_tasks(args.all, args.db))
        elif args.command == "done":
            task = mark_done(args.task_id, args.db)
            print(f"Completed task {task.id}")
        elif args.command == "delete":
            delete_task(args.task_id, args.db)
            print(f"Deleted task {args.task_id}")
        elif args.command == "export":
            count = export_tasks(args.csv_path, args.db)
            print(f"Exported {count} tasks")
    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
