# Console Task Manager (CRUD)

An object-oriented console task manager written in Python (`cognifyz-task3-task-crud`) featuring full **Create, Read, Update, and Delete (CRUD)** operations backed by an in-memory dynamic list.

## Features

- **Object-Oriented Architecture**:
  - `Task` dataclass with `id`, `title`, `description`, `status` (`Pending`, `In Progress`, `Completed`), and `priority` (`Low`, `Medium`, `High`).
  - `TaskManager` class managing a dynamic `list[Task]` with monotonically increasing IDs and optional filtering by status or priority.
  - `TaskManagerCLI` menu-driven console interface separated from business logic for clean testability.
- **Full CRUD Menu Loop**:
  1. Create a new task
  2. View all tasks
  3. View task details by ID
  4. Update an existing task (partial updates supported by pressing Enter)
  5. Delete a task by ID
  6. Filter tasks by status and/or priority
- **Graceful Error Handling**:
  - Handles empty task lists cleanly across all read, update, delete, and filter operations.
  - Validates non-empty titles, enum values, non-numeric IDs, non-positive IDs, and missing task IDs (`TaskNotFoundError`).
  - Handles `Ctrl+C` / `EOF` cleanly.

## Project Structure

```text
cognifyz-task3-task-crud/
├── main.py                     # Application entry point
├── src/
│   ├── __init__.py             # Package exports
│   ├── task.py                 # Task model, TaskStatus, TaskPriority enums
│   ├── task_manager.py         # TaskManager CRUD service & TaskNotFoundError
│   └── cli.py                  # Interactive console menu loop
├── tests/
│   ├── __init__.py
│   └── test_task_manager.py    # Unit tests for model, manager, and CLI
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10+ (uses only the Python standard library; no external dependencies required).

## Usage

Run the interactive console application from the `cognifyz-task3-task-crud` directory:

```bash
python main.py
```

## Running Unit Tests

Run the full `unittest` suite:

```bash
python -m unittest discover -s tests -v
```
