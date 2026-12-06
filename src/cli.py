"""Interactive console menu for the Task Manager CRUD application."""

from __future__ import annotations

from collections.abc import Callable

from src.task import Task, TaskPriority, TaskStatus
from src.task_manager import TaskManager, TaskNotFoundError


class TaskManagerCLI:
    """Menu-driven console interface backed by a TaskManager instance."""

    def __init__(
        self,
        manager: TaskManager | None = None,
        input_fn: Callable[[str], str] = input,
        output_fn: Callable[[str], None] = print,
    ) -> None:
        self._manager = manager if manager is not None else TaskManager()
        self._input = input_fn
        self._output = output_fn

    def run(self) -> None:
        """Start the interactive menu loop until the user exits."""
        self._output("========================================")
        self._output("      Console Task Manager (CRUD)       ")
        self._output("========================================")

        while True:
            self._print_menu()
            try:
                choice = self._input("Select an option (0-6): ").strip()
            except (EOFError, KeyboardInterrupt):
                self._output("\nGoodbye!")
                break

            if choice == "1":
                self._handle_create()
            elif choice == "2":
                self._handle_list_all()
            elif choice == "3":
                self._handle_view_one()
            elif choice == "4":
                self._handle_update()
            elif choice == "5":
                self._handle_delete()
            elif choice == "6":
                self._handle_filter()
            elif choice == "0":
                self._output("Goodbye!")
                break
            else:
                self._output(
                    f"Invalid menu option '{choice}'. Please choose a number from 0 to 6."
                )

    def _print_menu(self) -> None:
        self._output(
            "\n--- Main Menu ---\n"
            "1. Create a new task\n"
            "2. View all tasks\n"
            "3. View task by ID\n"
            "4. Update a task\n"
            "5. Delete a task\n"
            "6. Filter tasks by status/priority\n"
            "0. Exit"
        )

    def _handle_create(self) -> None:
        self._output("\n--- Create Task ---")
        title = self._safe_input("Title: ")
        if title is None:
            return
        if not title.strip():
            self._output("Error: Task title cannot be empty.")
            return

        description = self._safe_input("Description (optional): ")
        if description is None:
            return

        priority_raw = self._safe_input("Priority (Low/Medium/High) [Medium]: ")
        if priority_raw is None:
            return
        priority: TaskPriority | str = (
            priority_raw.strip() if priority_raw.strip() else TaskPriority.MEDIUM
        )

        status_raw = self._safe_input("Status (Pending/In Progress/Completed) [Pending]: ")
        if status_raw is None:
            return
        status: TaskStatus | str = (
            status_raw.strip() if status_raw.strip() else TaskStatus.PENDING
        )

        try:
            task = self._manager.create_task(
                title=title,
                description=description,
                status=status,
                priority=priority,
            )
        except ValueError as exc:
            self._output(f"Error: {exc}")
            return

        self._output("Task created successfully!")
        self._output(str(task))

    def _handle_list_all(self) -> None:
        self._output("\n--- All Tasks ---")
        tasks = self._manager.list_tasks()
        if not tasks:
            self._output("No tasks found.")
            return
        self._output(self._format_tasks(tasks))

    def _handle_view_one(self) -> None:
        self._output("\n--- View Task ---")
        if self._manager.is_empty():
            self._output("No tasks available to view.")
            return

        task_id = self._prompt_task_id("Enter task ID to view: ")
        if task_id is None:
            return

        try:
            task = self._manager.get_task(task_id)
        except TaskNotFoundError as exc:
            self._output(f"Error: {exc}")
            return

        self._output(str(task))

    def _handle_update(self) -> None:
        self._output("\n--- Update Task ---")
        if self._manager.is_empty():
            self._output("No tasks available to update.")
            return

        task_id = self._prompt_task_id("Enter task ID to update: ")
        if task_id is None:
            return

        try:
            existing = self._manager.get_task(task_id)
        except TaskNotFoundError as exc:
            self._output(f"Error: {exc}")
            return

        self._output("Press Enter to keep the current value.")
        title_raw = self._safe_input(f"Title [{existing.title}]: ")
        if title_raw is None:
            return
        new_title = title_raw.strip() if title_raw.strip() else None

        desc_raw = self._safe_input(
            f"Description [{existing.description or '(none)'}]: "
        )
        if desc_raw is None:
            return
        new_desc = desc_raw if desc_raw != "" else None

        status_raw = self._safe_input(
            f"Status (Pending/In Progress/Completed) [{existing.status.value}]: "
        )
        if status_raw is None:
            return
        new_status = status_raw.strip() if status_raw.strip() else None

        priority_raw = self._safe_input(
            f"Priority (Low/Medium/High) [{existing.priority.value}]: "
        )
        if priority_raw is None:
            return
        new_priority = priority_raw.strip() if priority_raw.strip() else None

        try:
            updated = self._manager.update_task(
                task_id,
                title=new_title,
                description=new_desc,
                status=new_status,
                priority=new_priority,
            )
        except (TaskNotFoundError, ValueError) as exc:
            self._output(f"Error: {exc}")
            return

        self._output("Task updated successfully!")
        self._output(str(updated))

    def _handle_delete(self) -> None:
        self._output("\n--- Delete Task ---")
        if self._manager.is_empty():
            self._output("No tasks available to delete.")
            return

        task_id = self._prompt_task_id("Enter task ID to delete: ")
        if task_id is None:
            return

        try:
            deleted = self._manager.delete_task(task_id)
        except TaskNotFoundError as exc:
            self._output(f"Error: {exc}")
            return

        self._output(f"Deleted task [#{deleted.id}] '{deleted.title}'.")

    def _handle_filter(self) -> None:
        self._output("\n--- Filter Tasks ---")
        if self._manager.is_empty():
            self._output("No tasks available to filter.")
            return

        status_raw = self._safe_input(
            "Filter by status (Pending/In Progress/Completed, Enter for any): "
        )
        if status_raw is None:
            return
        priority_raw = self._safe_input(
            "Filter by priority (Low/Medium/High, Enter for any): "
        )
        if priority_raw is None:
            return

        try:
            tasks = self._manager.list_tasks(
                status=status_raw.strip() or None,
                priority=priority_raw.strip() or None,
            )
        except ValueError as exc:
            self._output(f"Error: {exc}")
            return

        if not tasks:
            self._output("No tasks matched the selected filters.")
            return

        self._output(self._format_tasks(tasks))

    def _safe_input(self, prompt: str) -> str | None:
        try:
            return self._input(prompt)
        except (EOFError, KeyboardInterrupt):
            self._output("\nOperation cancelled.")
            return None

    def _prompt_task_id(self, prompt: str) -> int | None:
        raw = self._safe_input(prompt)
        if raw is None:
            return None
        stripped = raw.strip()
        try:
            task_id = int(stripped)
        except ValueError:
            self._output(f"Invalid ID '{stripped}'. Please enter a numeric ID.")
            return None
        if task_id <= 0:
            self._output("Task ID must be a positive integer.")
            return None
        return task_id

    @staticmethod
    def _format_tasks(tasks: list[Task]) -> str:
        return "\n".join(str(task) for task in tasks)
