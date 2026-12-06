"""In-memory CRUD task manager backed by a dynamic Python list."""

from __future__ import annotations

from .task import Task, TaskPriority, TaskStatus


class TaskNotFoundError(LookupError):
    """Raised when a requested task ID does not exist."""

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task with ID {task_id} was not found.")
        self.task_id = task_id


class TaskManager:
    """Manages a dynamic list of Task objects with full CRUD operations."""

    def __init__(self) -> None:
        self._tasks: list[Task] = []
        self._next_id: int = 1

    def __len__(self) -> int:
        return len(self._tasks)

    def is_empty(self) -> bool:
        """Return True if there are currently no tasks stored."""
        return len(self._tasks) == 0

    def create_task(
        self,
        title: str,
        description: str = "",
        status: TaskStatus | str = TaskStatus.PENDING,
        priority: TaskPriority | str = TaskPriority.MEDIUM,
    ) -> Task:
        """Create a new task, append it to the task list, and return it."""
        task = Task(
            id=self._next_id,
            title=title,
            description=description,
            status=status,
            priority=priority,
        )
        self._tasks.append(task)
        self._next_id += 1
        return task

    def list_tasks(
        self,
        *,
        status: TaskStatus | str | None = None,
        priority: TaskPriority | str | None = None,
    ) -> list[Task]:
        """Return a shallow copy of tasks, optionally filtered by status or priority."""
        status_filter = (
            TaskStatus.from_str(status) if isinstance(status, str) else status
        )
        priority_filter = (
            TaskPriority.from_str(priority) if isinstance(priority, str) else priority
        )

        results = self._tasks
        if status_filter is not None:
            results = [task for task in results if task.status == status_filter]
        if priority_filter is not None:
            results = [task for task in results if task.priority == priority_filter]
        return list(results)

    def get_task(self, task_id: int) -> Task:
        """Retrieve a single task by ID, or raise TaskNotFoundError."""
        for task in self._tasks:
            if task.id == task_id:
                return task
        raise TaskNotFoundError(task_id)

    def update_task(
        self,
        task_id: int,
        *,
        title: str | None = None,
        description: str | None = None,
        status: TaskStatus | str | None = None,
        priority: TaskPriority | str | None = None,
    ) -> Task:
        """Update fields of an existing task by ID and return the updated task."""
        task = self.get_task(task_id)
        task.update(
            title=title,
            description=description,
            status=status,
            priority=priority,
        )
        return task

    def delete_task(self, task_id: int) -> Task:
        """Delete a task by ID and return the removed task."""
        for index, task in enumerate(self._tasks):
            if task.id == task_id:
                return self._tasks.pop(index)
        raise TaskNotFoundError(task_id)
